/*
 * gear_encoder.ino
 * ----------------
 * Akuisisi Dual Rotary Encoder Optik 600 PPR (Mode Kuadratur) untuk
 * Transmisi Roda Gigi Rasio 2:1 (Arduino Uno / Wokwi).
 *
 * Pengkabelan Hardware:
 *   - Encoder 1 (Gear 1, R1 = 60 mm): Kanal A1 -> D2 (INT0), Kanal B1 -> D4
 *   - Encoder 2 (Gear 2, R2 = 30 mm): Kanal A2 -> D3 (INT1), Kanal B2 -> D5
 *   - Catu daya bersama: 5V dan GND
 *
 * Mode Operasi:
 *   - MODE_SIMULASI 1 : Simulasi virtual (Wokwi) pada tau_in = 0.050 N m, 50 Hz
 *   - MODE_SIMULASI 0 : Pembacaan perangkat keras fisik via interupsi eksternal
 */

#define MODE_SIMULASI 1

const float PPR     = 600.0f;   // 2400 cacah/put (kuadratur 4x)
const float N_RATIO = 2.0f;     // rasio gear 2:1
const float TAU_IN  = 0.050f;   // torsi masukan (N m)
const float I_EQ    = 9.60e-4f; // I1 + 4*I2 (kg m^2)
const float TAU_FEQ = 8.0e-3f;  // torsi gesek ekuivalen (N m)
const float B_VISK  = 1.5e-5f;  // redaman kental (N m s/rad)
const float DT      = 0.001f;   // langkah integrasi 1 ms

// Pin Hardware: D2/D4 (Enc1), D3/D5 (Enc2)
const int PIN_A1 = 2, PIN_B1 = 4;
const int PIN_A2 = 3, PIN_B2 = 5;

volatile long count1 = 0;
volatile long count2 = 0;

void isrEnc1() {
  if (digitalRead(PIN_B1) == HIGH) count1++; else count1--;
}

void isrEnc2() {
  if (digitalRead(PIN_B2) == HIGH) count2++; else count2--;
}

void setup() {
  Serial.begin(115200);
  Serial.println(F("t_s,theta1_rad,theta2_rad"));

#if MODE_SIMULASI == 1
  float t = 0.0f, th1 = 0.0f, om1 = 0.0f;
  for (int k = 0; k <= 1000; k++) {
    if (k % 20 == 0) { // cuplik 50 Hz (20 ms)
      float th2 = N_RATIO * th1;
      Serial.print(t, 3);    Serial.print(',');
      Serial.print(th1, 5);  Serial.print(',');
      Serial.println(th2, 5);
    }
    float a1 = (TAU_IN - TAU_FEQ - B_VISK * om1) / I_EQ;
    om1 += a1 * DT;
    th1 += om1 * DT;
    t   += DT;
  }
  Serial.println(F("# selesai"));
#else
  pinMode(PIN_A1, INPUT_PULLUP); pinMode(PIN_B1, INPUT_PULLUP);
  pinMode(PIN_A2, INPUT_PULLUP); pinMode(PIN_B2, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_A1), isrEnc1, RISING);
  attachInterrupt(digitalPinToInterrupt(PIN_A2), isrEnc2, RISING);
#endif
}

void loop() {
#if MODE_SIMULASI == 0
  static unsigned long lastMs = 0;
  unsigned long now = millis();
  if (now - lastMs >= 20) { // cuplik 50 Hz (20 ms)
    lastMs = now;
    noInterrupts();
    long c1 = count1;
    long c2 = count2;
    interrupts();

    float th1 = (2.0f * PI * c1) / PPR;
    float th2 = (2.0f * PI * c2) / PPR;
    Serial.print(now / 1000.0f, 3); Serial.print(',');
    Serial.print(th1, 5);           Serial.print(',');
    Serial.println(th2, 5);
  }
#endif
}