const int WATER_SENSOR_PIN=A0;
const int SOIL_SENSOR_PIN=A1;
int waterThreshold=250;
int soilWetThreshold=500;
void setup(){Serial.begin(9600);pinMode(WATER_SENSOR_PIN,INPUT);pinMode(SOIL_SENSOR_PIN,INPUT);delay(1000);}
void loop(){
 int waterRaw=analogRead(WATER_SENSOR_PIN); int soilRaw=analogRead(SOIL_SENSOR_PIN);
 bool waterDetected=waterRaw>=waterThreshold; bool soilWet=soilRaw<=soilWetThreshold;
 Serial.print("WATER_RAW:");Serial.print(waterRaw);Serial.print(",WATER:");Serial.print(waterDetected?1:0);
 Serial.print(",SOIL_RAW:");Serial.print(soilRaw);Serial.print(",SOIL_WET:");Serial.println(soilWet?1:0);delay(500);
}
