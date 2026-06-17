from __future__ import annotations
import threading,time,config
from controllers.motor_controller import MotorController
from shared_state import sonar_state,state_lock,stop_event,vehicle_state
class AutopilotController:
    def __init__(self,motors): self.motors=motors; self.thread=None
    def action(self,a,r):
        with state_lock: vehicle_state.update(autopilot_action=a,reason=r,updated_at=time.time())
    def avoid(self,l,c,r):
        self.motors.stop(); self.action('stopped','obstacle detected'); time.sleep(.2)
        if c<=config.EMERGENCY_DISTANCE_CM or (l<=config.SIDE_BLOCK_DISTANCE_CM and r<=config.SIDE_BLOCK_DISTANCE_CM):
            self.action('reversing','all paths blocked'); self.motors.backward(config.AUTOPILOT_REVERSE_SPEED); time.sleep(config.REVERSE_TIME_SECONDS); self.motors.stop(); time.sleep(.15)
        if l>r:self.action('turning_left','left path is clearer'); self.motors.left(config.AUTOPILOT_TURN_SPEED)
        else:self.action('turning_right','right path is clearer'); self.motors.right(config.AUTOPILOT_TURN_SPEED)
        time.sleep(config.TURN_TIME_SECONDS); self.motors.stop(); time.sleep(.25)
    def _loop(self):
        while not stop_event.is_set():
            with state_lock:
                mode=vehicle_state['mode']; emergency=vehicle_state['emergency_stop']; l=sonar_state['left_cm'] or 0; c=sonar_state['center_cm'] or 0; r=sonar_state['right_cm'] or 0
            if mode!='autopilot':time.sleep(.1);continue
            if emergency:self.motors.stop();time.sleep(.1);continue
            if 0 in (l,c,r):self.motors.stop();self.action('waiting','waiting for sonar readings');time.sleep(.1);continue
            if c<=config.CENTER_BLOCK_DISTANCE_CM:self.avoid(l,c,r)
            elif l<=config.SIDE_BLOCK_DISTANCE_CM:self.action('correcting_right','left obstacle detected');self.motors.right(config.AUTOPILOT_TURN_SPEED);time.sleep(.2);self.motors.forward(config.AUTOPILOT_FORWARD_SPEED)
            elif r<=config.SIDE_BLOCK_DISTANCE_CM:self.action('correcting_left','right obstacle detected');self.motors.left(config.AUTOPILOT_TURN_SPEED);time.sleep(.2);self.motors.forward(config.AUTOPILOT_FORWARD_SPEED)
            else:self.action('moving_forward','path clear');self.motors.forward(config.AUTOPILOT_FORWARD_SPEED)
            time.sleep(.08)
    def start(self): self.thread=threading.Thread(target=self._loop,daemon=True); self.thread.start()
