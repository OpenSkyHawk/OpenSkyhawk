// PanelGroup base Rev 1 bench — I²C check (#209)
//
// 1. Idle check, before either bus starts: each line is read against the MCU's
//    internal pull-down. HIGH means the board's 4.7 k pull-up is present; LOW
//    means it is missing or the line is shorted to GND. Run this with both
//    ports EMPTY — display modules carry their own pull-ups and would mask it.
// 2. Then both buses are scanned continuously, a slice per loop pass, so no
//    sweep ever blocks for long. The status line shows the last full sweep.
//
// PB8/PB9 are never touched: on Rev 1 they are the I2C2 interrupt lines.

#include <Arduino.h>
#include <Wire.h>
#include <STM32Board.h>

// I2C1 = PB6 SCL / PB7 SDA (the core's default Wire pins on this variant).
// I2C2 = PB10 SCL / PB11 SDA — its own instance.
static TwoWire WireB(PB11, PB10);

static constexpr uint8_t ADDR_FIRST   = 0x08;
static constexpr uint8_t ADDR_LAST    = 0x77;
static constexpr uint8_t PROBES_PASS  = 8;     // addresses per loop pass, per bus
static constexpr uint32_t PRINT_MS    = 1000;

static uint8_t  cursor   = ADDR_FIRST;
static uint8_t  foundA[8], foundB[8];          // last complete sweep
static uint8_t  nA = 0, nB = 0;
static uint8_t  liveA[8], liveB[8];            // sweep in progress
static uint8_t  lA = 0, lB = 0;
static char     idleSummary[24] = "idle=?";    // repeated on every status line —
                                               // the PL2303 loses boot output

static bool probe(TwoWire& bus, uint8_t addr) {
    bus.beginTransmission(addr);
    return bus.endTransmission() == 0;
}

static void idleCheck() {
    struct { const char* name; uint8_t pin; } lines[] = {
        {"I2C1 SDA", PB7}, {"I2C1 SCL", PB6},
        {"I2C2 SDA", PB11}, {"I2C2 SCL", PB10},
    };
    auto& d = STM32Board::diagSerial();
    bool pass = true;
    char levels[5] = {0};

    d.print(F("I2C idle "));
    for (uint8_t i = 0; i < 4; i++) {
        pinMode(lines[i].pin, INPUT_PULLDOWN);   // external 4.7 k wins over the ~40 k internal
        delayMicroseconds(200);
        const bool high = digitalRead(lines[i].pin) == HIGH;
        levels[i] = high ? 'H' : 'L';            // captured while the pull-down is still on
        pass &= high;
        d.print(' '); d.print(lines[i].name); d.print('='); d.print(levels[i]);
        pinMode(lines[i].pin, INPUT);
    }
    d.println(pass ? F("  PASS") : F("  FAIL — pull-up missing or line shorted"));

    // Repeated on every status line: the PL2303 routinely loses boot output.
    snprintf(idleSummary, sizeof(idleSummary), "idle=%s %s", levels, pass ? "PASS" : "FAIL");
}

static void printList(const uint8_t* list, uint8_t n) {
    auto& d = STM32Board::diagSerial();
    if (n == 0) { d.print(F("--")); return; }
    for (uint8_t i = 0; i < n; i++) {
        if (i) d.print(' ');
        if (list[i] < 0x10) d.print('0');
        d.print(list[i], HEX);
    }
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();

    auto& d = STM32Board::diagSerial();
    d.println();
    d.println(F("PanelGroupBase bench — base_i2c (#209)"));

    idleCheck();

    Wire.setSDA(PB7);
    Wire.setSCL(PB6);
    Wire.begin();
    WireB.begin();
    d.println(F("scanning I2C1 (PB6/PB7) and I2C2 (PB10/PB11) — 0x08..0x77"));
}

void loop() {
    static uint32_t lastPrint = 0;

    for (uint8_t i = 0; i < PROBES_PASS && cursor <= ADDR_LAST; i++, cursor++) {
        if (probe(Wire, cursor)  && lA < sizeof(liveA)) liveA[lA++] = cursor;
        if (probe(WireB, cursor) && lB < sizeof(liveB)) liveB[lB++] = cursor;
    }

    if (cursor > ADDR_LAST) {            // sweep complete — publish and restart
        memcpy(foundA, liveA, lA); nA = lA;
        memcpy(foundB, liveB, lB); nB = lB;
        lA = lB = 0;
        cursor = ADDR_FIRST;
    }

    const uint32_t now = millis();
    if (now - lastPrint >= PRINT_MS) {
        lastPrint = now;
        auto& d = STM32Board::diagSerial();
        d.print(F("t=")); d.print(now / 1000);
        d.print(' '); d.print(idleSummary);
        d.print(F("  I2C1: ")); printList(foundA, nA);
        d.print(F("   I2C2: ")); printList(foundB, nB);
        d.println();
    }
}
