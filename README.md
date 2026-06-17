# Raspberry Pi 5 ROV Server

Complete Raspberry Pi-side source for the ROV project:

- L298N two-wheel motor control
- Manual and sonar autopilot modes
- Three HC-SR04 sensors
- OV5647 MJPEG camera stream
- Arduino USB serial integration
- HW-038 water sensor and HW-080 soil sensor
- FastAPI endpoints and systemd autostart

## Install

```bash
sudo apt update
sudo apt install -y python3-venv python3-picamera2 python3-opencv python3-numpy python3-gpiozero python3-lgpio
cd ~/MOV
python3 -m venv --system-site-packages venv
source venv/bin/activate
python -m pip install -r requirements.txt
sudo usermod -aG dialout pie
```

## Run

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open `/docs`, `/video`, `/status`, `/health` on port 8000.

## systemd

```bash
sudo cp systemd/rov-server.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now rov-server.service
```

## Important wiring

Motor GPIO: 17, 27, 22, 23, 18, 13.
Sonars: left 5/6, center 24/25, right 16/20.
Each sonar ECHO requires its own 1kΩ + 2kΩ divider.
