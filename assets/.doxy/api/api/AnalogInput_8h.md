

# File AnalogInput.h



[**FileList**](files.md) **>** [**AnalogInput**](dir_36f5dbe195072643095357faabfc57db.md) **>** [**AnalogInput.h**](AnalogInput_8h.md)

[Go to the source code of this file](AnalogInput_8h_source.md)

_Continuous analog input (potentiometer / axis) for_ [_**OpenSkyhawk**_](namespaceOpenSkyhawk.md) __[_**PanelGroup**_](namespacePanelGroup.md) _nodes._[More...](#detailed-description)

* `#include <PanelGroup.h>`













## Namespaces

| Type | Name |
| ---: | :--- |
| namespace | [**OpenSkyhawk**](namespaceOpenSkyhawk.md) <br>_Thin wrapper over Adafruit\_ADS1115; see_ [_**ADS1115.h**_](ADS1115_8h.md) _._ |


## Classes

| Type | Name |
| ---: | :--- |
| struct | [**AnalogConfig**](structOpenSkyhawk_1_1AnalogConfig.md) <br>_Tuning for an_ [_**AnalogInput**_](classOpenSkyhawk_1_1AnalogInput.md) _. Every field has a default, so a sketch sets only what differs, by name:_`{ . hysteresis = 32, . ewmaShift = 4, . pollMs = 2 }` _(#295)._ |
| class | [**AnalogInput**](classOpenSkyhawk_1_1AnalogInput.md) <br>_Continuous analog input — one analog_ `PinRef` _, normalised to a 16-bit value 0..65535. Emits the smoothed value over CAN (MULTIPOS transport). Self-registers into_[_**PanelGroup**_](namespacePanelGroup.md) _'s_[_**InputBase**_](classOpenSkyhawk_1_1InputBase.md) _list._ |


















































## Detailed Description




**Copyright:**

GPL-2.0-only — see Firmware/LICENSE 





    

------------------------------
The documentation for this class was generated from the following file `Firmware/Libraries/PanelGroup/Inputs/AnalogInput/AnalogInput.h`

