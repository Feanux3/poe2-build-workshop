import base64
import tempfile
import zlib
from pathlib import Path
from xml.etree import ElementTree as ET


MAX_EXPORT = 16 * 1024 * 1024


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temp = Path(output.name)
    try:
        temp.write_bytes(data)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def _xml(payload):
    if len(payload) > MAX_EXPORT:
        raise ValueError("The export exceeds the 16 MiB input limit.")
    body = payload.removeprefix(b"\xef\xbb\xbf").strip()
    if not body.startswith(b"<"):
        code = b"".join(body.split())
        try:
            packed = base64.b64decode(code + b"=" * (-len(code) % 4), altchars=b"-_", validate=True)
            stream = zlib.decompressobj()
            payload = stream.decompress(packed, MAX_EXPORT + 1)
        except (ValueError, zlib.error) as error:
            raise ValueError("Expected a PoB export code or XML file.") from error
        if len(payload) > MAX_EXPORT or not stream.eof or stream.unused_data:
            raise ValueError("The compressed PoB export is oversized, incomplete, or has trailing data.")
    if b"<!doctype" in payload.replace(b"\x00", b"").lower():
        raise ValueError("Expected a PoB export without a document type declaration.")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as error:
        raise ValueError(f"Invalid PoB XML: {error}") from error
    if root.tag != "PathOfBuilding2" or root.find("Build") is None:
        raise ValueError("The export must be a Path of Building 2 character.")
    return payload


def import_code(xml):
    return base64.urlsafe_b64encode(zlib.compress(xml, 9)).decode("ascii")
