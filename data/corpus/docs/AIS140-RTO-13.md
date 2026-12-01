# AIS140-RTO-13: VAHAN Portal Integration, ARAI/ICAT Type Approval & Fitment Certification
- **Domain:** AIS-140 Fleet Telematics
- **Effective Period:** 2018-2026

## §13.1 ARAI/ICAT Type Approval, COP & EMI/EMC Certification Flow
**Citation Tag:** `[AIS140-RTO-13 §13.1]`

Before a VLTD model can be sold or fitted onto commercial vehicles in India, the OEM must secure Type Approval Certification (TAC) from an authorized testing agency under CMVR Rule 126—specifically ARAI (Pune), ICAT (Manesar), GARC (Chennai), or CIRT (Pune). Testing validates AIS-140 functional packets, SOS latency, NavIC accuracy, IP65 environmental stress, and AIS-004 EMI/EMC immunity. Approved OEMs undergo annual Conformity of Production (COP) audits to retain VAHAN OEM whitelist status.

## §13.2 VAHAN / VLTD Backend Registration & Fitment Activation
**Citation Tag:** `[AIS140-RTO-13 §13.2]`

During fitment at an RTO-authorized Retro-Fitment Center (RFC), the technician binds the VLTD's 15-digit IMEI, eSIM ICCID, and TAC number against the vehicle's Engine Number, Chassis Number, and VRN on the MoRTH VAHAN / State VLTD portal. Activation requires receiving at least one live $PVT health packet and one verified test $EPB (SOS) test packet at the state backend before the VAHAN Fitment Certificate (Form-A140) is digitally issued for RTO registration or permit grant.

## §13.3 Annual Fitness Renewal, Device Transfer & Deactivation Rules
**Citation Tag:** `[AIS140-RTO-13 §13.3]`

During annual RTO Vehicle Fitness Certificate (FC) renewal, the VAHAN portal performs a live API check confirming the registered VLTD is actively transmitting valid NavIC/GPS packets within the preceding 24 hours and has an active eSIM subscription. If a vehicle is scrapped or a VLTD is replaced due to hardware failure, the RFC must record an authenticated de-mapping event on VAHAN so the old IMEI cannot spoof another vehicle.
