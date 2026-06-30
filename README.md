# Hotellteknikeren StreamBox

Hotellteknikeren StreamBox is a lightweight open source appliance for Raspberry Pi OS Lite.

It automatically starts Chromium in kiosk mode on boot and opens a configured Vimeo Events URL for unattended playback.

## Features

- Raspberry Pi OS Lite target
- Python 3.12 launcher
- Chromium kiosk mode startup
- Vimeo URL loaded from JSON config
- Hidden mouse cursor in kiosk session
- Automatic Chromium restart on crash
- systemd service for boot-time start
- Single-command installer

## Requirements

- Raspberry Pi OS Lite
- Python 3.12 package availability
- Chromium browser package availability
- Internet connection during install

## Configuration

Edit [config/settings.json](config/settings.json):

```json
{
	"vimeo_url": "https://vimeo.com/event/replace-with-your-event-id",
	"chromium_binary": "",
	"restart_delay_seconds": 3
}
```

- `vimeo_url`: Vimeo Events URL to open at startup.
- `chromium_binary`: Optional full path to Chromium binary. Leave empty to auto-detect.
- `restart_delay_seconds`: Delay before restart when Chromium exits unexpectedly.

## Installation

Run on Raspberry Pi OS Lite:

```bash
cd /path/to/hotellteknikeren-streambox
chmod +x installer/install.sh scripts/start_streambox.sh
sudo ./installer/install.sh
```

The installer will:

- Install required apt packages
- Copy project to `/opt/hotellteknikeren-streambox`
- Install and enable `streambox.service`
- Start StreamBox immediately

## Service Management

```bash
sudo systemctl status streambox.service
sudo systemctl restart streambox.service
sudo journalctl -u streambox.service -f
```

## Repository Layout

- backend/
- frontend/
- config/
- docs/
- installer/
- player/
- scripts/
- services/
- tests/

## License

This project is distributed under the terms of the MIT License. See the LICENSE file for details.
