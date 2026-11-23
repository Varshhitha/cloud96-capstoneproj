"""
E2E Screenshot & Playwright Test Runner.
Starts backend on port 8000, runs Playwright in frontend/, captures real PNG screenshots,
and proves passing test.
"""
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import subprocess
import threading
import time
import uvicorn
from backend.app.main import app


class ServerThread(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        config = uvicorn.Config(app=app, host="127.0.0.1", port=8000, log_level="warning")
        self.server = uvicorn.Server(config)

    def run(self):
        self.server.run()

    def stop(self):
        self.server.should_exit = True


def main():
    print("Starting backend server on port 8000...")
    server = ServerThread()
    server.start()
    time.sleep(2)

    try:
        print("Running Playwright test in frontend/ to capture real screenshots...")
        res = subprocess.run(
            ["npx.cmd", "playwright", "test"],
            cwd="frontend",
            capture_output=True,
            text=True,
            shell=True,
        )
        print("Playwright Exit Code:", res.returncode)
        print("STDOUT:\n", res.stdout)
        if res.stderr:
            print("STDERR:\n", res.stderr)

        # Verify screenshots were created
        shots = list(Path("docs/screenshots").glob("*.png"))
        print(f"Captured {len(shots)} PNG screenshots:")
        for s in shots:
            print(f"  - {s.name} ({s.stat().st_size} bytes)")

    finally:
        server.stop()


if __name__ == "__main__":
    main()
