#include <Arduino.h>
#include <WiFi.h>
#include <WiFiUdp.h>
#include <esp_wifi.h>
#include <ADS1256.h>
#include <SPI.h>
#include <ESP32Servo.h>

// Custom definitions for building debug versions of the firmware
//#define DEBUG_SERIAL_ENABLED
//#define DEBUG_DATA_ENABLED

// Custom definitions for building the firmware in alternative configurations
//#define TEST_SERVO_ENABLED
//#define FAST_SAMPLE_MODE_ENABLED

// Ensure correct board WAVESHARE ESP32-S3
#if defined(ARDUINO_WAVESHARE_ESP32_S3_ZERO)
  // SPI F
  #define PIN_SCK_F   11
  #define PIN_MISO_F  9
  #define PIN_MOSI_F  10
  // SPI H
  #define PIN_SCK_H   5
  #define PIN_MISO_H  3
  #define PIN_MOSI_H  4
  // ADC A
  #define PIN_CS1     7
  #define PIN_DRDY1   8
  #define PIN_PDWN1   12
  // ADC B
  #define PIN_CS2     1
  #define PIN_DRDY2   2
  #define PIN_PDWN2   6
  // LED
  //#define PIN_LED   13
  // Servo
  #define PIN_SERVO   13
  #define SERVO_FREQ  50
  #define SERVO_RES   14

#else
  #error "Unsupported board!"
#endif

// SPI Definition
#define USE_SPI SPI

// ----------- Networking Constants -----------------
const char* SSID     = "***********";	// SSID here
const char* PASSWORD = "***********";	// Wi-Fi password here
const char* DEST_IP  = "192.168.*.*";	// Destination IP here or broadcast
const uint16_t DEST_PORT = 5000;

// -------------- ADC Constants ---------------------
int singleEndedChannels[8] = { SING_0, SING_1, SING_2, SING_3, SING_4, SING_5, SING_6, SING_7 };

// ------------ ADC Configuration -------------------
#define ADS1256_SPI_ALREADY_STARTED   // Let the ADS1256 library know not to init its own SPI
SPIClass mySPI_F(FSPI);
SPIClass mySPI_H(HSPI);
ADS1256 A(PIN_DRDY1, ADS1256::PIN_UNUSED, PIN_PDWN1, PIN_CS1, 2.500, &mySPI_F);
ADS1256 B(PIN_DRDY2, ADS1256::PIN_UNUSED, PIN_PDWN2, PIN_CS2, 2.500, &mySPI_H);

// ----------- Servo Configuration ------------------
#if defined(PIN_SERVO) && defined(TEST_SERVO_ENABLED)
  Servo myServo;
  uint32_t servo_us = 500;
#endif

// ----------- Payload Configuration ----------------
WiFiUDP udp;
uint16_t protocolVersion = 2;         // The current version of the protocol
uint8_t payloadFlags = 0b00000000;    // No flags default
uint8_t payloadSequenceNum = 0;       // Sequence number used to validate order

#if defined(PIN_SERVO) && defined(TEST_SERVO_ENABLED)
  #define PAYLOAD_SIZE 18
#else
  #define PAYLOAD_SIZE 17
#endif

uint32_t payload[PAYLOAD_SIZE];

// --------------- Helper Methods -------------------
void setServoAngle(uint32_t us) {
  uint32_t maxDuty = (1UL << SERVO_RES) - 1;
  uint32_t duty = (us * maxDuty) / 20000;
  ledcWrite(PIN_SERVO, duty);
}

// - ----------------- Setup ------------------------
void setup() {
  // --------------- Serial Setup -------------------
  #ifdef DEBUG_SERIAL_ENABLED
    Serial.begin(115200);
    delay(200);
    while (!Serial) {
      ;  // Wait until the serial becomes available
    }
  #endif

  // ------------ Payload Header Setup --------------
  #if defined(PIN_SERVO) && defined(TEST_SERVO_ENABLED)
    payloadFlags |= 0b00000001;        // Set servo data flag
  #endif

  // Combine protocol version, payload size and flags into one 32bit unsigned int
  payload[0] = ((uint32_t)protocolVersion << 16) |
              ((uint32_t)payloadSequenceNum << 8) |
              (uint32_t)payloadFlags;

  // ---------------- Servo Setup ------------------
  #if defined(PIN_SERVO) && defined(TEST_SERVO_ENABLED)
    ledcAttach(PIN_SERVO, SERVO_FREQ, SERVO_RES);
  #endif

  // ---------------- SPI Setup ---------------------
  mySPI_F.begin(PIN_SCK_F, PIN_MISO_F, PIN_MOSI_F);
  mySPI_H.begin(PIN_SCK_H, PIN_MISO_H, PIN_MOSI_H);

  // --------------- Wifi Setup ---------------------
  WiFi.mode(WIFI_STA);
  WiFi.begin(SSID, PASSWORD);

  while (WiFi.status() != WL_CONNECTED) {
    delay(200);
    #ifdef DEBUG_SERIAL_ENABLED
      Serial.print(".");
    #endif
  }

  #ifdef DEBUG_SERIAL_ENABLED
    Serial.println("Wifi Connection Established");
  #endif

  // No power save
  esp_wifi_set_ps(WIFI_PS_NONE);

  // ----------------- LED Setup --------------------
  #ifdef PIN_LED
    pinMode(PIN_LED, OUTPUT);          
    digitalWrite(PIN_LED, LOW);
  #endif

  // --------------- ADS1256 Setup ------------------
  // Setting default values on CS pins to avoid startup issues over SPI
  pinMode(PIN_CS1, OUTPUT);          
  digitalWrite(PIN_CS1, HIGH);
  pinMode(PIN_CS2, OUTPUT);          
  digitalWrite(PIN_CS2, HIGH);

  // Setting data-ready pins to input and pullup to avoid misreading state 
  pinMode(PIN_DRDY1, INPUT_PULLUP);
  pinMode(PIN_DRDY2, INPUT_PULLUP);

  // Init ADCs
  A.InitializeADC();
  B.InitializeADC();
  delay(100);

  // Set default MUX channel
  A.setMUX(SING_0);
  B.setMUX(SING_0);
  delay(100);

  // Set sample rate
  A.setDRATE(DRATE_30000SPS);
  B.setDRATE(DRATE_30000SPS);
  delay(100);

  // Calibration
  A.sendDirectCommand(SELFCAL);
  B.sendDirectCommand(SELFCAL);
  delay(100);
}

void loop() {
  // Sampling ADC A
  for (int i = 1; i < 9; i++) {
    #ifdef FAST_SAMPLE_MODE_ENABLED
      mySPI_F.beginTransaction(SPISettings(1920000, MSBFIRST, SPI_MODE1));  // Beggining SPI transaction at recommended speed
      digitalWrite(PIN_CS1, LOW);
      mySPI_F.transfer(0x50 | 0x01);                                        // Write to the MUX register (0x50 is the WREG command)
      mySPI_F.transfer(0x00);                                               // Second byte in this command holds no importance
      mySPI_F.transfer(singleEndedChannels[i - 1]);                         // Write the new MUX value, subtracting the offset casued by payload layout
      digitalWrite(PIN_CS1, HIGH);
      mySPI_F.endTransaction();
      payload[i] = A.readSingle();
    #else
      payload[i] = A.cycleSingle();                                         // Cycle handles the MUX as part of the library
    #endif
  }

  // Sampling ADC B
  for (int i = 9; i < 17; i++) {
    #ifdef FAST_SAMPLE_MODE_ENABLED
      mySPI_H.beginTransaction(SPISettings(1920000, MSBFIRST, SPI_MODE1));  // Beggining SPI transaction at recommended speed
      digitalWrite(PIN_CS2, LOW);
      mySPI_H.transfer(0x50 | 0x01);                                        // Write to the MUX register (0x50 is the WREG command)
      mySPI_H.transfer(0x00);                                               // Second byte in this command holds no importance
      mySPI_H.transfer(singleEndedChannels[i - 9]);                         // Write the new MUX value, subtracting the offset casued by payload layout
      digitalWrite(PIN_CS2, HIGH);
      mySPI_H.endTransaction();
      payload[i] = B.readSingle();
    #else
      payload[i] = B.cycleSingle();                                         // Cycle handles the MUX as part of the library
    #endif
  }

  #if defined(PIN_SERVO) && defined(TEST_SERVO_ENABLED)
    payload[17] = servo_us;    // Note the angle the data was sampled at
    servo_us += 50;            // Increment angle
    if(servo_us > 2250) {
      servo_us = 500;
    }
    setServoAngle(servo_us);   // Set the new angle based on us
    delay(1000);               // Wait for servo to move
  #endif

  // Update sequence number
  payload[0] &= 0b11111111111111110000000011111111;
  payload[0] |= ((uint32_t)payloadSequenceNum << 8);
  
  // Send payload over WiFi to host
  udp.beginPacket(DEST_IP, DEST_PORT);
  udp.write((uint8_t*)payload, sizeof(payload));
  udp.endPacket();

  // Increment for next packet
  payloadSequenceNum++;

  #if defined(DEBUG_SERIAL_ENABLED) && defined(DEBUG_DATA_ENABLED)
    // Send a single independent sample over serial
    delay(5);
    payload[1] = A.readSingle();
    Serial.println(payload[1]);
  #endif

}
