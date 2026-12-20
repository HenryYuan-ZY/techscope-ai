"""Coordinate local Dashboard and Qwen processes without replacing other services."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from time import monotonic, sleep
from urllib.request import ProxyHandler, build_opener
import webbrowser

ROOT = Path(__file__).resolve().parent
STATE = ROOT / ".research"
HTTP = build_opener(ProxyHandler({}))


def endpoint(port, path):
    try:
        with HTTP.open(f"http://127.0.0.1:{port}{path}", timeout=1) as response:
            return response.read(16384)
    except OSError:
        return b""


def dashboard_ready(port):
    return endpoint(port, "/_stcore/health").strip() == b"ok"


def model_ready(port):
    if b'"ok"' not in endpoint(port, "/health"):
        return False
    try:
        models = json.loads(endpoint(port, "/v1/models"))["data"]
        return any(model["id"] == "qwen2.5-1.5b-instruct" for model in models)
    except (ValueError, TypeError, KeyError):
        return False


def listening(port):
    with socket.socket() as probe:
        probe.settimeout(.2)
        return probe.connect_ex(("127.0.0.1", port)) == 0


@contextmanager
def start_lock(service):
    STATE.mkdir(exist_ok=True)
    with (STATE / f"{service}.lock").open("a+b") as handle:
        handle.seek(0, os.SEEK_END)
        if not handle.tell():
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        if sys.platform == "win32":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        # Closing the descriptor releases the startup lock, including on failures.
        yield


def wait_ready(process, ready, seconds, name):
    deadline = monotonic() + seconds
    while monotonic() < deadline:
        if process is not None and process.poll() is not None:
            raise OSError(f"{name} exited with code {process.returncode}.")
        if ready():
            return
        sleep(.3)
    raise OSError(f"{name} health check timed out.")


def stop(process):
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def ensure_dashboard():
    from local_dashboard import available_port
    with start_lock("dashboard"):
        record = STATE / "dashboard-port.txt"
        if record.exists():
            try:
                saved_port = int(record.read_text(encoding="ascii"))
            except ValueError:
                saved_port = 0
            if 8501 <= saved_port <= 8510 and dashboard_ready(saved_port):
                return saved_port, None
        port = available_port(8501, 8510)
        command = [
            sys.executable, "-m", "streamlit", "run", str(ROOT / "app.py"),
            "--server.address=127.0.0.1", f"--server.port={port}", "--server.headless=true",
        ]
        process = subprocess.Popen(command, cwd=ROOT)
        try:
            wait_ready(process, lambda: dashboard_ready(port), 35, "Dashboard")
            record.write_text(str(port), encoding="ascii")
        except BaseException:
            stop(process)
            raise
        return port, process


def ensure_model(require_windows=True):
    from windows_model import model_command
    port = int(os.environ.get("TECHSCOPE_MODEL_PORT", "8089"))
    if not 1024 <= port <= 65535:
        raise ValueError("TECHSCOPE_MODEL_PORT must be between 1024 and 65535.")
    with start_lock("model"):
        if model_ready(port):
            return port, None
        if listening(port):
            raise OSError(f"Port {port} is occupied and does not identify a ready TechScope Qwen service.")
        if require_windows and sys.platform != "win32":
            raise OSError("Start the verified Linux Qwen service separately, or use Rules mode.")
        command, cwd = model_command(port)
        print("Loading verified local Qwen model...", flush=True)
        process = subprocess.Popen(command, cwd=cwd)
        try:
            wait_ready(process, lambda: model_ready(port), 90, "Qwen")
        except BaseException:
            stop(process)
            raise
        return port, process


def launch(with_model=False, headless=False):
    from local_dashboard import check_project
    app = model = None
    try:
        check_project()
        port, app = ensure_dashboard()
        address = f"http://127.0.0.1:{port}"
        status = "already running" if app is None else "ready"
        print(f"Dashboard {status}: {address}", flush=True)
        if not headless:
            webbrowser.open(address)
        if with_model:
            try:
                model_port, model = ensure_model()
                status = "already running" if model is None else "ready"
                print(f"Qwen {status}: http://127.0.0.1:{model_port}/health", flush=True)
            except (OSError, ValueError) as error:
                print(f"Qwen unavailable: {error}\nDashboard and Rules mode remain ready.", flush=True)
                if app is None:
                    return 1
        if app is not None or model is not None:
            print("Keep this window open. Press Ctrl+C to stop the services started here.", flush=True)
        while app is not None or model is not None:
            if app is not None and app.poll() is not None:
                raise OSError(f"Dashboard exited with code {app.returncode}.")
            if model is not None and model.poll() is not None:
                print(f"Qwen exited with code {model.returncode}. Rules mode is still available.", flush=True)
                model = None
                if app is None:
                    return 1
            sleep(.5)
        return 0
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    finally:
        stop(model)
        stop(app)
