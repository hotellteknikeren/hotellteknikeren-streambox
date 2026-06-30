#!/usr/bin/env python3
"""Hotellteknikeren StreamBox kiosk launcher."""

from __future__ import annotations

import argparse
import json
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

DEFAULT_RESTART_DELAY_SECONDS = 3
DEFAULT_URL = "https://vimeo.com/event/replace-with-your-event-id"
CHROMIUM_CANDIDATES = ("chromium-browser", "chromium")

stop_requested = False
current_process: subprocess.Popen[str] | None = None


def log(message: str) -> None:
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}", flush=True)


def load_settings(config_path: Path) -> dict[str, Any]:
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as handle:
        raw = json.load(handle)

    if not isinstance(raw, dict):
        raise ValueError("Config file must contain a JSON object")

    url = str(raw.get("vimeo_url", DEFAULT_URL)).strip()
    if not url.startswith(("http://", "https://")):
        raise ValueError("vimeo_url must start with http:// or https://")

    restart_delay = raw.get("restart_delay_seconds", DEFAULT_RESTART_DELAY_SECONDS)
    try:
        restart_delay = int(restart_delay)
    except (TypeError, ValueError) as exc:
        raise ValueError("restart_delay_seconds must be an integer") from exc

    if restart_delay < 1:
        raise ValueError("restart_delay_seconds must be >= 1")

    chromium_binary = str(raw.get("chromium_binary", "")).strip()

    return {
        "vimeo_url": url,
        "chromium_binary": chromium_binary,
        "restart_delay_seconds": restart_delay,
    }


def resolve_chromium_binary(configured_binary: str) -> str:
    if configured_binary:
        binary_path = shutil.which(configured_binary) if "/" not in configured_binary else configured_binary
        if binary_path:
            return binary_path
        raise FileNotFoundError(f"Configured Chromium binary not found: {configured_binary}")

    for candidate in CHROMIUM_CANDIDATES:
        binary_path = shutil.which(candidate)
        if binary_path:
            return binary_path

    raise FileNotFoundError("Could not find Chromium binary (tried chromium-browser and chromium)")


def build_chromium_command(binary: str, url: str) -> list[str]:
    return [
        binary,
        "--kiosk",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-translate",
        "--disable-infobars",
        "--autoplay-policy=no-user-gesture-required",
        "--check-for-update-interval=31536000",
        url,
    ]


def handle_termination(signum: int, _frame: Any) -> None:
    del signum
    global stop_requested
    stop_requested = True

    if current_process and current_process.poll() is None:
        log("Stopping Chromium...")
        current_process.terminate()


def run(settings: dict[str, Any]) -> int:
    chromium_binary = resolve_chromium_binary(settings["chromium_binary"])
    command = build_chromium_command(chromium_binary, settings["vimeo_url"])
    restart_delay = settings["restart_delay_seconds"]

    log(f"Using Chromium binary: {chromium_binary}")
    log(f"Opening URL: {settings['vimeo_url']}")

    global current_process

    while not stop_requested:
        log("Starting Chromium kiosk process")
        current_process = subprocess.Popen(command, text=True)
        exit_code = current_process.wait()

        if stop_requested:
            break

        log(f"Chromium exited with code {exit_code}. Restarting in {restart_delay}s...")
        time.sleep(restart_delay)

    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Hotellteknikeren StreamBox launcher")
    parser.add_argument(
        "--config",
        default="config/settings.json",
        help="Path to settings.json (default: config/settings.json)",
    )
    return parser.parse_args()


def main() -> int:
    signal.signal(signal.SIGINT, handle_termination)
    signal.signal(signal.SIGTERM, handle_termination)

    args = parse_args()
    config_path = Path(args.config).expanduser().resolve()

    try:
        settings = load_settings(config_path)
        return run(settings)
    except Exception as exc:  # noqa: BLE001
        log(f"Fatal error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
