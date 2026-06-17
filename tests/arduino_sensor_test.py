import time,serial,config
from services.arduino_service import ArduinoService
with serial.Serial(config.ARDUINO_PORT,config.ARDUINO_BAUD_RATE,timeout=2) as ser:
    time.sleep(2)
    while True:
        line=ser.readline().decode('utf-8',errors='ignore').strip()
        if line:print(ArduinoService.parse_line(line))
