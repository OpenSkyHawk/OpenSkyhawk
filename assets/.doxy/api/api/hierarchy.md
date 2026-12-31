
# Class Hierarchy

This inheritance list is sorted roughly, but not completely, alphabetically:


* **class** [**OpenSkyhawk::InputBase**](classOpenSkyhawk_1_1InputBase.md) _Abstract base for all hardware-polled input objects._     
    * **class** [**OpenSkyhawk::ActionButton**](classOpenSkyhawk_1_1ActionButton.md) _Momentary push button driving a control that latches in the sim. Self-registers into_ [_**PanelGroup**_](namespacePanelGroup.md) _'s_[_**InputBase**_](classOpenSkyhawk_1_1InputBase.md) _list._
    * **class** [**OpenSkyhawk::AnalogInput**](classOpenSkyhawk_1_1AnalogInput.md) _Continuous analog input — one analog_ `PinRef` _, normalised to a 16-bit value 0..65535. Emits the smoothed value over CAN (MULTIPOS transport). Self-registers into_[_**PanelGroup**_](namespacePanelGroup.md) _'s_[_**InputBase**_](classOpenSkyhawk_1_1InputBase.md) _list._    
        * **class** [**OpenSkyhawk::AngleSensorInput**](classOpenSkyhawk_1_1AngleSensorInput.md) _Magnetic angle sensor (AS5600 / MT6701) as an absolute knob or axis._ 
    * **class** [**OpenSkyhawk::MultiPosInput**](classOpenSkyhawk_1_1MultiPosInput.md) _Base for the MULTIPOS input family — selectors that emit an absolute position index 0..N-1 over CAN. Self-registers into_ [_**PanelGroup**_](namespacePanelGroup.md) _'s_[_**InputBase**_](classOpenSkyhawk_1_1InputBase.md) _list._    
        * **class** [**OpenSkyhawk::AnalogMultiPos**](classOpenSkyhawk_1_1AnalogMultiPos.md) _Resistor-ladder multi-position selector — one analog_ `PinRef` _, a different voltage per position. Emits the resolved position index 0..N-1 over CAN (MULTIPOS dispatch)._
        * **class** [**OpenSkyhawk::Switch3Pos**](classOpenSkyhawk_1_1Switch3Pos.md) _Three-position switch (ON-OFF-ON / spring-centred) on two pins. Emits 0 / 1 / 2 over CAN (MULTIPOS dispatch)._ 
        * **class** [**OpenSkyhawk::SwitchMultiPos**](classOpenSkyhawk_1_1SwitchMultiPos.md) _Multi-position rotary selector — N discrete pins, exactly one active at a time. Emits the active position index 0..N-1 over CAN (MULTIPOS dispatch)._ 
    * **class** [**OpenSkyhawk::RotaryEncoder**](classOpenSkyhawk_1_1RotaryEncoder.md) _Incremental quadrature encoder on two pins (A/B). Emits a signed_ **relative** _value per detent over CAN — direction in the sign, magnitude set by the mode. Self-registers into_[_**PanelGroup**_](namespacePanelGroup.md) _'s_[_**InputBase**_](classOpenSkyhawk_1_1InputBase.md) _list._    
        * **class** [**OpenSkyhawk::RotaryAcceleratedEncoder**](classOpenSkyhawk_1_1RotaryAcceleratedEncoder.md) `RotaryEncoder` _plus the two behaviours of_`DcsBios::RotaryAcceleratedEncoder` _, both on by construction. Header-only: the logic lives in the_[_**RotaryEncoder**_](classOpenSkyhawk_1_1RotaryEncoder.md) _family base._
    * **class** [**OpenSkyhawk::Switch2Pos**](classOpenSkyhawk_1_1Switch2Pos.md) _Debounced 2-position switch. Self-registers into_ [_**PanelGroup**_](namespacePanelGroup.md) _'s_[_**InputBase**_](classOpenSkyhawk_1_1InputBase.md) _list._    
        * **class** [**OpenSkyhawk::SwitchWithCover2Pos**](classOpenSkyhawk_1_1SwitchWithCover2Pos.md) _Guarded switch — the DcsBios::SwitchWithCover2Pos equivalent. One physical switch pin drives two sim controls: the guard cover and the switch it protects._ 
* **class** [**OpenSkyhawk::OutputBase**](classOpenSkyhawk_1_1OutputBase.md) _Abstract base for all DCS-driven output objects._     
    * **class** [**OpenSkyhawk::AnalogOutput**](classOpenSkyhawk_1_1AnalogOutput.md) _Abstract base for outputs driven by one 16-bit DCS-BIOS value (FirmwarePlan D16)._     
        * **class** [**OpenSkyhawk::Dimmer**](classOpenSkyhawk_1_1Dimmer.md) _PWM dimmer output — the DcsBios::Dimmer equivalent. Maps a 16-bit DCS-BIOS value to PWM duty on a direct GPIO timer pin._ 
        * **class** [**OpenSkyhawk::IntegerOutput**](classOpenSkyhawk_1_1IntegerOutput.md) [_**Callback**_](classOpenSkyhawk_1_1IntegerOutput.md#typedef-callback) _output — the DcsBios::IntegerBuffer equivalent, for outputs no built-in class covers (a custom display, an LCD, a bespoke actuator)._
    * **class** [**OpenSkyhawk::DrumDisplay**](classOpenSkyhawk_1_1DrumDisplay.md) _Rolling-drum OLED readout. One instance == one OLED panel._ 
    * **class** [**OpenSkyhawk::LED**](classOpenSkyhawk_1_1LED.md) _Digital_ [_**LED**_](classOpenSkyhawk_1_1LED.md) _output. Drives a pin based on a DCS-BIOS state value._
    * **class** [**OpenSkyhawk::NeedleGauge**](classOpenSkyhawk_1_1NeedleGauge.md) _DCS-driven pointer gauge over any_ [_**MotorDriver**_](classOpenSkyhawk_1_1MotorDriver.md) _backend._
* **class** [**OpenSkyhawk::FaultSource**](classOpenSkyhawk_1_1FaultSource.md) _A source of node faults — implemented by any object that can fault (#163)._     
    * **class** [**OpenSkyhawk::BoardThermal**](classOpenSkyhawk_1_1BoardThermal.md) 
    * **class** [**OpenSkyhawk::DrumDisplay**](classOpenSkyhawk_1_1DrumDisplay.md) _Rolling-drum OLED readout. One instance == one OLED panel._ 
    * **class** [**OpenSkyhawk::RailMonitor**](classOpenSkyhawk_1_1RailMonitor.md) 
* **class** [**OpenSkyhawk::I2cHealth**](classOpenSkyhawk_1_1I2cHealth.md) _Per-device I2C circuit breaker. Mix into any class that talks to an I2C device._     
    * **class** [**OpenSkyhawk::DrumDisplay**](classOpenSkyhawk_1_1DrumDisplay.md) _Rolling-drum OLED readout. One instance == one OLED panel._ 
* **class** [**OpenSkyhawk::HIDAxis**](classOpenSkyhawk_1_1HIDAxis.md) _HID axis handler. Declared at sketch scope for each joystick axis._ 
* **class** [**OpenSkyhawk::HIDButton**](classOpenSkyhawk_1_1HIDButton.md) _HID button handler. Declared at sketch scope for each button._ 
* **class** [**OpenSkyhawk::HIDHatSwitch**](classOpenSkyhawk_1_1HIDHatSwitch.md) _HID hat switch handler. Declared at sketch scope for each hat switch._ 
* **class** [**OpenSkyhawk::I2cMux**](classOpenSkyhawk_1_1I2cMux.md) _Selects one downstream channel of a TCA9548A I2C multiplexer._ 
* **class** [**OpenSkyhawk::MotorDriver**](classOpenSkyhawk_1_1MotorDriver.md) _Common interface every motor/servo backend implements._     
    * **class** [**OpenSkyhawk::StepperMotor**](classOpenSkyhawk_1_1StepperMotor.md) _Non-blocking instrument-gauge stepper driven through_ [_**PinRef**_](classPinRef.md) _coils._
* **class** [**OpenSkyhawk::Pdu::CalStore**](classOpenSkyhawk_1_1Pdu_1_1CalStore.md) _The reserved flash page holding the calibration log._ 
* **class** [**OpenSkyhawk::Pdu::TelemSchedule**](classOpenSkyhawk_1_1Pdu_1_1TelemSchedule.md) 
* **class** [**OpenSkyhawk::ShiftBus**](classOpenSkyhawk_1_1ShiftBus.md) _One shared SPI shift-register bus ('165 inputs + '595 outputs)._ 
* **class** [**PinRef**](classPinRef.md) _Hardware pin abstraction used by all_ [_**OpenSkyhawk**_](namespaceOpenSkyhawk.md) _input and output classes._
* **struct** [**BatchState**](structBatchState.md) 
* **struct** [**DcsBiosInputEntry**](structDcsBiosInputEntry.md) 
* **struct** [**OpenSkyhawk::AccelPoint**](structOpenSkyhawk_1_1AccelPoint.md) _One point on the acceleration curve (SwitecX25 form)._ 
* **struct** [**OpenSkyhawk::AnalogConfig**](structOpenSkyhawk_1_1AnalogConfig.md) _Tuning for an_ [_**AnalogInput**_](classOpenSkyhawk_1_1AnalogInput.md) _. Every field has a default, so a sketch sets only what differs, by name:_`{ . hysteresis = 32, . ewmaShift = 4, . pollMs = 2 }` _(#295)._
* **struct** [**OpenSkyhawk::AngleConfig**](structOpenSkyhawk_1_1AngleConfig.md) _Tuning for an_ [_**AngleSensorInput**_](classOpenSkyhawk_1_1AngleSensorInput.md) _— the_[_**AnalogConfig**_](structOpenSkyhawk_1_1AnalogConfig.md) _fields that still mean something once the raw window comes from the centre and travel (#295). Set by name:_`{ . hysteresis = 512 }` _. Fields are only ever appended, each with a default._
* **struct** [**OpenSkyhawk::AxisCal**](structOpenSkyhawk_1_1AxisCal.md) _Captured endpoints for one axis, unsigned 0–65535 throughout._ 
* **struct** [**OpenSkyhawk::Boot::BootloaderInfo**](structOpenSkyhawk_1_1Boot_1_1BootloaderInfo.md) 
* **struct** [**OpenSkyhawk::CalBlob**](structOpenSkyhawk_1_1CalBlob.md) _The whole persisted calibration set, written and erased as one unit._ 
* **struct** [**OpenSkyhawk::DrumFlag**](structOpenSkyhawk_1_1DrumFlag.md) _Optional 2-state (or N-state) flag tape — hemisphere N/S · E/W, or a mode letter._ 
* **struct** [**OpenSkyhawk::DrumGlyph**](structOpenSkyhawk_1_1DrumGlyph.md) _A fixed (non-rolling) glyph painted between digit columns — '.', ' ', ':' etc._ 
* **struct** [**OpenSkyhawk::DrumReadout**](structOpenSkyhawk_1_1DrumReadout.md) _Complete description of one rolling readout: its sources, geometry, glyphs, flag._ 
* **struct** [**OpenSkyhawk::DrumSource**](structOpenSkyhawk_1_1DrumSource.md) _One DCS-BIOS digit source feeding a_ [_**DrumReadout**_](structOpenSkyhawk_1_1DrumReadout.md) _._
* **struct** [**OpenSkyhawk::FirmwareImage::Identity**](structOpenSkyhawk_1_1FirmwareImage_1_1Identity.md) 
* **struct** [**OpenSkyhawk::GaugeCal**](structOpenSkyhawk_1_1GaugeCal.md) _Value → position calibration for one gauge._ 
* **struct** [**OpenSkyhawk::HomeSensor**](structOpenSkyhawk_1_1HomeSensor.md) _Home-sensor parameters (_ HomeMode::SENSOR _only)._
* **struct** [**OpenSkyhawk::LinkRecovery**](structOpenSkyhawk_1_1LinkRecovery.md) _Ladder state. Zero-initialised = healthy, no backoff._ 
* **struct** [**OpenSkyhawk::Pdu::CalValues**](structOpenSkyhawk_1_1Pdu_1_1CalValues.md) _Calibration values the conversions need. Defaults = uncalibrated._ 
* **struct** [**OpenSkyhawk::Pdu::Latch**](structOpenSkyhawk_1_1Pdu_1_1Latch.md) _A condition that must hold_ `setMs` _to raise and its clear condition hold_`clearMs` _to drop._
* **struct** [**OpenSkyhawk::RailMonitor::Config**](structOpenSkyhawk_1_1RailMonitor_1_1Config.md) _Per-rail limits._ 
* **struct** [**OpenSkyhawk::StepperConfig**](structOpenSkyhawk_1_1StepperConfig.md) _Full per-instance stepper configuration. Authored per sketch (panel wiring)._ 
* **struct** [**OpenSkyhawk::ShiftBus::IsrConsumer**](structOpenSkyhawk_1_1ShiftBus_1_1IsrConsumer.md) 
* **struct** [**RxQueueEntry**](structRxQueueEntry.md) 
* **struct** [**SimGateway::GatewayDiag**](structSimGateway_1_1GatewayDiag.md) _Link-health counters and event times (#355). Reported to the host as_ `DIAG` _._
* **struct** [**TxQueueEntry**](structTxQueueEntry.md) 
* **struct** [**Uploader::Io**](structUploader_1_1Io.md) _How the uploader reaches the client and_ [_**PanelBridge**_](namespacePanelBridge.md) _._
* **class** **Adafruit_ADS1115**    
    * **class** [**ADS1115**](classADS1115.md) [_**ADS1115**_](classADS1115.md) _ADC. Inherits Adafruit\_ADS1115 without modification._

