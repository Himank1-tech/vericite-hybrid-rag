# AIS140-PROTO-11: AIS-140 Telemetry Packet Protocol, Transmission Cadence & Buffering
- **Domain:** AIS-140 Fleet Telematics
- **Effective Period:** 2018-2026

## §11.1 Standard ASCII/JSON Packet Schema, Headers & CRC Checksums
**Citation Tag:** `[AIS140-PROTO-11 §11.1]`

Standard AIS-140 telemetry frames use delimited ASCII packets starting with '$' header and ending with '*' followed by a 16-bit CRC checksum (e.g., $PVT for Normal Position-Velocity-Time, $EPB for Emergency Panic Button, $ALT for Alert packets, $HEL for Health packets). Mandatory fields in every $PVT frame include: Vendor ID, Firmware Version, Packet Type, Alert ID (01–17), Packet Status ('L' for Live, 'H' for History), IMEI (15 digits), Vehicle Registration Number, GPS Fix ('1'/'0'), DDMMYYYY date, HHMMSS UTC/IST time, Latitude/Longitude with N/S/E/W hemisphere, Speed (km/h), Heading, Satellite Count, Altitude, PDOP, HDOP, Network Operator, Ignition Status, Main Power Status, Main Input Voltage, Internal Battery Voltage, Emergency Status, GSM Signal Strength, and MCC/MNC/LAC/CellID.

## §11.2 Dynamic Ignition-On, Ignition-Off & Emergency Ping Frequencies
**Citation Tag:** `[AIS140-PROTO-11 §11.2]`

AIS-140 specifies configurable transmission cadences managed via OTA SMS/TCP commands: (a) Ignition ON (normal movement): default 10-second interval (configurable between 5s and 60s); (b) Ignition OFF (parked/sleep mode): default 10-minute (600s) heartbeat interval to conserve vehicle battery; (c) Emergency / SOS state: 5-second burst interval until server-side clearance; and (d) Health packet ($HEL): transmitted every 30 minutes reporting flash buffer utilization, voltage rail diagnostics, and analog/digital I/O pin states.

## §11.3 Offline Dead-Zone Storage (40,000 Records) & Store-and-Forward
**Citation Tag:** `[AIS140-PROTO-11 §11.3]`

To handle cellular dead zones along highways and hilly terrain, every AIS-140 VLTD must include non-volatile flash memory capable of buffering a minimum of 40,000 complete telemetry records in FIFO circular order. Once 2G/4G LTE cellular connectivity resumes, the device must automatically transmit buffered records marked with Packet Status 'H' (History) in chronological or priority-interleaved order without blocking live 'L' packets or SOS emergency alerts.
