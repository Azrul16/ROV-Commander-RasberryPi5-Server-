from __future__ import annotations
import copy,time
from contextlib import asynccontextmanager
from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse,StreamingResponse
from controllers.autopilot_controller import AutopilotController
from controllers.motor_controller import MotorController
from schemas import ModeRequest,MovementRequest
from services.arduino_service import ArduinoService
from services.camera_service import CameraService
from services.sonar_service import SonarService
from shared_state import arduino_state,camera_state,sonar_state,state_lock,stop_event,vehicle_state
motors=sonars=camera_service=arduino=autopilot=None
@asynccontextmanager
async def lifespan(app):
    global motors,sonars,camera_service,arduino,autopilot
    stop_event.clear(); motors=MotorController(); sonars=SonarService(); sonars.start(); camera_service=CameraService(); camera_service.start(); arduino=ArduinoService(); arduino.start(); autopilot=AutopilotController(motors); autopilot.start(); print('ROV server started in MANUAL mode.')
    try: yield
    finally:
        stop_event.set()
        if motors:motors.stop()
        if camera_service:camera_service.close()
        if sonars:sonars.close()
        if arduino:arduino.close()
        if motors:motors.close()
app=FastAPI(title='Real-Time Surveillance ROV',version='1.0.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_credentials=False,allow_methods=['*'],allow_headers=['*'])
@app.get('/',response_class=HTMLResponse)
def home():return '<html><body style="background:#0f172a;color:white;text-align:center;font-family:Arial"><h1>Real-Time Surveillance ROV</h1><p>Manual mode is enabled by default.</p><img style="width:95%;max-width:900px" src="/video"></body></html>'
@app.get('/video')
def video():
    if camera_service is None:raise HTTPException(503,'Camera unavailable')
    return StreamingResponse(camera_service.stream_generator(),media_type='multipart/x-mixed-replace; boundary=frame')
@app.get('/status')
def status():
    with state_lock:return {'vehicle':copy.deepcopy(vehicle_state),'sonar':copy.deepcopy(sonar_state),'arduino':copy.deepcopy(arduino_state),'camera':copy.deepcopy(camera_state),'server_time':time.time()}
@app.get('/sonar')
def sonar():
    with state_lock:return copy.deepcopy(sonar_state)
@app.get('/environment')
def environment():
    with state_lock:return copy.deepcopy(arduino_state)
@app.post('/mode')
def set_mode(req:ModeRequest):
    if motors is None:raise HTTPException(503,'Motor controller unavailable')
    motors.stop()
    with state_lock:vehicle_state.update(mode=req.mode,autopilot_action='waiting' if req.mode=='autopilot' else 'inactive',reason='autopilot selected' if req.mode=='autopilot' else 'manual mode selected',updated_at=time.time())
    return {'success':True,'mode':req.mode}
@app.post('/control')
def control(req:MovementRequest):
    if motors is None:raise HTTPException(503,'Motor controller unavailable')
    with state_lock:mode=vehicle_state['mode']; emergency=vehicle_state['emergency_stop']
    if mode!='manual':raise HTTPException(409,'Manual mode required')
    if emergency and req.command!='stop':raise HTTPException(409,'Emergency stop active')
    motors.execute(req.command,req.speed);return {'success':True,'command':req.command,'speed':req.speed}
@app.post('/emergency-stop')
def estop():
    if motors is None:raise HTTPException(503,'Motor controller unavailable')
    motors.emergency_stop();return {'success':True,'emergency_stop':True}
@app.post('/emergency-clear')
def eclear():
    if motors is None:raise HTTPException(503,'Motor controller unavailable')
    motors.clear_emergency();return {'success':True,'emergency_stop':False}
@app.get('/health')
def health():return {'status':'online','default_mode':'manual','camera_connected':camera_state['connected'],'arduino_connected':arduino_state['connected'],'sonar_updated_at':sonar_state['updated_at']}
