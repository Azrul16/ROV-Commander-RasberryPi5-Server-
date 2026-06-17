from __future__ import annotations
import threading,time,serial
import config
from shared_state import arduino_state,state_lock,stop_event
class ArduinoService:
    def __init__(self): self.thread=None; self.connection=None
    @staticmethod
    def parse_line(line):
        data={}
        for item in line.strip().split(','):
            if ':' in item:
                k,v=item.split(':',1)
                try:data[k.strip()]=int(v.strip())
                except ValueError:pass
        return data
    def _connect(self):
        try:
            self.connection=serial.Serial(config.ARDUINO_PORT,config.ARDUINO_BAUD_RATE,timeout=config.ARDUINO_TIMEOUT_SECONDS); time.sleep(2)
            with state_lock: arduino_state.update(connected=True,error=None)
            return True
        except serial.SerialException as e:
            with state_lock: arduino_state.update(connected=False,error=str(e))
            return False
    def _loop(self):
        while not stop_event.is_set():
            if self.connection is None or not self.connection.is_open:
                if not self._connect(): time.sleep(config.ARDUINO_RECONNECT_SECONDS); continue
            try:
                raw=self.connection.readline()
                if not raw:continue
                data=self.parse_line(raw.decode('utf-8',errors='ignore').strip())
                if not data:continue
                with state_lock: arduino_state.update(connected=True,water_raw=data.get('WATER_RAW'),water_detected=data.get('WATER')==1,soil_raw=data.get('SOIL_RAW'),soil_wet=data.get('SOIL_WET')==1,error=None,updated_at=time.time())
            except serial.SerialException as e:
                with state_lock: arduino_state.update(connected=False,error=str(e))
                if self.connection:self.connection.close()
                self.connection=None; time.sleep(config.ARDUINO_RECONNECT_SECONDS)
    def start(self): self.thread=threading.Thread(target=self._loop,daemon=True); self.thread.start()
    def close(self):
        if self.connection:self.connection.close()
