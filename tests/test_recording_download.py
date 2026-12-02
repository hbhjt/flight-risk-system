import hashlib
import io
import json
from urllib.parse import parse_qs, urlparse

from scripts import record_demo


def test_download_resumes_verified_parts_and_short_responses(tmp_path, monkeypatch):
    first = b"x" * (4 * 1024 * 1024)
    second = b"0123456789"
    payload = first + second
    checksum = hashlib.sha256(payload).hexdigest()
    hashes = [hashlib.sha256(part).hexdigest() for part in (first, second)]
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "recording_parts.json").write_text(json.dumps(hashes), encoding="utf-8")
    monkeypatch.setattr(record_demo, "ROOT", tmp_path)
    monkeypatch.setattr(record_demo, "CACHE", tmp_path)
    monkeypatch.setattr(record_demo, "SHA256", checksum)
    monkeypatch.setattr(record_demo, "BUNDLE_BYTES", len(payload))
    cached = tmp_path / "downloads" / checksum
    cached.mkdir(parents=True)
    (cached / "000").write_bytes(first)
    requests = []

    def short_download(request, timeout):
        query = parse_qs(urlparse(request.full_url).query)
        start, end = int(query["start"][0]), int(query["end"][0])
        requests.append(start)
        assert request.get_header("Range") == f"bytes={start}-{end}"
        response = io.BytesIO(payload[start:min(start + 6, end + 1)])
        response.headers = {"Content-Range": f"bytes {start}-{end}/{len(payload)}"}
        return response

    monkeypatch.setattr(record_demo.urllib.request, "urlopen", short_download)
    target = tmp_path / "result.zip"
    record_demo.download_bundle(target)
    assert requests == [len(first), len(first) + 6]
    assert target.read_bytes() == payload
