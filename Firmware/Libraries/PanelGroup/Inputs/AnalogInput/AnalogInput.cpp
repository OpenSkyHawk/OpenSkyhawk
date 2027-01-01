/**
 * @file AnalogInput.cpp
 * @copyright GPL-2.0-only — see Firmware/LICENSE
 */

#ifdef ARDUINO_ARCH_STM32

#include "AnalogInput.h"
#include <CANProtocol.h>  // sendBatched, canIdEvt, ControlPacket
#include <STM32Board.h>

namespace OpenSkyhawk {

namespace {

// The route PanelBridge applies: the DCS-BIOS range goes to DCS, everything else to HID.
bool isDcsRoute(uint16_t controlId) {
    return controlId >= CTRL_ID_DCS_MIN && controlId <= CTRL_ID_DCS_MAX;
}

// *_AUTO → the route's default; an explicit value is used as given.
uint16_t resolveHysteresis(uint16_t controlId, uint16_t hysteresis) {
    if (hysteresis != AnalogConfig::HYSTERESIS_AUTO) return hysteresis;
    return isDcsRoute(controlId) ? AnalogConfig::DCS_HYSTERESIS : AnalogConfig::HID_HYSTERESIS;
}

uint16_t resolveReportMs(uint16_t controlId, uint16_t reportMs) {
    if (reportMs != AnalogConfig::REPORT_AUTO) return reportMs;
    return isDcsRoute(controlId) ? AnalogConfig::DCS_REPORT_MS : 0;
}

}  // namespace

AnalogInput::AnalogInput(uint16_t controlId, PinRef pin, const AnalogConfig& cfg)
    : _controlId(controlId),
      _pin(pin),
      _reverse(cfg.reverse),
      _minRaw(cfg.minRaw),
      _maxRaw(cfg.maxRaw),
      _hysteresis(resolveHysteresis(controlId, cfg.hysteresis)),
      _ewmaShift(cfg.ewmaShift > AnalogConfig::MAX_EWMA_SHIFT ? AnalogConfig::MAX_EWMA_SHIFT
                                                             : cfg.ewmaShift),
      _pollMs(cfg.pollMs),      // not clamped: 0 = read every loop iteration (see AnalogConfig)
      _acc(0),
      _smoothed(0),
      _lastSent(0),
      _lastReadMs(0),
      _lastEmitMs(0),
      _reportMs(resolveReportMs(controlId, cfg.reportMs)),
      _initialized(false) {}

void AnalogInput::configure() {
    _pin.configureAsInput();
}

uint16_t AnalogInput::readRaw() {
#ifdef ANALOGINPUT_TEST
    _readCount++;   // one ADC read, on every path: poll(), forceReport(), debugStep()
    if (_testRawSet) return _testRaw;
#endif
    return _pin.readAnalog();
}

uint16_t AnalogInput::readScaled() {
    uint16_t raw = readRaw();   // virtual: AngleSensorInput re-centres before the clamp below

    if (raw < _minRaw) raw = _minRaw;
    else if (raw > _maxRaw) raw = _maxRaw;

    // (raw - minRaw) ≤ 65535, × 65535 ≤ 4.29e9 → fits uint32; no Arduino map() overflow.
    uint32_t span   = (uint32_t)_maxRaw - _minRaw;
    uint16_t scaled = span ? (uint16_t)((uint32_t)(raw - _minRaw) * 65535u / span) : 0;
    return _reverse ? (uint16_t)(65535u - scaled) : scaled;
}

bool AnalogInput::shouldEmit(uint16_t v) const {
    // Ports DcsBios PotentiometerEWMA: emit on > hysteresis movement, or at a rail moving into it.
    return (_lastSent > v && (uint16_t)(_lastSent - v) > _hysteresis)
        || (v > _lastSent && (uint16_t)(v - _lastSent) > _hysteresis)
        || (v > (uint16_t)(65535u - _hysteresis) && v > _lastSent)
        || (v < _hysteresis && v < _lastSent);
}

void AnalogInput::emit(uint16_t v, bool init) {
    _lastSent   = v;
    _lastEmitMs = millis();
    CANProtocol::sendBatched(canIdEvt(NODE_ID), ControlPacket{_controlId, v});
#ifdef ANALOGINPUT_TEST
    _emitCount++;
#endif
    if (STM32Board::isDebug()) {
        auto& d = STM32Board::diagSerial();
        d.print(F("[ANA] 0x")); d.print(_controlId, HEX);
        d.print(F(": "));       d.print(v);
        if (init) d.print(F(" (init)"));
        d.println();
    }
}

void AnalogInput::sample(bool mayEmit) {
    uint16_t scaled = readScaled();
    _acc     += (int32_t)scaled - (_acc >> _ewmaShift);   // integer EWMA: α = 1/2^ewmaShift
    _smoothed = (uint16_t)(_acc >> _ewmaShift);
    if (mayEmit && shouldEmit(_smoothed)) emit(_smoothed);
}

void AnalogInput::forceReport() {
    uint16_t scaled = readScaled();
    _acc         = (int32_t)scaled << _ewmaShift;   // seed EWMA so smoothed == the current reading
    _smoothed    = scaled;
    _lastReadMs  = millis();
    _initialized = true;
    emit(scaled, true);                             // baseline, unconditional
}

void AnalogInput::poll() {
    if (!_initialized) return;

    uint32_t now = millis();
    if (now - _lastReadMs < _pollMs) return;        // throttle ADC reads (0 = every iteration)
    _lastReadMs = now;
    // Too soon to report: keep smoothing. shouldEmit() compares with the last SENT value, so a change
    // held back here is still pending at the next read and goes out with the value it has by then.
    sample(now - _lastEmitMs >= _reportMs);
}

}  // namespace OpenSkyhawk

#endif  // ARDUINO_ARCH_STM32
