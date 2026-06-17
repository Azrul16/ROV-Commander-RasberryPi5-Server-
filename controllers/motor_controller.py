from __future__ import annotations
import threading,time
from gpiozero import Motor,PWMOutputDevice
import config
from shared_state import state_lock,vehicle_state

class MotorController:
    '''Logical directions match the reversed physical front of the cart.'''
    def __init__(self):
        self._lock=threading.RLock()
        self.left_motor=Motor(forward=config.LEFT_IN1,backward=config.LEFT_IN2,pwm=False)
        self.right_motor=Motor(forward=config.RIGHT_IN1,backward=config.RIGHT_IN2,pwm=False)
        self.left_enable=PWMOutputDevice(config.LEFT_ENABLE,frequency=1000,initial_value=0)
        self.right_enable=PWMOutputDevice(config.RIGHT_ENABLE,frequency=1000,initial_value=0)
        self.stop()
    def set_speed(self,speed):
        speed=max(0.0,min(1.0,float(speed)))
        self.left_enable.value=speed; self.right_enable.value=speed
        with state_lock: vehicle_state.update(speed=speed,updated_at=time.time())
    def allowed(self):
        with state_lock: return not vehicle_state['emergency_stop']
    def _update(self,m):
        with state_lock: vehicle_state.update(movement=m,updated_at=time.time())
    def forward(self,speed):
        with self._lock:
            if not self.allowed(): self.stop(); return
            self.set_speed(speed); self.left_motor.forward(); self.right_motor.backward(); self._update('forward')
    def backward(self,speed):
        with self._lock:
            if not self.allowed(): self.stop(); return
            self.set_speed(speed); self.left_motor.backward(); self.right_motor.forward(); self._update('backward')
    def left(self,speed):
        with self._lock:
            if not self.allowed(): self.stop(); return
            self.set_speed(speed); self.left_motor.backward(); self.right_motor.backward(); self._update('left')
    def right(self,speed):
        with self._lock:
            if not self.allowed(): self.stop(); return
            self.set_speed(speed); self.left_motor.forward(); self.right_motor.forward(); self._update('right')
    def stop(self):
        with self._lock:
            self.left_motor.stop(); self.right_motor.stop(); self.left_enable.value=0; self.right_enable.value=0; self._update('stopped')
    def execute(self,command,speed):
        {'forward':self.forward,'backward':self.backward,'left':self.left,'right':self.right,'stop':lambda _:self.stop()}[command](speed)
    def emergency_stop(self):
        with state_lock: vehicle_state.update(emergency_stop=True,reason='emergency stop',updated_at=time.time())
        self.stop()
    def clear_emergency(self):
        self.stop()
        with state_lock: vehicle_state.update(emergency_stop=False,reason='emergency cleared',updated_at=time.time())
    def close(self):
        self.stop(); self.left_motor.close(); self.right_motor.close(); self.left_enable.close(); self.right_enable.close()
