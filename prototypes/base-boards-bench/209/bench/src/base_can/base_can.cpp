// PanelGroup base Rev 1 bench — CAN check (#209)
//
// Normal STM32Board + CANProtocol startup at 500 kbps (the timing path every
// node uses), then one frame every 10 ms: ID 0x555, 8 data bytes of 0x55.
// Alternating bits give clean single-bit pulses to measure on the scope.
//
// With the CANable on the bus the frames are ACKed: TEC 0, LEC NONE, ACTIVE.
// Alone, auto-retransmission is off, so each frame goes out once, nothing ACKs
// it, and the node settles error-passive at TEC 128 — never bus-off.

#include <Arduino.h>
#include <string.h>
#include <STM32Board.h>
#include <CANProtocol.h>

static constexpr uint32_t TEST_CAN_ID = 0x555;
static constexpr uint8_t  TEST_BYTE   = 0x55;
static constexpr uint32_t SEND_MS     = 10;
static constexpr uint32_t PRINT_MS    = 1000;

static uint32_t sentCount = 0;

// bxCAN ESR: bit1 EPVF (error passive), bit2 BOFF, bits 4-6 LEC
static const char* lecName(uint8_t lec) {
    switch (lec) {
        case 0: return "NONE";
        case 1: return "STUFF";
        case 2: return "FORM";
        case 3: return "ACK";
        case 4: return "BIT1";
        case 5: return "BIT0";
        case 6: return "CRC";
        default: return "SW";
    }
}

void setup() {
    STM32Board::setDebug(true);
    STM32Board::begin();

    auto& d = STM32Board::diagSerial();
    d.println();
    d.println(F("PanelGroupBase bench — base_can (#209)"));

    if (STM32Board::clockFault()) {
        d.println(F("!! CLOCK FAULT — HSE did not lock. CAN comes up listen-only and"));
        d.println(F("!! sends nothing; the bit-time and signal-quality checks cannot run."));
    }

    CANProtocol::start();
    d.println(F("CAN started — 0x555 / 8x 0x55 every 10 ms"));
}

void loop() {
    static uint32_t lastSend  = 0;
    static uint32_t lastPrint = 0;
    const uint32_t now = millis();

    if (now - lastSend >= SEND_MS) {
        lastSend = now;
        uint8_t data[8];
        memset(data, TEST_BYTE, sizeof(data));
        CANProtocol::send(TEST_CAN_ID, data, sizeof(data));
        sentCount++;
    }

    CANProtocol::drain();

    if (now - lastPrint >= PRINT_MS) {
        lastPrint = now;

        const uint32_t esr  = STM32Board::canHandle()->Instance->ESR;
        const uint8_t  lec  = (esr >> 4) & 0x07;
        const bool     epvf = (esr >> 1) & 0x01;
        const bool     boff = CANProtocol::busOff();

        auto& d = STM32Board::diagSerial();
        d.print(F("t="));      d.print(now / 1000);
        d.print(F(" sent="));  d.print(sentCount);
        d.print(F(" drop="));  d.print(CANProtocol::txDropCount());
        d.print(F(" TEC="));   d.print(CANProtocol::tec());
        d.print(F(" REC="));   d.print(CANProtocol::rec());
        d.print(F(" LEC="));   d.print(lecName(lec));
        d.print(' ');
        d.println(boff ? F("BUSOFF") : (epvf ? F("EPASS") : F("ACTIVE")));
    }
}
