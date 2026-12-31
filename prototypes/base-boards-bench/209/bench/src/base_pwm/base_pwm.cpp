// PanelGroup base Rev 1 bench — backlight PWM check (#209)
//
// Ramps both backlight zones together: 0 → 100 % over 5 s, 100 → 0 % over 5 s,
// repeat. 1 kHz, 8-bit (core defaults). PA6 → Q2 → J_BL1, PA7 → Q3 → J_BL2.
//
// The gates must sit at 0 V whenever this sketch is not driving them — at
// power-up, while RESET is held, and during flashing — which is what the
// 100 k gate pull-downs (R24 / R26) are there for. CAN is not started, so the
// status LED stays on its slow red boot blink.

#include <Arduino.h>
#include <STM32Board.h>

static constexpr uint8_t  PIN_BL1  = PA6;
static constexpr uint8_t  PIN_BL2  = PA7;
static constexpr uint32_t RAMP_MS  = 5000;   // per direction
static constexpr uint32_t STEP_MS  = 20;
static constexpr uint32_t PRINT_MS = 1000;

static int16_t duty = 0;                     // 0..255
static int8_t  dir  = +1;

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();

    pinMode(PIN_BL1, OUTPUT);
    pinMode(PIN_BL2, OUTPUT);
    analogWrite(PIN_BL1, 0);
    analogWrite(PIN_BL2, 0);

    auto& d = STM32Board::diagSerial();
    d.println();
    d.println(F("PanelGroupBase bench — base_pwm (#209)"));
    d.println(F("PA6 (J_BL1) + PA7 (J_BL2), 1 kHz, 0->100->0 % every 10 s"));
}

void loop() {
    static uint32_t lastStep  = 0;
    static uint32_t lastPrint = 0;
    const uint32_t now = millis();

    // 255 counts per direction spread over RAMP_MS, stepped every STEP_MS
    const int16_t stepSize = (int16_t)((255L * STEP_MS) / RAMP_MS);

    if (now - lastStep >= STEP_MS) {
        lastStep = now;
        duty += dir * (stepSize > 0 ? stepSize : 1);
        if (duty >= 255) { duty = 255; dir = -1; }
        else if (duty <= 0) { duty = 0; dir = +1; }
        analogWrite(PIN_BL1, (uint8_t)duty);
        analogWrite(PIN_BL2, (uint8_t)duty);
    }

    if (now - lastPrint >= PRINT_MS) {
        lastPrint = now;
        auto& d = STM32Board::diagSerial();
        d.print(F("t="));   d.print(now / 1000);
        d.print(F(" BL=")); d.print((duty * 100) / 255);
        d.print('%');
        d.println(dir > 0 ? F(" up") : F(" down"));
    }
}
