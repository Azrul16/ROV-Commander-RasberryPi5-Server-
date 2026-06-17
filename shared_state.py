from __future__ import annotations
import threading,time
state_lock=threading.RLock(); frame_lock=threading.Lock(); stop_event=threading.Event()
vehicle_state={'mode':'manual','movement':'stopped','speed':0.5,'emergency_stop':False,'autopilot_action':'inactive','reason':'manual mode','updated_at':time.time()}
sonar_state={'left_cm':None,'center_cm':None,'right_cm':None,'obstacle_present':False,'updated_at':None}
arduino_state={'connected':False,'water_raw':None,'water_detected':None,'soil_raw':None,'soil_wet':None,'error':None,'updated_at':None}
camera_state={'connected':False,'frame_count':0,'object_detected':False,'object_detection_enabled':False,'updated_at':None}
latest_jpeg: bytes|None=None
