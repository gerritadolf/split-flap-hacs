# Split-Flap Home Assistant Integration (HACS)

This integration connects Home Assistant to the Split-Flap ESP hub from this project.

## Features (Core)

- UI-based setup (Config Flow) with `Host/IP` and `Port`
- Connection validation via `GET /health` and `GET /settings`
- Control of:
  - Mode (`text`, `clock`, `date`, `countdown`)
  - Text alignment (`left`, `center`, `right`)
  - Flap speed (`1..100`)
  - Text message (`inputText`)
  - Countdown target date/time
- Actions:
  - Reboot
  - Reset Unit Calibration
  - Optional: OTA Mode (if enabled)
  - Optional: Reset WiFi (if enabled)
- Status sensors:
  - Version
  - Unit Count
  - Last Message Received

Note: Scheduled messages are intentionally not included in this version.

## Folder Structure

These files are prepared for a separate HACS repository:

- `hacs/hacs.json`
- `hacs/custom_components/split_flap/...`

If you create a dedicated HACS repo, copy the contents of `hacs/` into the repo root so it looks like this:

- `hacs.json`
- `custom_components/split_flap/...`

## Installation (HACS)

1. Create a repository with the contents of `hacs/`.
2. Open HACS in Home Assistant.
3. Add your repository under "Custom repositories" (category: `Integration`).
4. Install the "Split-Flap" integration.
5. Restart Home Assistant.
6. Add the integration via "Settings -> Devices & Services".
7. Enter `Host/IP` (required) and optionally `Port` (default `80`).

## API Endpoints Used

The integration uses these ESP firmware endpoints:

- `GET /health`
- `GET /settings`
- `POST /`
- `GET /reboot`
- `GET /reset-units`
- optional `GET /ota`
- optional `GET /reset-wifi`

## Notes

- For ESP-01, `SERIAL_ENABLE` must be set to `false` in ESPMaster so I2C remains enabled.
- Umlaut mapping follows the web UI behavior: `ä -> $`, `ö -> &`, `ü -> #` (case-insensitive).
- For `POST /`, redirect responses (`302/303`) are treated as success.
