# CERT-DIR-01: CERT-In Directions 2022 Mandatory 6-Hour Incident Reporting Framework
- **Domain:** CERT-In Cyber Security
- **Effective Period:** 2022-2026

## §1.1 Scope, Applicability & Covered Entities
**Citation Tag:** `[CERT-DIR-01 §1.1]`

Under Section 70B(6) of the Information Technology Act, 2000, the Indian Computer Emergency Response Team (CERT-In) Directions dated 28 April 2022 (and 2024–2026 operational clarifications) apply mandatorily to all service providers, intermediaries, data centres, body corporates, and Government organisations operating within or serving users in India. Covered entities must designate a Point of Contact (PoC) whose name, designation, email, and 24x7 phone number are registered with CERT-In for bidirectional incident advisories. Non-compliance or willful failure to furnish required telemetry and incident reports attracts penal provisions under Section 70B(7) of the IT Act, including imprisonment up to one year or a fine up to INR 1,00,000 (1 lakh), or both.

## §1.2 Six-Hour Mandatory Reporting Window & Annex-I Triggers
**Citation Tag:** `[CERT-DIR-01 §1.2]`

Every covered entity must mandatorily report specified cyber incidents to CERT-In within 6 hours of noticing such incidents or being brought to notice about them. Annex-I lists 20 reportable incident categories, including targeted scanning or probing of critical networks, compromise of critical systems, unauthorised access of IT systems or data, defacement or malicious injection on websites, malicious code attacks (ransomware, worms, trojans), attacks on servers and database applications, data breaches and data leaks, identity theft and spoofing, denial of service (DoS/DDoS) attacks, attacks on IoT/OT devices and cloud infrastructure, and attacks on mobile apps or digital payment systems. If complete forensic root-cause details are unavailable at hour 6, an initial preliminary notice containing known indicators of compromise (IoCs) must be filed within 6 hours, followed by supplemental updates within 24 to 72 hours.

## §1.3 Incident Report Payload Format & Official Submission Channels
**Citation Tag:** `[CERT-DIR-01 §1.3]`

Initial 6-hour incident submissions to CERT-In must be transmitted via the official incident portal (incident@cert-in.org.in), automated STIX/TAXII threat feeds, or the dedicated 24x7 helpline (+91-11-24368572). Required payload fields include: (a) entity name, sector, and PoC verification token; (b) exact detection timestamp in IST (UTC+05:30) and estimated onset timestamp; (c) affected system hostnames, public IPv4/IPv6 addresses, ASNs, and cloud region identifiers; (d) Annex-I incident category code; (e) preliminary impact assessment covering CIA triad (Confidentiality, Integrity, Availability); and (f) observed IoCs such as malicious SHA-256 file hashes, C2 domains, and attacker IPs.
