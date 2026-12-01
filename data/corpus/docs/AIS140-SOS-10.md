# AIS140-SOS-10: Emergency Panic Button (SOS) Architecture & Public Safety Dispatch
- **Domain:** AIS-140 Fleet Telematics
- **Effective Period:** 2018-2026

## §10.1 Panic Switch Placement, Tactile Design & Wiring Standards
**Citation Tag:** `[AIS140-SOS-10 §10.1]`

Public transport vehicles (buses, taxis, autos, school transport) regulated under MoRTH G.S.R. 1095(E) and AIS-140 must install illuminated, red-colored, recessed panic (SOS) buttons positioned within easy reach of passengers—typically 1 button per 2 meters or near every seating row in buses, plus a driver-accessible emergency switch. Switches must be wired via dedicated fire-retardant automotive harnesses with pull-up/pull-down fault monitoring so wire-cut tampering generates a distinct diagnostic fault code.

## §10.2 Emergency Packet Priority & Dual-IP Routing Architecture
**Citation Tag:** `[AIS140-SOS-10 §10.2]`

AIS-140 requires VLT devices to maintain dual-IP routing capability: IP1 points to the State Transport Department / RTO Emergency Backend Server, while IP2 points to the fleet operator's commercial tracking platform (or a designated secondary authority IP). Regular PVT telemetry goes to both IPs, whereas pressing an SOS button triggers an immediate EA (Emergency Alert) packet transmitted strictly with highest QoS priority to IP1/Emergency Server every 5 seconds until an explicit acknowledgment (ACK) is received from the control center.

## §10.3 State Emergency Response Support System (112 ERSS) Integration
**Citation Tag:** `[AIS140-SOS-10 §10.3]`

State VLTD monitoring centers must integrate over secure REST/WebSocket APIs with India's unified Emergency Response Support System (ERSS Dial-112) operated by State Police. When an AIS-140 SOS alert arrives, the VLTD backend enriches the raw packet with vehicle registration number (VRN), chassis/VIN, owner contact, route permit, real-time speed, and live map URL, dispatching it to the nearest 112 Police Control Room (PCR) console within <= 3 seconds of packet ingestion.
