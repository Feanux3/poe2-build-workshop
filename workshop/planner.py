"""Recalculate a local PoB 2 export in Solved Exile's published browser planner."""

import hashlib
import math
import re
import time
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

from .exports import _xml, import_code
from .jewels import missing_radii


LIVE_URL = "https://app.solvedexile.com/poe2"


def _import_copy(xml):
    root = ET.fromstring(xml)
    build = root.find("Build")
    cached = [node for node in build if node.tag in {"PlayerStat", "MinionStat", "FullDPSSkill"}]
    for node in cached:
        build.remove(node)
    marker = "Atlas import " + hashlib.sha256(xml).hexdigest()
    notes = root.find("Notes")
    if notes is None:
        notes = ET.SubElement(root, "Notes")
    notes.text = marker + "\n\n" + (notes.text or "")
    identity = {key: build.get(key) for key in ("level", "className", "ascendClassName")}
    warnings = []
    missing = missing_radii(root)
    if missing:
        warnings.append("Missing the explicit Radius: line for Time-Lost jewel item IDs " + ", ".join(missing)
                        + ". Check the original build before relying on radius-dependent calculations.")
    return import_code(ET.tostring(root, encoding="utf-8")), marker, len(cached), identity, warnings


# Read the public controls and their displayed-value attributes. Preserve compound
# values (for example reserved spirit) and the UI's units alongside the raw number.
_SIDEBAR = """els => els.filter(e => e.getClientRects().length > 0).map(e => {
    const [label, ...values] = e.innerText.trim().split(/\\s*\\n\\s*/);
    const shown = e.getAttribute("data-breakdown-shown");
    return {
        label, display: values.join(" "), section: e.closest("[data-sidebar-section]")?.dataset.sidebarSection || "Summary",
        keys: (e.dataset.breakdownKeys || "").split(",").filter(Boolean),
        value: shown !== null && shown !== "" && Number.isFinite(Number(shown)) ? Number(shown) : null,
    };
})"""


def _stats(details):
    counts = {}
    for row in details:
        counts[row["label"]] = counts.get(row["label"], 0) + 1
    stats = {}
    for row in details:
        label = row["label"]
        if counts[label] > 1:
            label = f"{row['section']} / {label}"
        if label in stats:
            label = f"{label} ({', '.join(row['keys'])})"
        stats[label] = row["display"]
    return stats


def _check_route(url, realm):
    here, expected = urlsplit(url), urlsplit(LIVE_URL)
    if (here.scheme, here.netloc, here.path.rstrip("/")) != (expected.scheme, expected.netloc, expected.path):
        raise ValueError(f"The {realm} planner redirected to {here.scheme}://{here.netloc}{here.path}.")


def _realm_info(page, realm):
    _check_route(page.url, realm)
    root = page.locator("[data-build-root]")
    ptr = root.get_attribute("data-ptr-realm") == "true"
    if ptr != (realm == "ptr"):
        raise ValueError(f"Solved Exile opened a different realm than the requested {realm} planner.")
    hint = page.get_by_test_id("character-readout").get_attribute("data-hint") or ""
    version = re.search(r"·\s*(\d+(?:\.\d+)+)\s*$", hint)
    return "PoE 2 Live" + (f" {version[1]}" if version else ""), None, None


def _capture(page, realm, url, marker, remaining):
    page.goto(url, wait_until="commit", timeout=remaining())
    _check_route(page.url, realm)
    page.get_by_test_id("desk-rp-tab-notes").click(timeout=remaining())
    page.get_by_test_id("notes-drawer-view").get_by_text(marker, exact=True).first.wait_for(timeout=remaining())
    page.get_by_test_id("calcs-root").wait_for(timeout=remaining())
    page.wait_for_function("""() => {
        const life = document.querySelector('[data-testid="desk-vital-life"]');
        return life?.closest('[aria-busy="false"]') && life.hasAttribute("data-breakdown-shown")
            && !document.querySelector('[data-testid="header-loading-bar"][data-working-active]')
            && document.querySelector('[data-testid="calcs-root"] [data-stat-label]');
    }""", timeout=remaining())
    page.set_default_timeout(remaining())
    edition, revision, updated = _realm_info(page, realm)
    character = page.get_by_test_id("character-readout").inner_text().strip()
    character_hint = page.get_by_test_id("character-readout").get_attribute("data-hint")
    selector = page.get_by_test_id("sidebar-selected-skill-select")
    skill = selector.inner_text().splitlines() if selector.count() else []
    calcs = page.get_by_test_id("calcs-root")
    calcs_skill = calcs.locator('button[role="combobox"]')
    mode = page.get_by_test_id("calcs-mode-select").locator("option:checked").inner_text()
    sidebar = page.locator("aside [data-sidebar-stat-row], aside button[data-breakdown-label]")
    details = [row for row in sidebar.evaluate_all(_SIDEBAR) if row["label"] and row["display"]]
    if not details:
        raise ValueError("Solved Exile returned no readable character statistics.")
    sections = {}
    # Some offscreen tables are rendered lazily. Scrolling each card into view
    # lets the browser lay out its columns before reading the table's text.
    for section in page.locator('main section[data-section]:visible').all():
        section.scroll_into_view_if_needed(timeout=remaining())
        content = section.inner_text().strip()
        if content:
            sections[section.get_attribute("data-section")] = content
    warnings = []
    refused = page.get_by_test_id("calcs-poe2-refused")
    if refused.is_visible():
        warnings.append(f"{refused.inner_text()} ({refused.get_attribute('data-keys')})")
    title = page.title()
    for warning in page.locator('[role="alert"]:visible').all_inner_texts():
        if warning.strip() and warning.strip() != title:
            warnings.append(warning.strip())

    breakdown = []
    hero = page.get_by_test_id("desk-hero-dps")
    if hero.is_visible():
        hero.click(timeout=remaining())
        box = page.get_by_test_id("full-dps-breakdown")
        if box.is_visible():
            breakdown = box.locator("[data-testid]:visible").evaluate_all("""rows => rows
                .filter(r => r.matches("li") || r.dataset.testid === "full-dps-total")
                .map(r => ({kind: r.dataset.testid, text: r.innerText, name: r.dataset.name || null,
                    value: r.hasAttribute("data-part-dps") ? Number(r.dataset.partDps) : null}))""")
    return {
        "edition": edition, "revision": revision, "updated": updated, "character": character,
        "characterHint": character_hint,
        "skill": skill[0] if skill else None, "skillSelection": skill, "mode": mode,
        "calcsSkillSelection": calcs_skill.first.inner_text().splitlines() if calcs_skill.count() else [],
        "calcsActor": calcs.get_attribute("data-actor"),
        "stats": _stats(details), "statDetails": details, "sections": sections,
        "fullDpsBreakdown": breakdown, "warnings": warnings,
    }


@contextmanager
def open_page(browser="chrome", timeout=90):
    """Yield an isolated English-language browser page for the public planner."""
    if browser not in {"chrome", "chromium", "msedge"}:
        raise ValueError("Browser must be chrome, chromium or msedge.")
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Timeout must be a positive number of seconds.")
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError as exc:
        raise ValueError("Run uv sync --locked from the workshop folder.") from exc

    with sync_playwright() as pw:
        try:
            running = pw.chromium.launch(channel=browser, headless=True, timeout=timeout * 1000)
            try:
                with running.new_context(viewport={"width": 1900, "height": 1040}, locale="en-US") as context:
                    page = context.new_page()
                    page.set_default_timeout(timeout * 1000)
                    yield page
            finally:
                running.close()
        except Error as exc:
            # Browser errors can echo the entire build fragment in the failing URL.
            message = re.sub(r"#build=[^\s\"']+", "#build=(local export)", str(exc))
            raise ValueError(f"Solved Exile browser operation failed in {browser}: {message[:1300]}") from None


def calculate(export: Path, *, browser="chrome", timeout=90):
    """Read a fresh hosted calculation without using the user's browser profile."""
    realm = "live"
    payload = Path(export).read_bytes()
    xml = _xml(payload)
    code, marker, removed, identity, warnings = _import_copy(xml)
    deadline = time.monotonic() + timeout

    def remaining():
        milliseconds = int((deadline - time.monotonic()) * 1000)
        if milliseconds <= 0:
            raise ValueError(f"Solved Exile {realm} did not finish in {timeout:g} seconds.")
        return milliseconds

    with open_page(browser, timeout) as page:
        result = _capture(page, realm, LIVE_URL + "#build=" + code + "&tab=calcs", marker, remaining)
    result["warnings"] += warnings
    if result["skill"] in (None, "Active skill") and not result["fullDpsBreakdown"]:
        result["warnings"].append("The planner did not select a main skill or display a Full DPS breakdown. "
                                  "Check that the imported skill is supported before using these stats.")
    shown = result["characterHint"] or result["character"]
    fields = [identity["className"], identity["ascendClassName"]]
    if identity["level"]:
        fields.append(f"Lv {identity['level']}")
    for field in fields:
        if field and field not in {"None", "Unknown"} and not re.search(rf"\b{re.escape(field)}\b", shown, re.I):
            result["warnings"].append(f"Export specifies {field!r}. The planner character readout is {shown!r}.")
    return {
        "engine": "Solved Exile", "realm": realm, "url": LIVE_URL, "observedAt": datetime.now(UTC).isoformat(),
        "inputSha256": hashlib.sha256(payload).hexdigest(), "xmlSha256": hashlib.sha256(xml).hexdigest(),
        "inputCharacter": identity, "cachedStatRowsRemoved": removed, **result,
    }
