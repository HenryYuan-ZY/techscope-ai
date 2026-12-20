"""Download or start the pinned Windows x64 local model runtime."""

import argparse
from dataclasses import dataclass
from hashlib import file_digest
from pathlib import Path
import platform
import shutil
import sys
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen
from zipfile import ZipFile

CACHE = Path(__file__).resolve().parent / ".research" / "windows-qwen"
MIB = 1024 * 1024


@dataclass(frozen=True)
class Asset:
    filename: str
    url: str
    size: int
    sha256: str


MODEL = Asset(
    "qwen2.5-1.5b-instruct-q4_k_m.gguf",
    "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/"
    "91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf",
    1117320736,
    "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
)
RUNTIME = Asset(
    "llama-b13526-bin-win-cpu-x64.zip",
    "https://github.com/ggml-org/llama.cpp/releases/download/b13526/llama-b13526-bin-win-cpu-x64.zip",
    27726376,
    "143ba3c139075cff930f65b2a8a042e4fdfbb1494df7d594e785d2d8a5477be2",
)


def verify(path, asset):
    if not path.is_file():
        raise FileNotFoundError(f"{asset.filename} is missing. Run setup_qwen_windows.bat.")
    if path.stat().st_size != asset.size:
        raise ValueError(f"Unexpected file size for {asset.filename}. Run setup_qwen_windows.bat to repair it.")
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != asset.sha256:
            raise ValueError(f"SHA-256 did not match for {asset.filename}. Run setup_qwen_windows.bat to repair it.")


def download(asset, directory):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / asset.filename
    try:
        verify(target, asset)
    except FileNotFoundError:
        pass
    except ValueError:
        print(f"Replacing the invalid cached copy of {asset.filename} after verification.", flush=True)
    else:
        print(f"Verified cached file: {asset.filename}", flush=True)
        return target

    print(f"Downloading {asset.filename} from {asset.url}", flush=True)
    temporary = None
    try:
        request = Request(asset.url, headers={"User-Agent": "TechScope AI Windows setup"})
        with NamedTemporaryFile(dir=directory, suffix=".part", delete=False) as output:
            temporary = Path(output.name)
            with urlopen(request, timeout=60) as response:
                received = 0
                next_update = 64 * MIB
                while chunk := response.read(MIB):
                    received += len(chunk)
                    if received > asset.size:
                        raise ValueError(f"The download for {asset.filename} exceeded its verified size.")
                    output.write(chunk)
                    if received >= next_update:
                        print(f"  {100 * received / asset.size:.0f}% downloaded", flush=True)
                        next_update += 64 * MIB
        verify(temporary, asset)
        temporary.replace(target)
        print(f"SHA-256 verified: {asset.filename}", flush=True)
        return target
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def verified_runtime(archive_path, destination):
    # The archive is pinned and verified before its members are read.
    verify(archive_path, RUNTIME)
    with ZipFile(archive_path) as archive:
        programs = [name for name in archive.namelist() if Path(name).name == "llama-server.exe"]
        if len(programs) != 1:
            raise ValueError("The verified llama.cpp archive has an unexpected layout.")
        for member in archive.infolist():
            if Path(member.filename).suffix.lower() not in {".exe", ".dll"}:
                continue
            installed = destination / member.filename
            if not installed.is_file() or installed.stat().st_size != member.file_size:
                raise ValueError("The installed llama.cpp runtime is incomplete. Run setup_qwen_windows.bat.")
            with installed.open("rb") as disk, archive.open(member) as packaged:
                if file_digest(disk, "sha256").digest() != file_digest(packaged, "sha256").digest():
                    raise ValueError("An installed llama.cpp file failed verification. Run setup_qwen_windows.bat.")
        return destination / programs[0]


def setup():
    # Existing verified assets are reused. Reserve space for the ZIP, model and unpacked runtime.
    if shutil.disk_usage(CACHE.parent).free < 2 * 1024**3 and not all(
        (CACHE / asset.filename).is_file() for asset in (MODEL, RUNTIME)
    ):
        raise OSError("Free at least 2 GB of disk space before downloading the optional model.")
    archive_path = download(RUNTIME, CACHE)
    download(MODEL, CACHE)
    destination = CACHE / "runtime"
    try:
        verified_runtime(archive_path, destination)
    except ValueError:
        verify(archive_path, RUNTIME)
        with ZipFile(archive_path) as archive:
            archive.extractall(destination)
        verified_runtime(archive_path, destination)


def model_command(port):
    model_path = CACHE / MODEL.filename
    print("Checking the local model and llama.cpp files...", flush=True)
    verify(model_path, MODEL)
    server = verified_runtime(CACHE / RUNTIME.filename, CACHE / "runtime")
    command = [
        str(server), "--model", str(model_path), "--host", "127.0.0.1", "--port", str(port),
        "--threads", "2", "-c", "4096", "--parallel", "1", "--n-gpu-layers", "0",
        "--alias", "qwen2.5-1.5b-instruct",
    ]
    return command, server.parent


def start():
    from local_services import ensure_model, stop

    port, process = ensure_model()
    status = "already running" if process is None else "ready"
    print(f"Qwen {status}: http://127.0.0.1:{port}/health", flush=True)
    if process is None:
        return 0
    try:
        return process.wait()
    finally:
        stop(process)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("setup", "start"))
    args = parser.parse_args()
    if sys.platform != "win32" or platform.machine().upper() not in {"AMD64", "X86_64"}:
        print("ERROR: These model scripts require Windows x64.", file=sys.stderr)
        return 1
    try:
        if args.action == "setup":
            CACHE.parent.mkdir(parents=True, exist_ok=True)
            setup()
            return 0
        return start()
    except KeyboardInterrupt:
        return 130 if args.action == "setup" else 0
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
