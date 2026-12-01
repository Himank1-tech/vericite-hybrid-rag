# AIS140-CAN-14: Heavy Commercial Vehicle CAN-Bus Diagnostics & Driver Behavior Telemetry
- **Domain:** AIS-140 Fleet Telematics
- **Effective Period:** 2021-2026

## §14.1 SAE J1939 & ISO 15765 CAN-Bus Parameter Extraction
**Citation Tag:** `[AIS140-CAN-14 §14.1]`

AIS-140-compliant telematics gateways for BS-VI heavy commercial trucks and intercity coaches optionally bridge to the vehicle's SAE J1939 (250/500 kbps) or ISO 15765-4 CAN-FD 2.0B diagnostic bus in strictly read-only listen-only mode (CAN transceiver TX pin disabled via hardware diode/jumper). Supported PGNs include engine RPM, odometer, fuel level, AdBlue/DEF level, coolant temperature, and Diagnostic Trouble Codes (DTC SPN/FMI) without injecting frames onto safety-critical braking or steering buses.

## §14.2 Harsh Braking, Overspeed & Geo-Fencing Alert Thresholds
**Citation Tag:** `[AIS140-CAN-14 §14.2]`

Built-in 3-axis MEMS accelerometers (minimum +/- 8g range, 100 Hz sampling) inside the VLTD detect harsh acceleration (>= 0.35g), harsh braking (<= -0.45g), sharp cornering (>= 0.40g lateral), and vehicle tilt/rollover (> 45 degrees). Overspeed alerts (Alert ID 17) trigger when GNSS speed exceeds the state-configured speed-governor limit (e.g., 80 km/h for M2/M3 buses, 60 km/h for school buses) continuously for >= 10 seconds, while route-deviation geo-fencing alerts fire within 30 seconds of corridor exit.

## §14.3 Electric Commercial Fleet BMS & Thermal Runaway Telematics
**Citation Tag:** `[AIS140-CAN-14 §14.3]`

For electric buses and commercial EVs compliant with AIS-156 / AIS-038 Rev.2 alongside AIS-140, the VLTD ingests Battery Management System (BMS) CAN frames reporting State of Charge (SoC), cell-group min/max temperatures, and insulation resistance. If any battery module exceeds 60 deg C or exhibits rapid dT/dt (> 5 deg C/min) indicative of thermal runaway, the VLTD triggers an immediate Priority-1 thermal hazard alert over IP1/IP2 and flashes the cabin dashboard warning.
