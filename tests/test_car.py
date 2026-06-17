from controllers.motor_controller import MotorController
from time import sleep
car=MotorController()
try:
    for name,fn,duration in [('forward',car.forward,2),('backward',car.backward,2),('left',car.left,1.5),('right',car.right,1.5)]:
        print(name);fn(0.5);sleep(duration);car.stop();sleep(1)
finally:car.close()
