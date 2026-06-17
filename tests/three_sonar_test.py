from services.sonar_service import SonarService
from time import sleep
s=SonarService()
try:
    while True:print(s.scan_once());sleep(.2)
except KeyboardInterrupt:pass
finally:s.close()
