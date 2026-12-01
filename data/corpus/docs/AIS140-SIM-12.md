# AIS140-SIM-12: Embedded M2M eSIM, Dual-Operator Failover & OTA Firmware Security
- **Domain:** AIS-140 Fleet Telematics
- **Effective Period:** 2020-2026

## §12.1 Automotive eSIM Dual-Profile Roaming Mandate
**Citation Tag:** `[AIS140-SIM-12 §12.1]`

AIS-140 mandates soldered automotive-grade M2M eSIMs (MFF2 form factor rated -40 deg C to +105 deg C) rather than removable plastic SIM cards that can be stolen or shaken loose by chassis vibration. Each eSIM must carry dual-operator fallback profiles (primary and secondary Indian telecom MNO profiles via GSMA eUICC SGP.02/SGP.32) enabling automatic carrier switchover within 60 seconds if the primary cellular network loses signal or PDP context.

## §12.2 Cryptographically Signed FOTA Updates & Rollback Safeguards
**Citation Tag:** `[AIS140-SIM-12 §12.2]`

Firmware Over-The-Air (FOTA) updates to deployed AIS-140 devices must be signed using ECDSA P-256 or RSA-2048 manufacturer keys and verified by an immutable secure bootloader prior to flashing. Devices must implement dual-bank A/B flash partitioning so an interrupted FOTA transfer or post-update boot watchdog failure automatically rolls back to the last known-good signed firmware within 30 seconds without bricking the VLTD.

## §12.3 TLS 1.3 Mutual Authentication & Dynamic Key Rotation
**Citation Tag:** `[AIS140-SIM-12 §12.3]`

Modernized AIS-140 v2/2025 backend gateways require encrypted TCP/MQTT transport using TLS 1.3 with device-unique X.509 client certificates provisioned inside a hardware secure element (ATECC608 / TPM) to block IMEI spoofing and replay attacks. Plaintext TCP sockets are deprecated for new state RFPs, and session keys must rotate automatically every 24 hours or upon cellular IP re-assignment.
