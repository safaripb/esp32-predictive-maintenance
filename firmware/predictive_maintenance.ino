#include <Wire.h>
#include <MPU9250_asukiaaa.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <ESP32Servo.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define OLED_ADDR 0x3C

#define SERVO_PIN 13

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);
MPU9250_asukiaaa imu;
Servo myServo;

const int WINDOW_SIZE = 50;
float vibBuffer[WINDOW_SIZE];
int bufferIndex = 0;
bool bufferFilled = false;

float peakVibration = 0;

String modeName = "IDLE"; 

void setup() {
  Serial.begin(115200);
  delay(1000);

  Wire.begin(21, 22);

  imu.setWire(&Wire);
  imu.beginAccel();
  imu.beginGyro();

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println("OLED not found.");
    while (true);
  }

  myServo.setPeriodHertz(50);
  myServo.attach(SERVO_PIN, 500, 2400);

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("Servo DAQ Ready");
  display.display();

  delay(1500);

  Serial.println("time_ms,mode,angle,vib_mag,rms_vibration,peak_vibration,state");
}

float readVibrationRMS(float &vibMag) {
  imu.accelUpdate();

  float ax = imu.accelX();
  float ay = imu.accelY();
  float az = imu.accelZ();

  float totalAccel = sqrt(ax * ax + ay * ay + az * az);
  vibMag = abs(totalAccel - 1.0);

  if (vibMag > peakVibration) {
    peakVibration = vibMag;
  }

  vibBuffer[bufferIndex] = vibMag;
  bufferIndex++;

  if (bufferIndex >= WINDOW_SIZE) {
    bufferIndex = 0;
    bufferFilled = true;
  }

  int count = bufferFilled ? WINDOW_SIZE : bufferIndex;

  float sumSquares = 0;
  for (int i = 0; i < count; i++) {
    sumSquares += vibBuffer[i] * vibBuffer[i];
  }

  return sqrt(sumSquares / count);
}

void updateOLED(float vibMag, float rmsVibration, int angle, String state) {
  display.clearDisplay();

  display.setCursor(0, 0);
  display.println("Servo Vibration DAQ");

  display.setCursor(0, 12);
  display.print("Mode: ");
  display.println(modeName);

  display.setCursor(0, 24);
  display.print("Angle: ");
  display.println(angle);

  display.setCursor(0, 36);
  display.print("RMS: ");
  display.println(rmsVibration, 4);

  display.setCursor(0, 48);
  display.print("State: ");
  display.println(state);

  display.display();
}

void logData(float vibMag, float rmsVibration, int angle, String state) {
  Serial.print(millis());
  Serial.print(",");
  Serial.print(modeName);
  Serial.print(",");
  Serial.print(angle);
  Serial.print(",");
  Serial.print(vibMag, 4);
  Serial.print(",");
  Serial.print(rmsVibration, 4);
  Serial.print(",");
  Serial.print(peakVibration, 4);
  Serial.print(",");
  Serial.println(state);
}

String classifyState(float rmsVibration) {
  if (rmsVibration < 0.01) {
    return "NORMAL";
  } else if (rmsVibration < 0.05) {
    return "MILD_VIB";
  } else {
    return "FAULT";
  }
}

void sampleAndDisplay(int angle, int durationMs) {
  unsigned long startTime = millis();

  while (millis() - startTime < durationMs) {
    float vibMag;
    float rmsVibration = readVibrationRMS(vibMag);
    String state = classifyState(rmsVibration);

    updateOLED(vibMag, rmsVibration, angle, state);
    logData(vibMag, rmsVibration, angle, state);

    delay(50);
  }
}

void loop() {
  // Mode 1: idle baseline
  modeName = "IDLE";
  myServo.write(90);
  sampleAndDisplay(90, 3000);

  // Mode 2: slow sweep = normal controlled motion
  modeName = "SLOW_SWEEP";
  for (int angle = 60; angle <= 120; angle += 5) {
    myServo.write(angle);
    sampleAndDisplay(angle, 250);
  }
  for (int angle = 120; angle >= 60; angle -= 5) {
    myServo.write(angle);
    sampleAndDisplay(angle, 250);
  }

  // Mode 3: fast sweep = stronger vibration
  modeName = "FAST_SWEEP";
  for (int angle = 40; angle <= 140; angle += 20) {
    myServo.write(angle);
    sampleAndDisplay(angle, 150);
  }
  for (int angle = 140; angle >= 40; angle -= 20) {
    myServo.write(angle);
    sampleAndDisplay(angle, 150);
  }

  // Mode 4: sudden jumps = simulated fault/shock
  modeName = "JUMP_TEST";
  myServo.write(30);
  sampleAndDisplay(30, 400);

  myServo.write(150);
  sampleAndDisplay(150, 400);

  myServo.write(60);
  sampleAndDisplay(60, 400);

  myServo.write(120);
  sampleAndDisplay(120, 400);
}