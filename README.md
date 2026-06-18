<p align="center">
  <img src="assets/rov-commander-banner.svg" alt="ROV Commander Raspberry Pi FastAPI Server banner" width="100%">
</p>

<h1 align="center">ROV Commander</h1>

<p align="center">
  Raspberry Pi 5 FastAPI control server for an ROV with live camera streaming, sonar autopilot, motor control, and Arduino sensor integration.
</p>

<p align="center">
  <a href="#api-reference">API Reference</a>
  |
  <a href="#project-architecture">Architecture</a>
  |
  <a href="#installation">Installation</a>
  |
  <a href="https://github.com/Azrul16/ROV-Commander-Flutter-App">Flutter App</a>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Control_API-009688?style=for-the-badge&logo=fastapi&logoColor=white">
  <img alt="Raspberry Pi" src="https://img.shields.io/badge/Raspberry_Pi-5-C51A4A?style=for-the-badge&logo=raspberrypi&logoColor=white">
  <img alt="Flutter companion app" src="https://img.shields.io/badge/Flutter-Companion_App-02569B?style=for-the-badge&logo=flutter&logoColor=white">
</p>

## Overview

ROV Commander is a complete Raspberry Pi-side control server for a surveillance ROV. This repository contains the backend that runs on the Raspberry Pi and exposes the API consumed by the companion Flutter mobile application:

[Azrul16/ROV-Commander-Flutter-App](https://github.com/Azrul16/ROV-Commander-Flutter-App)

The backend controls a two-wheel L298N motor driver, streams live MJPEG video from the Raspberry Pi camera, reads three HC-SR04 sonar sensors, and receives water/soil sensor data from an Arduino over USB serial.

The server starts in manual mode by default. Autopilot mode uses sonar readings to move forward, correct around side obstacles, reverse when blocked, and turn toward the clearer path.

## Features

- FastAPI backend running on port `8000`
- Manual movement API for `forward`, `backward`, `left`, `right`, and `stop`
- Sonar-assisted autopilot mode
- Emergency stop and emergency clear endpoints
- Live MJPEG camera stream
- Arduino serial integration for HW-038 water and HW-080 soil sensors
- Shared real-time state endpoint for mobile dashboards
- Basic browser dashboard at `/`
- Swagger UI at `/docs`
- systemd service for Raspberry Pi autostart

## System Diagram

```text
Flutter Mobile App
        |
        | HTTP + MJPEG stream
        v
ROV Commander FastAPI Server
        |
        |-- MotorController -> L298N -> DC motors
        |-- SonarService -> 3x HC-SR04 sensors
        |-- CameraService -> Picamera2 -> /video stream
        |-- ArduinoService -> USB serial -> water and soil sensors
        `-- AutopilotController -> sonar-based movement decisions
```

## Project Architecture

```text
rov_raspberry_pi_project/
|-- README.md
|-- main.py
|-- config.py
|-- schemas.py
|-- shared_state.py
|-- requirements.txt
|-- assets/
|   `-- rov-commander-banner.svg
|-- arduino/
|   `-- rov_sensors.ino
|-- controllers/
|   |-- __init__.py
|   |-- autopilot_controller.py
|   `-- motor_controller.py
|-- services/
|   |-- __init__.py
|   |-- arduino_service.py
|   |-- camera_service.py
|   `-- sonar_service.py
|-- systemd/
|   `-- rov-server.service
`-- tests/
    |-- arduino_sensor_test.py
    |-- test_car.py
    `-- three_sonar_test.py
```

## File Responsibilities

| Path | Purpose |
| --- | --- |
| `main.py` | FastAPI app, route definitions, CORS setup, startup/shutdown lifecycle |
| `config.py` | GPIO pins, speed settings, sonar thresholds, camera settings, Arduino serial settings |
| `schemas.py` | Pydantic request models for mode and movement commands |
| `shared_state.py` | Thread-safe shared state for vehicle, sonar, Arduino, and camera data |
| `assets/rov-commander-banner.svg` | README banner artwork for ROV Commander branding |
| `controllers/motor_controller.py` | L298N motor control, movement commands, emergency lock behavior |
| `controllers/autopilot_controller.py` | Background autopilot loop and obstacle-avoidance decisions |
| `services/sonar_service.py` | HC-SR04 scanning, filtering, obstacle detection, shared sonar state updates |
| `services/camera_service.py` | Picamera2 capture loop, OpenCV frame overlay, MJPEG stream generator |
| `services/arduino_service.py` | USB serial connection, Arduino line parsing, water/soil state updates |
| `arduino/rov_sensors.ino` | Arduino sketch for water and soil sensor readings |
| `systemd/rov-server.service` | Production autostart service for Raspberry Pi OS |
| `tests/` | Hardware test scripts for motors, sonar sensors, and Arduino serial input |

## Companion Flutter App

This Raspberry Pi backend is designed to work with the ROV Commander Flutter mobile app:

```text
https://github.com/Azrul16/ROV-Commander-Flutter-App
```

The Flutter app should use this server's base URL, for example:

```text
http://192.168.1.193:8000
```

The mobile app can use `/status` for dashboard polling, `/control` for manual movement, `/mode` for manual/autopilot switching, `/video` for the live camera stream, and the emergency endpoints for safety control.

## Hardware

### Raspberry Pi

- Raspberry Pi 5
- Raspberry Pi camera compatible with Picamera2, such as OV5647
- L298N motor driver
- Two DC motors
- Three HC-SR04 ultrasonic sensors
- Arduino connected by USB serial
- HW-038 water sensor connected to Arduino `A0`
- HW-080 soil sensor connected to Arduino `A1`

### GPIO Pin Map

The project uses BCM GPIO numbering.

| Component | Signal | GPIO |
| --- | --- | ---: |
| Left motor | IN1 | 17 |
| Left motor | IN2 | 27 |
| Left motor | Enable PWM | 18 |
| Right motor | IN1 | 22 |
| Right motor | IN2 | 23 |
| Right motor | Enable PWM | 13 |
| Left sonar | Trigger | 5 |
| Left sonar | Echo | 6 |
| Center sonar | Trigger | 24 |
| Center sonar | Echo | 25 |
| Right sonar | Trigger | 16 |
| Right sonar | Echo | 20 |

Important: each HC-SR04 echo pin outputs 5V. Use a voltage divider or level shifter before connecting echo to the Raspberry Pi GPIO. A common divider is `1k ohm + 2k ohm`.

## Configuration

Edit `config.py` when pins, thresholds, serial settings, or camera settings need to change.

Key settings:

```python
DEFAULT_MANUAL_SPEED = 0.50
AUTOPILOT_FORWARD_SPEED = 0.42
AUTOPILOT_TURN_SPEED = 0.45
AUTOPILOT_REVERSE_SPEED = 0.35

EMERGENCY_DISTANCE_CM = 12.0
CENTER_BLOCK_DISTANCE_CM = 30.0
SIDE_BLOCK_DISTANCE_CM = 20.0

CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
CAMERA_FPS = 15

ARDUINO_PORT = "/dev/ttyACM0"
ARDUINO_BAUD_RATE = 9600
```

## Installation

On Raspberry Pi OS:

```bash
sudo apt update
sudo apt install -y \
  python3-venv \
  python3-picamera2 \
  python3-opencv \
  python3-numpy \
  python3-gpiozero \
  python3-lgpio
```

Clone or copy this project to the Raspberry Pi, then create the virtual environment with system packages enabled:

```bash
cd /home/pie/MOV
python3 -m venv --system-site-packages venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Allow the Pi user to read the Arduino serial port:

```bash
sudo usermod -aG dialout pie
```

Log out and back in after changing group membership.

## Arduino Setup

1. Open `arduino/rov_sensors.ino` in the Arduino IDE.
2. Connect the water sensor output to `A0`.
3. Connect the soil sensor output to `A1`.
4. Upload the sketch to the Arduino.
5. Confirm that the Arduino appears as `/dev/ttyACM0`, or update `ARDUINO_PORT` in `config.py`.

The Arduino sends serial lines in this format:

```text
WATER_RAW:430,WATER:1,SOIL_RAW:387,SOIL_WET:1
```

## Running the Server

Start the API manually:

```bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open these URLs from another device on the same network:

```text
http://<RASPBERRY_PI_IP>:8000
http://<RASPBERRY_PI_IP>:8000/docs
http://<RASPBERRY_PI_IP>:8000/status
http://<RASPBERRY_PI_IP>:8000/video
```

Example:

```text
http://192.168.1.193:8000
```

## systemd Autostart

The included service assumes:

- Linux user: `pie`
- Project directory: `/home/pie/MOV`
- Virtual environment: `/home/pie/MOV/venv`

Update `systemd/rov-server.service` if your username or project path is different.

Install and start the service:

```bash
sudo cp systemd/rov-server.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now rov-server.service
```

Useful service commands:

```bash
sudo systemctl status rov-server.service
sudo journalctl -u rov-server.service -f
sudo systemctl restart rov-server.service
sudo systemctl stop rov-server.service
```

## Hardware Test Scripts

Run these from the project root on the Raspberry Pi.

Motor test:

```bash
python tests/test_car.py
```

Three-sonar test:

```bash
python tests/three_sonar_test.py
```

Arduino sensor test:

```bash
python tests/arduino_sensor_test.py
```

## API Base URL

The server runs on port `8000`.

```text
http://<RASPBERRY_PI_IP>:8000
```

Example:

```text
http://192.168.1.193:8000
```

All mobile-app API requests should use this address as the base URL.

## Endpoint Summary

| Method | Endpoint | Response type | Purpose |
| --- | --- | --- | --- |
| `GET` | `/` | HTML | Basic browser dashboard |
| `GET` | `/health` | JSON | Check server and hardware availability |
| `GET` | `/status` | JSON | Read all vehicle and sensor data |
| `GET` | `/sonar` | JSON | Read three sonar sensors |
| `GET` | `/environment` | JSON | Read Arduino water and soil data |
| `GET` | `/video` | MJPEG stream | Receive live camera stream |
| `POST` | `/mode` | JSON | Change manual/autopilot mode |
| `POST` | `/control` | JSON | Send manual movement command |
| `POST` | `/emergency-stop` | JSON | Immediately stop and lock vehicle |
| `POST` | `/emergency-clear` | JSON | Clear emergency lock |
| `GET` | `/docs` | HTML | FastAPI Swagger documentation |
| `GET` | `/openapi.json` | JSON | OpenAPI schema |

## Common API Rules

Use JSON for request bodies:

```http
Content-Type: application/json
```

Sensor values can be `null` when hardware is disconnected, a timeout occurs, a reading has not arrived yet, or the server has just started.

Timestamp fields such as `updated_at` and `server_time` are Unix timestamps in seconds:

```json
{
  "updated_at": 1781645000.123
}
```

Standard FastAPI errors use this shape:

```json
{
  "detail": "Error description"
}
```

Validation errors use this shape:

```json
{
  "detail": [
    {
      "type": "validation_error_type",
      "loc": ["body", "field_name"],
      "msg": "Error description",
      "input": "invalid value"
    }
  ]
}
```

## API Reference

### `GET /health`

Checks whether the API server is online and reports basic hardware availability.

```bash
curl http://192.168.1.193:8000/health
```

Success response:

```json
{
  "status": "online",
  "default_mode": "manual",
  "camera_connected": true,
  "arduino_connected": true,
  "sonar_updated_at": 1781645000.123
}
```

Fields:

| Field | Type | Nullable | Description |
| --- | --- | ---: | --- |
| `status` | string | No | Server status, normally `online` |
| `default_mode` | string | No | Startup mode, currently `manual` |
| `camera_connected` | boolean | No | Whether the Pi camera initialized |
| `arduino_connected` | boolean | No | Whether Arduino serial is connected |
| `sonar_updated_at` | number | Yes | Last sonar update Unix timestamp |

The API can be online even when hardware is unavailable:

```json
{
  "status": "online",
  "default_mode": "manual",
  "camera_connected": false,
  "arduino_connected": false,
  "sonar_updated_at": null
}
```

### `GET /status`

Returns all current ROV data in one response. This is the recommended primary polling endpoint for a mobile dashboard.

```bash
curl http://192.168.1.193:8000/status
```

Success response:

```json
{
  "vehicle": {
    "mode": "manual",
    "movement": "stopped",
    "speed": 0.5,
    "emergency_stop": false,
    "autopilot_action": "inactive",
    "reason": "manual mode",
    "updated_at": 1781645000.123
  },
  "sonar": {
    "left_cm": 58.4,
    "center_cm": 74.2,
    "right_cm": 43.9,
    "obstacle_present": false,
    "updated_at": 1781645000.123
  },
  "arduino": {
    "connected": true,
    "water_raw": 430,
    "water_detected": true,
    "soil_raw": 387,
    "soil_wet": true,
    "error": null,
    "updated_at": 1781645000.123
  },
  "camera": {
    "connected": true,
    "frame_count": 5423,
    "object_detected": false,
    "object_detection_enabled": false,
    "updated_at": 1781645000.123
  },
  "server_time": 1781645000.456
}
```

Vehicle fields:

| Field | Type | Description |
| --- | --- | --- |
| `mode` | string | `manual` or `autopilot` |
| `movement` | string | `stopped`, `forward`, `backward`, `left`, or `right` |
| `speed` | number | Motor speed from `0.0` to `1.0` |
| `emergency_stop` | boolean | Whether emergency lock is active |
| `autopilot_action` | string | Current autonomous action |
| `reason` | string | Explanation of the current action |
| `updated_at` | number | Last vehicle-state update |

Possible `autopilot_action` values include:

```text
inactive
waiting
moving_forward
stopped
reversing
turning_left
turning_right
correcting_left
correcting_right
```

Sonar fields:

| Field | Type | Nullable | Description |
| --- | --- | ---: | --- |
| `left_cm` | number | Yes | Left HC-SR04 distance in centimetres |
| `center_cm` | number | Yes | Center HC-SR04 distance in centimetres |
| `right_cm` | number | Yes | Right HC-SR04 distance in centimetres |
| `obstacle_present` | boolean | No | Whether a configured threshold is crossed |
| `updated_at` | number | Yes | Last sonar scan timestamp |

Arduino fields:

| Field | Type | Nullable | Description |
| --- | --- | ---: | --- |
| `connected` | boolean | No | Arduino USB serial status |
| `water_raw` | integer | Yes | Raw HW-038 analog reading |
| `water_detected` | boolean | Yes | Water threshold status |
| `soil_raw` | integer | Yes | Raw HW-080 analog reading |
| `soil_wet` | boolean | Yes | Soil wet/dry threshold status |
| `error` | string | Yes | Arduino serial error |
| `updated_at` | number | Yes | Last Arduino data timestamp |

Camera fields:

| Field | Type | Description |
| --- | --- | --- |
| `connected` | boolean | Whether camera initialized |
| `frame_count` | integer | Number of frames processed |
| `object_detected` | boolean | Reserved visual detection result |
| `object_detection_enabled` | boolean | Whether visual AI is enabled |
| `updated_at` | number/null | Last processed frame timestamp |

At the current project stage, visual object detection is reserved and remains disabled:

```json
{
  "object_detected": false,
  "object_detection_enabled": false
}
```

### `GET /sonar`

Returns only the three sonar readings.

```bash
curl http://192.168.1.193:8000/sonar
```

Success response:

```json
{
  "left_cm": 58.4,
  "center_cm": 74.2,
  "right_cm": 43.9,
  "obstacle_present": false,
  "updated_at": 1781645000.123
}
```

Unavailable readings are returned as `null`:

```json
{
  "left_cm": 64.2,
  "center_cm": null,
  "right_cm": 52.8,
  "obstacle_present": false,
  "updated_at": 1781645000.123
}
```

### `GET /environment`

Returns Arduino, water-sensor, and soil-sensor data.

```bash
curl http://192.168.1.193:8000/environment
```

Success response:

```json
{
  "connected": true,
  "water_raw": 430,
  "water_detected": true,
  "soil_raw": 387,
  "soil_wet": true,
  "error": null,
  "updated_at": 1781645000.123
}
```

Arduino-disconnected response example:

```json
{
  "connected": false,
  "water_raw": null,
  "water_detected": null,
  "soil_raw": null,
  "soil_wet": null,
  "error": "Could not open port /dev/ttyACM0",
  "updated_at": null
}
```

### `POST /mode`

Changes between manual and autopilot modes. The vehicle is stopped before changing mode.

Request:

```json
{
  "mode": "autopilot"
}
```

Valid `mode` values:

```text
manual
autopilot
```

Success response:

```json
{
  "success": true,
  "mode": "autopilot"
}
```

cURL examples:

```bash
curl -X POST http://192.168.1.193:8000/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"manual"}'

curl -X POST http://192.168.1.193:8000/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"autopilot"}'
```

Invalid mode values return `422 Unprocessable Entity`.

If the motor controller is unavailable:

```json
{
  "detail": "Motor controller unavailable"
}
```

### `POST /control`

Sends manual vehicle-control commands. This endpoint only accepts movement commands while the vehicle is in `manual` mode.

Request:

```json
{
  "command": "forward",
  "speed": 0.5
}
```

Fields:

| Field | Type | Required | Valid values |
| --- | --- | ---: | --- |
| `command` | string | Yes | `forward`, `backward`, `left`, `right`, `stop` |
| `speed` | number | No | `0.0` to `1.0`; default `0.5` |

The Raspberry Pi server already handles the vehicle's reversed physical orientation. Client apps should send normal semantic directions.

Success response:

```json
{
  "success": true,
  "command": "forward",
  "speed": 0.5
}
```

Default-speed request:

```json
{
  "command": "forward"
}
```

Stop request:

```json
{
  "command": "stop",
  "speed": 0
}
```

Errors:

| Condition | HTTP status | Response |
| --- | --- | --- |
| Autopilot mode is active | `409 Conflict` | `{"detail":"Manual mode required"}` |
| Emergency stop is active | `409 Conflict` | `{"detail":"Emergency stop active"}` |
| Invalid command | `422 Unprocessable Entity` | FastAPI validation error |
| Speed below `0.0` or above `1.0` | `422 Unprocessable Entity` | FastAPI validation error |
| Motor unavailable | `503 Service Unavailable` | `{"detail":"Motor controller unavailable"}` |

A `stop` command is still accepted while emergency stop is active.

### `POST /emergency-stop`

Immediately stops the vehicle and enables the emergency lock. Works in both manual and autopilot modes.

```bash
curl -X POST http://192.168.1.193:8000/emergency-stop
```

Success response:

```json
{
  "success": true,
  "emergency_stop": true
}
```

After this request, `/status` should show:

```json
{
  "movement": "stopped",
  "emergency_stop": true,
  "reason": "emergency stop"
}
```

### `POST /emergency-clear`

Clears the emergency lock. It does not automatically move the ROV.

```bash
curl -X POST http://192.168.1.193:8000/emergency-clear
```

Success response:

```json
{
  "success": true,
  "emergency_stop": false
}
```

After clearing, the vehicle remains stopped and the next `/status` response should include:

```json
{
  "movement": "stopped",
  "emergency_stop": false,
  "reason": "emergency cleared"
}
```

### `GET /video`

Returns the live Raspberry Pi camera stream.

```text
http://192.168.1.193:8000/video
```

Response type:

```text
multipart/x-mixed-replace; boundary=frame
```

Each streamed frame is JPEG binary data:

```text
--frame
Content-Type: image/jpeg

<JPEG binary data>
```

Flutter example:

```dart
Mjpeg(
  stream: '$baseUrl/video',
  isLive: true,
)
```

If the camera service is unavailable:

```json
{
  "detail": "Camera unavailable"
}
```

### `GET /`

Returns a basic HTML dashboard containing the live camera stream.

```text
http://192.168.1.193:8000
```

This endpoint is intended for quick browser testing.

### `GET /docs`

Returns the automatically generated FastAPI Swagger UI.

```text
http://192.168.1.193:8000/docs
```

### `GET /openapi.json`

Returns the complete FastAPI OpenAPI schema.

```text
http://192.168.1.193:8000/openapi.json
```

The schema includes the API title and version:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Real-Time Surveillance ROV",
    "version": "1.0.0"
  }
}
```

## Recommended Mobile App Mapping

| Mobile function | Method | Endpoint |
| --- | --- | --- |
| `getHealth()` | `GET` | `/health` |
| `getStatus()` | `GET` | `/status` |
| `getSonar()` | `GET` | `/sonar` |
| `getEnvironment()` | `GET` | `/environment` |
| `videoUrl` | `GET` stream | `/video` |
| `setMode(mode)` | `POST` | `/mode` |
| `sendControl(command, speed)` | `POST` | `/control` |
| `emergencyStop()` | `POST` | `/emergency-stop` |
| `clearEmergency()` | `POST` | `/emergency-clear` |

## Recommended Polling Strategy

The mobile dashboard should primarily poll:

```http
GET /status
```

Recommended interval:

```text
800 milliseconds
```

`/status` already includes `vehicle`, `sonar`, `arduino`, `camera`, and `server_time`, so the app should not continuously poll `/sonar` and `/environment` at the same time unless a separate detail screen needs them.

## Example Control Workflow

1. Check server:

   ```http
   GET /health
   ```

2. Read dashboard data:

   ```http
   GET /status
   ```

3. Move forward:

   ```http
   POST /control
   ```

   ```json
   {
     "command": "forward",
     "speed": 0.5
   }
   ```

4. Release movement button and stop:

   ```http
   POST /control
   ```

   ```json
   {
     "command": "stop",
     "speed": 0
   }
   ```

5. Enable autopilot:

   ```http
   POST /mode
   ```

   ```json
   {
     "mode": "autopilot"
   }
   ```

6. Emergency stop:

   ```http
   POST /emergency-stop
   ```

7. Clear emergency:

   ```http
   POST /emergency-clear
   ```

8. Return to manual mode:

   ```http
   POST /mode
   ```

   ```json
   {
     "mode": "manual"
   }
   ```

## Important Implementation Notes

1. `/video` is not JSON; it is an MJPEG stream.
2. `/` and `/docs` return HTML.
3. `/openapi.json` returns the FastAPI-generated schema.
4. `/status` is the recommended primary data endpoint.
5. Manual movement is rejected while autopilot is active.
6. Movement is rejected while emergency stop is active.
7. The `stop` command is allowed during emergency state.
8. Sensor values may temporarily be `null`.
9. Arduino can be disconnected while the main server remains online.
10. Camera connection status and API-server status are separate.
11. The server starts in manual mode.
12. Changing mode stops the motors first.
13. Clearing emergency does not start movement.
14. Speed values must remain between `0.0` and `1.0`.
15. The mobile app should send `stop` when a movement button is released.
