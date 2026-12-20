"""Validate and run the existing Dashboard on a loopback port."""

import argparse
from importlib import import_module
from pathlib import Path
import socket
import sys

ROOT = Path(__file__).resolve().parent


def check_project():
    from analysis import load_data, validate
    from research import ResearchStore, load_disclosures

    financials, segments, sources = load_data()
    checks = validate(financials, segments, sources)
    failed = [name for name, passed in checks.items() if not passed]
    if failed:
        raise ValueError("Financial data validation failed: " + "; ".join(failed))
    if not load_disclosures():
        raise ValueError("The research evidence snapshot is empty.")
    import_module("report_export")
    # Surface unreadable or unwritable SQLite storage before opening the browser.
    ResearchStore()
    print(f"Project check passed: {len(financials)} financial rows and {len(segments)} segment rows.", flush=True)


def available_port(first, last):
    for port in range(first, last + 1):
        with socket.socket() as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise OSError(f"Local ports {first}-{last} are occupied or unavailable.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check data and storage, then exit.")
    parser.add_argument("--headless", action="store_true", help="Start without opening a browser.")
    parser.add_argument("--with-model", action="store_true", help="Also start or reuse local Qwen.")
    args = parser.parse_args()
    try:
        if args.check:
            check_project()
            return 0
        from local_services import launch
        return launch(with_model=args.with_model, headless=args.headless)
    except KeyboardInterrupt:
        return 0
    except Exception as error:
        print(f"ERROR: {error}", file=sys.stderr)
        print("Run setup_windows.bat from the fully extracted project folder and check WINDOWS_GUIDE.md.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
