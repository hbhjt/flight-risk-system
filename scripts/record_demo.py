"""Launch the recording edition using its version-matched data and web build."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import http.client
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
import venv
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".runtime" / "recording"
TAG = "recording-v2.1"
ASSET = "aerolens-recording-data.zip"
URL = f"https://github.com/hbhjt/flight-risk-system/releases/download/{TAG}/{ASSET}"
SHA256 = "02d953b9fcca5c009c6cae656ec978b4f9ebf7d37c4f28deadc095ccbe91fa64"
BUNDLE_BYTES = 106976303


def download_bundle(archive):
    # Keep completed, individually verified parts when a connection or run stops.
    chunk_size = 4 * 1024 * 1024
    hashes = json.loads((ROOT / "scripts" / "recording_parts.json").read_text(encoding="utf-8"))
    parts = CACHE / "downloads" / SHA256
    parts.mkdir(parents=True, exist_ok=True)

    def fetch_part(index):
        part = parts / f"{index:03d}"
        start = index * chunk_size
        end = min(start + chunk_size, BUNDLE_BYTES) - 1
        size = end - start + 1
        if part.is_file() and part.stat().st_size == size:
            if hashlib.sha256(part.read_bytes()).hexdigest() == hashes[index]:
                return size
        received = bytearray()
        stalls = 0
        while len(received) < size:
            position = start + len(received)
            request = urllib.request.Request(
                f"{URL}?start={position}&end={end}&retry={stalls}",
                headers={"User-Agent": "AEROLENS-recording", "Range": f"bytes={position}-{end}"},
            )
            try:
                with urllib.request.urlopen(request, timeout=60) as source:
                    if source.headers.get("Content-Range") != f"bytes {position}-{end}/{BUNDLE_BYTES}":
                        raise OSError("下载服务未返回所请求的数据段")
                    while len(received) < size:
                        block = source.read(min(65536, size - len(received)))
                        if not block:
                            break
                        received.extend(block)
            except (OSError, http.client.HTTPException) as exc:
                reason = str(exc).split("?")[0][:120]
            else:
                reason = "数据段提前结束"
            if start + len(received) > position:
                stalls = 0
            else:
                stalls += 1
                if stalls >= 6:
                    raise OSError(f"{reason}。请重新运行以续传，或用 --bundle 指定本地 ZIP。")
                time.sleep(min(2 ** stalls, 12))
        if hashlib.sha256(received).hexdigest() != hashes[index]:
            raise ValueError(f"第 {index + 1} 段校验失败，请重新运行以续传。")
        with tempfile.NamedTemporaryFile(dir=parts, delete=False) as out:
            out.write(received)
            part_temp = out.name
        os.replace(part_temp, part)
        return size

    received_bytes = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(fetch_part, i) for i in range(len(hashes))]
        for future in as_completed(futures):
            received_bytes += future.result()
            print(f"已校验 {received_bytes / BUNDLE_BYTES:.0%}", flush=True)
    with archive.open("wb") as out:
        for index in range(len(hashes)):
            with (parts / f"{index:03d}").open("rb") as part:
                shutil.copyfileobj(part, out)


def prepare_bundle(local_bundle):
    target = CACHE / SHA256
    if (target / ".ready").is_file():
        return target
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        stage = Path(tmp)
        archive = local_bundle or stage / ASSET
        if not local_bundle:
            print(f"正在下载演示数据和网页（约 102 MiB）\n{URL}", flush=True)
            download_bundle(archive)
        digest = hashlib.sha256()
        with archive.open("rb") as src:
            for chunk in iter(lambda: src.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != SHA256:
            raise ValueError("演示包 SHA-256 不匹配，请重新下载对应版本。")
        unpacked = stage / "content"
        with zipfile.ZipFile(archive) as z:
            z.extractall(unpacked)  # The digest pins the entire maintainer-published archive.
        for name in ["artifacts/flight.sqlite", "artifacts/predictions.sqlite", "frontend/dist/index.html"]:
            if not (unpacked / name).is_file():
                raise ValueError(f"演示包缺少 {name}")
        (unpacked / ".ready").touch()
        try:
            unpacked.rename(target)
        except OSError:
            if not (target / ".ready").is_file():
                raise
    return target


def prepare_python():
    env = CACHE / f"venv-{sys.version_info.major}.{sys.version_info.minor}"
    executable = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    requirements = ROOT / "requirements-demo.txt"
    marker = env / ("requirements-" + hashlib.sha256(requirements.read_bytes()).hexdigest())
    if not marker.is_file() or not executable.is_file():
        print("正在准备独立的 Python 演示环境…", flush=True)
        venv.EnvBuilder(with_pip=True).create(env)
        subprocess.run([str(executable), "-m", "pip", "install", "--disable-pip-version-check",
                        "-r", str(requirements)], check=True)
        marker.touch()
    return str(executable)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", type=Path, help="使用已下载的同版本 ZIP")
    parser.add_argument("--port", type=int, default=18000, help="本机端口，默认 18000")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error("请使用 Python 3.10 或更新版本。")
    if not 1 <= args.port <= 65535:
        parser.error("端口应在 1 至 65535 之间。")
    CACHE.mkdir(parents=True, exist_ok=True)
    payload = prepare_bundle(args.bundle)
    executable = prepare_python()
    env = {**os.environ,
           "FLIGHT_DB": str(payload / "artifacts/flight.sqlite"),
           "FLIGHT_PREDICTIONS": str(payload / "artifacts/predictions.sqlite"),
           "FLIGHT_FRONTEND_DIST": str(payload / "frontend/dist")}
    print(f"浏览器打开 http://localhost:{args.port}/ ，按 Ctrl+C 停止。", flush=True)
    return subprocess.call([executable, "-m", "uvicorn", "backend.app:app",
                            "--host", "127.0.0.1", "--port", str(args.port)], cwd=ROOT, env=env)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(0)
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        sys.exit(f"启动失败：{exc}")
