

# Namespace SimGateway



[**Namespace List**](namespaces.md) **>** [**SimGateway**](namespaceSimGateway.md)




















## Classes

| Type | Name |
| ---: | :--- |
| struct | [**GatewayDiag**](structSimGateway_1_1GatewayDiag.md) <br>_Link-health counters and event times (#355). Reported to the host as_ `DIAG` _._ |


## Public Types

| Type | Name |
| ---: | :--- |
| enum uint8\_t | [**Anim**](#enum-anim)  <br>_Non-blocking animation patterns (millis()-based)._  |
| enum uint8\_t | [**LedState**](#enum-ledstate)  <br>[_**SimGateway**_](namespaceSimGateway.md) _status states, highest priority first._ |






## Public Static Attributes

| Type | Name |
| ---: | :--- |
|  uint32\_t | [**CDC\_STALL\_MS**](#variable-cdc_stall_ms)   = `1000`<br> |
|  uint16\_t | [**CDC\_TO\_UART\_BUDGET**](#variable-cdc_to_uart_budget)   = `64`<br> |
|  uint8\_t | [**DEFAULT\_UART\_RX\_PIN**](#variable-default_uart_rx_pin)   = `1`<br>_RP2040 UART0 RX from_ [_**PanelBridge**_](namespacePanelBridge.md) _TX._ |
|  uint8\_t | [**DEFAULT\_UART\_TX\_PIN**](#variable-default_uart_tx_pin)   = `0`<br>_RP2040 UART0 TX to_ [_**PanelBridge**_](namespacePanelBridge.md) _RX._ |
|  uint16\_t | [**RELAY\_LINE\_MAX**](#variable-relay_line_max)   = `128`<br> |
|  size\_t | [**UART\_RX\_QUEUE\_BYTES**](#variable-uart_rx_queue_bytes)   = `1024`<br> |
|  uint32\_t | [**WATCHDOG\_MS**](#variable-watchdog_ms)   = `3000`<br>_Hardware watchdog timeout. Armed by the first_ [_**loop()**_](namespaceSimGateway.md#function-loop) _call, fed by every call._ |














## Public Functions

| Type | Name |
| ---: | :--- |
|  const [**OpenSkyhawk::CalBlob**](structOpenSkyhawk_1_1CalBlob.md) & | [**calibration**](#function-calibration) () <br>_The calibration currently applied to dispatched axis values._  |
|  const [**GatewayDiag**](structSimGateway_1_1GatewayDiag.md) & | [**diagnostics**](#function-diagnostics) () <br>_The live link-health counters. Safe to call at any time._  |
|  void | [**loop**](#function-loop) () <br>_Relay bytes and dispatch HID frames. Call once per_ [_**loop()**_](namespaceSimGateway.md#function-loop) _iteration._ |
|  void | [**setup**](#function-setup) (SerialUART & uart, uint8\_t txPin=[**DEFAULT\_UART\_TX\_PIN**](namespaceSimGateway.md#variable-default_uart_tx_pin), uint8\_t rxPin=[**DEFAULT\_UART\_RX\_PIN**](namespaceSimGateway.md#variable-default_uart_rx_pin)) <br>_Initialise USB identity, the HID device, and the UART link to_ [_**PanelBridge**_](namespacePanelBridge.md) _._ |
|  void | [**statusLedBegin**](#function-statusledbegin) () <br>_Configure GP2 (green) / GP3 (red) as outputs, both off. Call once from_ [_**setup()**_](namespaceSimGateway.md#function-setup) _._ |
|  void | [**statusTick**](#function-statustick) () <br>_Advance the status-LED state machine and animation. Call once per_ [_**loop()**_](namespaceSimGateway.md#function-loop) _._ |




























## Public Types Documentation




### enum Anim 

_Non-blocking animation patterns (millis()-based)._ 
```C++
enum SimGateway::Anim {
    OFF,
    SOLID,
    SLOW,
    FAST,
    ALT,
    PULSE
};
```




<hr>



### enum LedState 

[_**SimGateway**_](namespaceSimGateway.md) _status states, highest priority first._
```C++
enum SimGateway::LedState {
    FAULT,
    NO_HOST,
    STREAMING,
    USB_IDLE,
    INIT
};
```



Resolved each tick; the highest-priority active state wins. 


        

<hr>
## Public Static Attributes Documentation




### variable CDC\_STALL\_MS 

```C++
uint32_t SimGateway::CDC_STALL_MS;
```



The CDC IN endpoint counts as stalled after this long with DTR held, bytes pending and nothing drained. The host OS keeps polling an open port into its own buffer even when the application is not reading, so a FIFO that stays full this long means the host's USB stack stopped polling — a configured-but-dead link that `mounted()` alone cannot see. 


        

<hr>



### variable CDC\_TO\_UART\_BUDGET 

```C++
uint16_t SimGateway::CDC_TO_UART_BUDGET;
```



Host→PanelBridge bytes forwarded per [**loop()**](namespaceSimGateway.md#function-loop) call. The UART write blocks once its 32-byte hardware FIFO is full (~40 µs per byte), so an uncapped drain of a DCS export burst would hold [**loop()**](namespaceSimGateway.md#function-loop) for tens of ms. 64 bytes bounds it at ~2.6 ms. 


        

<hr>



### variable DEFAULT\_UART\_RX\_PIN 

_RP2040 UART0 RX from_ [_**PanelBridge**_](namespacePanelBridge.md) _TX._
```C++
uint8_t SimGateway::DEFAULT_UART_RX_PIN;
```




<hr>



### variable DEFAULT\_UART\_TX\_PIN 

_RP2040 UART0 TX to_ [_**PanelBridge**_](namespacePanelBridge.md) _RX._
```C++
uint8_t SimGateway::DEFAULT_UART_TX_PIN;
```




<hr>



### variable RELAY\_LINE\_MAX 

```C++
uint16_t SimGateway::RELAY_LINE_MAX;
```



Host-bound bytes per line the relay buffers. The longest real line is a `_NODE_STATUS` row at ~52 bytes (v4: 38 hex); anything longer is not a line [**PanelBridge**](namespacePanelBridge.md) sends, and is dropped. 


        

<hr>



### variable UART\_RX\_QUEUE\_BYTES 

```C++
size_t SimGateway::UART_RX_QUEUE_BYTES;
```



Bytes the UART's software RX queue holds (core default 32). At 250000 baud that is ~40 ms of [**loop()**](namespaceSimGateway.md#function-loop) latency before bytes are lost, instead of ~1.3 ms. 


        

<hr>



### variable WATCHDOG\_MS 

_Hardware watchdog timeout. Armed by the first_ [_**loop()**_](namespaceSimGateway.md#function-loop) _call, fed by every call._
```C++
uint32_t SimGateway::WATCHDOG_MS;
```




<hr>
## Public Functions Documentation




### function calibration 

_The calibration currently applied to dispatched axis values._ 
```C++
const OpenSkyhawk::CalBlob & SimGateway::calibration () 
```





**Returns:**

The in-RAM blob, loaded by [**setup()**](namespaceSimGateway.md#function-setup) from flash.


Every axis reads as uncalibrated until [**setup()**](namespaceSimGateway.md#function-setup) loads a valid blob, so this is safe to call at any time. Use [**OpenSkyhawk::axisCalValid()**](namespaceOpenSkyhawk.md#function-axiscalvalid) on an element to ask whether that particular axis is calibrated. 


        

<hr>



### function diagnostics 

_The live link-health counters. Safe to call at any time._ 
```C++
const GatewayDiag & SimGateway::diagnostics () 
```




<hr>



### function loop 

_Relay bytes and dispatch HID frames. Call once per_ [_**loop()**_](namespaceSimGateway.md#function-loop) _iteration._
```C++
void SimGateway::loop () 
```



Per call:
* Feed the watchdog (the first call arms it and hands USB servicing to yield() only, D33).
* Forward up to CDC\_TO\_UART\_BUDGET USB CDC bytes (Serial) to UART — DCS-BIOS stream to [**PanelBridge**](namespacePanelBridge.md). Calibration frames are consumed; while the uploader flashes, the client's bytes are dropped ([**Uploader::ownsUart()**](namespaceUploader.md#function-ownsuart)).
* Drain all UART bytes: 0xAA 0x55 + 4 bytes → parse controlId + value LE; dispatch to HID lists any other byte → append to the host-bound line; on `\n` the whole line is written to USB CDC, or dropped and counted (see below) 0xAA + non-0x55 → both bytes go to the line, which makes it corrupt; resume IDLE While the uploader flashes the bridge (#367) it reads the UART itself ([**Uploader::onUartByte()**](namespaceUploader.md#function-onuartbyte)) instead.
* If any HID setter fired, send the HID report exactly once. Then end an abandoned calibration session, and advance an upload ([**Uploader::tick()**](namespaceUploader.md#function-tick)).
* Status LEDs, UART error counters, FAULT self-clear.
* USB recovery ladder ([**LinkRecovery.h**](LinkRecovery_8h.md)).




**Never blocks on the host.** A line is written only if the CDC FIFO has room for all of it; otherwise it is dropped whole — never truncated — and counted in [**GatewayDiag::linesDropped**](structSimGateway_1_1GatewayDiag.md#variable-linesdropped). A line holding anything but printable ASCII (0x20–0x7E) and its `\n` is dropped as corrupt, and one longer than RELAY\_LINE\_MAX as overlong. Everything [**PanelBridge**](namespacePanelBridge.md) sends the host is a newline-framed DCS-BIOS message, so neither happens on a healthy link. Calibration frames are written whole or not at all in the same way.




**Note:**

The first call arms a WATCHDOG\_MS hardware watchdog; after that, [**loop()**](namespaceSimGateway.md#function-loop) must be called at least that often or the chip resets (production builds only).




**Note:**

Node-status reporting (#86) needs no handling here: [**PanelBridge**](namespacePanelBridge.md)'s `_NODE_STATUS` DCS-BIOS messages are ASCII (≤ 0x7F) forwarded by step 2, and the host's roster request is a DCS-BIOS export write (addr NODE\_STATUS\_REQ\_ADDR, 0xFF00) forwarded by step 1. Both transit transparently.




**Note:**

Parser state persists across calls — frames split across iterations assemble correctly. 





        

<hr>



### function setup 

_Initialise USB identity, the HID device, and the UART link to_ [_**PanelBridge**_](namespacePanelBridge.md) _._
```C++
void SimGateway::setup (
    SerialUART & uart,
    uint8_t txPin=DEFAULT_UART_TX_PIN,
    uint8_t rxPin=DEFAULT_UART_RX_PIN
) 
```



Must be the first call in the sketch's [**setup()**](namespaceSimGateway.md#function-setup). Sets USB identity before the TinyUSB stack enumerates:
* Manufacturer: "OpenSkyhawk"
* Product: "A-4E Skyhawk"
* VID/PID: 0x2E8A / 0x1166
* CDC port: "A-4E Skyhawk DCS-BIOS" (iInterface — names the serial port) Configures the UART pins, enlarges the UART's software RX queue to UART\_RX\_QUEUE\_BYTES and calls uart.begin(250000), then loads the stored axis calibration and initialises the HID descriptor, then enumerates. Also records why this boot happened (see [**diagnostics()**](namespaceSimGateway.md#function-diagnostics)).






**Parameters:**


* `uart` Hardware UART connected to [**PanelBridge**](namespacePanelBridge.md) (Serial1 / UART0 on standard board). Must not have been begun already — the RX queue size can only be set before. 
* `txPin` RP2040 UART TX pin. Defaults to GP0, wired to STM32 PA3. 
* `rxPin` RP2040 UART RX pin. Defaults to GP1, wired to STM32 PA2.



**Note:**

Calibration is loaded before the HID stack comes up, which matters only for tidiness — the load itself has no ordering requirement. Axis objects are constructed at static init, long before this runs, and they index a `.bss` blob that the C runtime has already zeroed. A zeroed blob fails axisCalValid(), so an axis dispatched before [**setup()**](namespaceSimGateway.md#function-setup) would pass through unchanged rather than divide by zero. 





        

<hr>



### function statusLedBegin 

_Configure GP2 (green) / GP3 (red) as outputs, both off. Call once from_ [_**setup()**_](namespaceSimGateway.md#function-setup) _._
```C++
void SimGateway::statusLedBegin () 
```



Called automatically by [**SimGateway::setup()**](namespaceSimGateway.md#function-setup); sketches do not call it directly. 


        

<hr>



### function statusTick 

_Advance the status-LED state machine and animation. Call once per_ [_**loop()**_](namespaceSimGateway.md#function-loop) _._
```C++
void SimGateway::statusTick () 
```



Samples USB-mount, recent DCS-BIOS activity, and the uart0 PL011 error flags, then drives GP2/GP3 for the current state. Non-blocking. Called automatically by [**SimGateway::loop()**](namespaceSimGateway.md#function-loop); sketches do not call it directly. 


        

<hr>

------------------------------
The documentation for this class was generated from the following file `Firmware/Libraries/SimGateway/SimGateway.cpp`

