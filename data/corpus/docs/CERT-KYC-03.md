# CERT-KYC-03: VPN, Cloud, Data Center & Virtual Private Server Subscriber KYC Rules
- **Domain:** CERT-In Cyber Security
- **Effective Period:** 2022-2026

## §3.1 Five-Year Subscriber Record Retention Mandate
**Citation Tag:** `[CERT-KYC-03 §3.1]`

Data centres, Virtual Private Server (VPS) providers, Cloud Service Providers (CSPs), and Virtual Private Network (VPN) service providers offering services in India are legally required to capture and retain validated customer registration records for a minimum period of 5 years after cancellation or withdrawal of the subscription. This 5-year subscriber retention obligation is distinct from the 180-day operational ICT system log retention mandate and applies equally to individual retail VPN subscribers and enterprise cloud tenants.

## §3.2 Mandatory Subscriber KYC Fields & Verification
**Citation Tag:** `[CERT-KYC-03 §3.2]`

Mandatory subscriber records collected by VPN, VPS, and cloud providers include: (1) validated legal name of the subscriber/entity; (2) period of hire including exact activation and deactivation timestamps; (3) IPs allotted to and used by the customer alongside NAT/PAT port mapping logs; (4) verified email address, IP address, and timestamp captured at initial registration; (5) stated purpose for hiring the service; (6) validated residential/office address and contact telephone numbers; and (7) ownership pattern of corporate subscribers. Verification must leverage Aadhaar e-KYC, DigiLocker, Video-KYC, or GSTIN/PAN verification for domestic entities.

## §3.3 Cross-Border Mirroring & Law Enforcement Production SLAs
**Citation Tag:** `[CERT-KYC-03 §3.3]`

Foreign-headquartered VPN and cloud providers serving Indian residents cannot circumvent KYC retention by routing traffic through offshore virtual servers while claiming a no-logs policy. Where primary infrastructure resides abroad, validated subscriber records and India-facing session metadata must be accessible via a registered Indian PoC or mirrored in compliance with CERT-In lawful orders. Routine CERT-In Section 70B(6) data requests must be fulfilled within 24 hours, while emergency threat-to-life or active CII attack requests require production within 2 hours.
