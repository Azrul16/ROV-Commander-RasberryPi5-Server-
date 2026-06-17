from __future__ import annotations
import threading,time,cv2
from picamera2 import Picamera2
import config,shared_state
from shared_state import camera_state,frame_lock,state_lock,stop_event
class CameraService:
    def __init__(self): self.camera=None; self.thread=None
    def start_camera(self):
        self.camera=Picamera2(); cfg=self.camera.create_video_configuration(main={'size':(config.CAMERA_WIDTH,config.CAMERA_HEIGHT),'format':'RGB888'},controls={'FrameRate':config.CAMERA_FPS},buffer_count=4)
        self.camera.configure(cfg); self.camera.start(); time.sleep(2)
        with state_lock: camera_state['connected']=True
    def _loop(self):
        while not stop_event.is_set():
            try:
                frame=cv2.cvtColor(self.camera.capture_array(),cv2.COLOR_RGB2BGR)
                with state_lock: mode=shared_state.vehicle_state['mode']; move=shared_state.vehicle_state['movement']
                cv2.putText(frame,f'MODE: {mode.upper()}',(15,30),cv2.FONT_HERSHEY_SIMPLEX,.7,(255,255,255),2)
                cv2.putText(frame,f'MOVEMENT: {move.upper()}',(15,60),cv2.FONT_HERSHEY_SIMPLEX,.7,(255,255,255),2)
                ok,enc=cv2.imencode('.jpg',frame,[int(cv2.IMWRITE_JPEG_QUALITY),config.JPEG_QUALITY])
                if ok:
                    with frame_lock: shared_state.latest_jpeg=enc.tobytes()
                    with state_lock: camera_state.update(frame_count=camera_state['frame_count']+1,updated_at=time.time())
            except Exception as e: print('Camera error:',e); time.sleep(.2)
    def start(self): self.start_camera(); self.thread=threading.Thread(target=self._loop,daemon=True); self.thread.start()
    @staticmethod
    def stream_generator():
        while not stop_event.is_set():
            with frame_lock: frame=shared_state.latest_jpeg
            if frame is None: time.sleep(.05); continue
            yield b'--frame\r\nContent-Type: image/jpeg\r\n\r\n'+frame+b'\r\n'; time.sleep(.01)
    def close(self):
        with state_lock: camera_state['connected']=False
        if self.camera is not None:self.camera.stop(); self.camera.close()
