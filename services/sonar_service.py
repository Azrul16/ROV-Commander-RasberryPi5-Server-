from __future__ import annotations
import statistics,threading,time
from collections import deque
from gpiozero import DigitalInputDevice,DigitalOutputDevice
import config
from shared_state import sonar_state,state_lock,stop_event

class SonarService:
    def __init__(self):
        self.left_trigger=DigitalOutputDevice(config.LEFT_SONAR_TRIGGER,initial_value=False); self.left_echo=DigitalInputDevice(config.LEFT_SONAR_ECHO,pull_up=False)
        self.center_trigger=DigitalOutputDevice(config.CENTER_SONAR_TRIGGER,initial_value=False); self.center_echo=DigitalInputDevice(config.CENTER_SONAR_ECHO,pull_up=False)
        self.right_trigger=DigitalOutputDevice(config.RIGHT_SONAR_TRIGGER,initial_value=False); self.right_echo=DigitalInputDevice(config.RIGHT_SONAR_ECHO,pull_up=False)
        self.filters={k:deque(maxlen=3) for k in ('left','center','right')}; self.thread=None
    @staticmethod
    def measure(trigger,echo):
        trigger.off(); time.sleep(0.000002); trigger.on(); time.sleep(0.00001); trigger.off()
        timeout=time.perf_counter()+config.SONAR_TIMEOUT_SECONDS
        while not echo.value:
            if time.perf_counter()>=timeout:return None
        start=time.perf_counter(); timeout=start+config.SONAR_TIMEOUT_SECONDS
        while echo.value:
            if time.perf_counter()>=timeout:return None
        d=(time.perf_counter()-start)*17150
        return round(d,1) if 2<=d<=400 else None
    def filtered(self,name,trig,echo):
        r=self.measure(trig,echo)
        if r is not None:self.filters[name].append(r)
        return round(statistics.median(self.filters[name]),1) if self.filters[name] else None
    def scan_once(self):
        l=self.filtered('left',self.left_trigger,self.left_echo); time.sleep(config.SONAR_GAP_SECONDS)
        c=self.filtered('center',self.center_trigger,self.center_echo); time.sleep(config.SONAR_GAP_SECONDS)
        r=self.filtered('right',self.right_trigger,self.right_echo)
        obstacle=(c is not None and c<=config.CENTER_BLOCK_DISTANCE_CM) or (l is not None and l<=config.SIDE_BLOCK_DISTANCE_CM) or (r is not None and r<=config.SIDE_BLOCK_DISTANCE_CM)
        with state_lock: sonar_state.update(left_cm=l,center_cm=c,right_cm=r,obstacle_present=obstacle,updated_at=time.time())
        return dict(sonar_state)
    def _loop(self):
        while not stop_event.is_set():
            try:self.scan_once()
            except Exception as e:print('Sonar error:',e)
            time.sleep(config.SONAR_LOOP_DELAY_SECONDS)
    def start(self): self.thread=threading.Thread(target=self._loop,daemon=True); self.thread.start()
    def close(self):
        for d in (self.left_trigger,self.left_echo,self.center_trigger,self.center_echo,self.right_trigger,self.right_echo): d.close()
