#!/usr/bin/env python3
"""
Chat Ledger — local web app launcher.

Starts a small local web server (Python standard library only — no
installs, no internet connection required) that serves the Chat
Ledger search tool, and opens it automatically in your default
browser. All parsing and searching happens inside the browser tab on
your own machine; nothing is uploaded anywhere, and the server only
answers requests from this computer (127.0.0.1).

Run:
    python3 run.py

Stop:
    Press Ctrl+C in this window, or just close the window.
"""

import http.server
import os
import platform
import shutil
import socket
import socketserver
import subprocess
import sys
import threading
import time
import webbrowser

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")


def open_app_window(url: str) -> bool:
    """Open the URL as a clean, borderless 'app window' using an installed
    Chromium-based browser (Chrome or Edge), so it looks like a real desktop
    app instead of a browser tab. Returns True if it launched one.
    Falls back to the normal default browser if none is found.
    """
    system = platform.system()
    candidates = []

    if system == "Windows":
        candidates = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ]
    elif system == "Darwin":
        candidates = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        ]
    else:  # Linux and others
        for name in ("google-chrome", "google-chrome-stable", "chromium-browser", "chromium", "microsoft-edge"):
            path = shutil.which(name)
            if path:
                candidates.append(path)

    for path in candidates:
        if os.path.exists(path):
            try:
                subprocess.Popen([path, f"--app={url}", "--window-size=1120,800"])
                return True
            except Exception:
                continue

    return False


def find_free_port(start: int = 8765, tries: int = 50) -> int:
    for port in range(start, start + tries):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("Could not find a free port on this machine.")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """Serves the static/ folder and keeps the console output minimal."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def log_message(self, format, *args):  # noqa: A002
        pass


def main() -> None:
    if not os.path.isdir(STATIC_DIR):
        print(f"Error: could not find the 'static' folder next to run.py ({STATIC_DIR}).")
        sys.exit(1)

    port = find_free_port()
    httpd = socketserver.TCPServer(("127.0.0.1", port), QuietHandler)
    url = f"http://127.0.0.1:{port}/index.html"

    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()

    print("=" * 56)
    print(" Chat Ledger is running locally.")
    print(f" Open manually at: {url}")
    print(" Press Ctrl+C here to stop the app.")
    print("=" * 56)

    # The server socket is already listening at this point (TCPServer binds
    # in its constructor), so there's no need to wait before opening it.
    if not open_app_window(url):
        webbrowser.open(url)

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping Chat Ledger...")
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()
