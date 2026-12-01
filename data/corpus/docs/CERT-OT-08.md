# CERT-OT-08: Critical Information Infrastructure (NCIIPC) & OT/ICS Security Directives
- **Domain:** CERT-In Cyber Security
- **Effective Period:** 2022-2026

## §8.1 NCIIPC Protected System Dual Notification & Sectors
**Citation Tag:** `[CERT-OT-08 §8.1]`

Organizations operating Protected Systems designated under Section 70 of the IT Act across critical sectors—Power & Energy, Banking & Financial Services (BFSI), Telecom, Transport (Railways, Aviation, Smart Highways), Government, and Strategic Public Enterprises—must report cyber incidents simultaneously to CERT-In (within 6 hours) and the National Critical Information Infrastructure Protection Centre (NCIIPC) within 6 hours via encrypted out-of-band channels.

## §8.2 Purdue Model OT/ICS Segmentation & Unidirectional Gateways
**Citation Tag:** `[CERT-OT-08 §8.2]`

Operational Technology (OT) and Industrial Control Systems (ICS/SCADA) must maintain strict network isolation from corporate IT networks using an Industrial DMZ (Purdue Level 3.5) and unidirectional security gateways (data diodes) for telemetry replication. Direct internet exposure of Modbus, DNP3, OPC-UA, or IEC 61850 controllers is strictly prohibited, and vendor remote maintenance requires jump-hosts with recorded session playback.

## §8.3 Ransomware Containment & Bi-Annual Cyber Crisis Drills
**Citation Tag:** `[CERT-OT-08 §8.3]`

Critical sector entities must conduct bi-annual Cyber Crisis Management Plan (CCMP) tabletop and red-team drills aligned with CERT-In's Cyber Swachhta Kendra advisories. Immutable offline golden backups for PLCs, HMIs, and Active Directory domain controllers must satisfy a Recovery Time Objective (RTO) <= 4 hours and Recovery Point Objective (RPO) <= 15 minutes for Tier-1 national infrastructure.
