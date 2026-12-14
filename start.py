#!/usr/bin/env python3
"""Start the gym backend and frontend together on macOS or Windows."""

import argparse
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path


PROJECT = Path(__file__).resolve().parent
CHECKIN_URL = "http://localhost:5173/checkin"
ADMIN_URL = "http://localhost:5173/admin/login"
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def port_in_use(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.5):
            return True
    except OSError:
        return False


def response_at(url):
    try:
        with HTTP.open(url, timeout=2) as response:
            return response.read(32768)
    except (OSError, urllib.error.URLError):
        return b""


def backend_ready():
    try:
        data = json.loads(response_at("http://127.0.0.1:8000/openapi.json"))
        return isinstance(data, dict) and data.get("info", {}).get("title") == "Gym Face Check-in Management System"
    except (ValueError, TypeError):
        return False


def frontend_ready():
    page = response_at("http://127.0.0.1:5173/checkin")
    return b"Gym Face Recognition Management System" in page and b"/src/main.js" in page


def launch(script_name):
    script = PROJECT / "scripts" / script_name
    if sys.platform == "darwin":
        command = ["/bin/zsh", str(script)]
        options = {"start_new_session": True}
    else:
        powershell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
        if not powershell:
            raise RuntimeError("PowerShell is required to start this project on Windows.")
        command = [powershell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)]
        options = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    print(f"Starting {script_name}...", flush=True)
    return subprocess.Popen(command, cwd=PROJECT, **options)


def wait_until_ready(name, ready, process, timeout=300):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"{name} exited with code {process.returncode}. See the error above.")
        if ready():
            print(f"{name} ready.", flush=True)
            return
        time.sleep(0.7)
    raise RuntimeError(f"{name} did not become ready within {timeout} seconds.")


def stop_process(process):
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    else:
        try:
            os.killpg(process.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            process.kill()
        else:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        process.wait()


def main():
    parser = argparse.ArgumentParser(description="Start the gym check-in website and API together.")
    parser.add_argument("--no-browser", action="store_true", help="Do not open the check-in page automatically")
    args = parser.parse_args()

    if sys.version_info < (3, 9):
        print("Python 3.9 or newer is required to run the launcher.", file=sys.stderr)
        return 1
    if sys.platform != "darwin" and os.name != "nt":
        print("This launcher supports macOS and Windows.", file=sys.stderr)
        return 1
    if not (PROJECT / "backend" / ".env").is_file():
        print(
            "Missing backend/.env. Copy backend/.env.example to backend/.env and set your credentials first.",
            file=sys.stderr,
        )
        return 1

    owned = []
    try:
        services = (
            ("Backend", 8000, backend_ready, "start-backend-macos.sh" if sys.platform == "darwin" else "start-backend-windows.ps1"),
            ("Frontend", 5173, frontend_ready, "start-frontend-macos.sh" if sys.platform == "darwin" else "start-frontend-windows.ps1"),
        )
        for name, port, ready, script in services:
            if port_in_use(port):
                if not ready():
                    raise RuntimeError(f"Port {port} is already used by another service. Stop it and try again.")
                print(f"{name} is already running on port {port}.", flush=True)
                continue
            process = launch(script)
            owned.append(process)
            wait_until_ready(name, ready, process)

        print(f"Check-in: {CHECKIN_URL}")
        print(f"Staff portal: {ADMIN_URL}")
        if not args.no_browser:
            webbrowser.open(CHECKIN_URL)
        if not owned:
            print("Both services were already running.")
            return 0
        print("Press Ctrl+C to stop the services started by this script.", flush=True)
        while True:
            for process in owned:
                if process.poll() is not None:
                    raise RuntimeError("A project service stopped unexpectedly. See the output above.")
            time.sleep(0.7)
    except KeyboardInterrupt:
        print("\nStopping project services...", flush=True)
        return 0
    except (OSError, RuntimeError) as error:
        print(f"Startup failed: {error}", file=sys.stderr)
        return 1
    finally:
        for process in reversed(owned):
            stop_process(process)


if __name__ == "__main__":
    raise SystemExit(main())
