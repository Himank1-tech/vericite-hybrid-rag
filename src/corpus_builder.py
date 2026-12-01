"""
VeriCite Domain Corpus Builder
Generates a structured 15-document / 45-section compliance & engineering
knowledge base covering:
  1. Indian Cyber Security & CERT-In Incident Reporting Guidelines (2022–2026)
  2. AIS-140 Commercial Fleet Telematics & RTO Compliance Standards

Outputs structured JSON chunks to `data/corpus/chunks.json` and individual
Markdown reference documents to `data/corpus/docs/<DOC-ID>.md`.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List


ROOT_DIR = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT_DIR / "data" / "corpus"
DOCS_DIR = CORPUS_DIR / "docs"
CHUNKS_PATH = CORPUS_DIR / "chunks.json"


@dataclass
class CorpusChunk:
    chunk_id: str
    doc_id: str
    doc_title: str
    domain: str
    section_id: str
    section_title: str
    citation_tag: str
    effective_period: str
    text: str


RAW_DOCUMENTS = [
    {
        "doc_id": "CERT-DIR-01",
        "doc_title": "CERT-In Directions 2022 Mandatory 6-Hour Incident Reporting Framework",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2022-2026",
        "sections": [
            {
                "section_id": "§1.1",
                "section_title": "Scope, Applicability & Covered Entities",
                "text": (
                    "Under Section 70B(6) of the Information Technology Act, 2000, the Indian Computer "
                    "Emergency Response Team (CERT-In) Directions dated 28 April 2022 (and 2024–2026 "
                    "operational clarifications) apply mandatorily to all service providers, intermediaries, "
                    "data centres, body corporates, and Government organisations operating within or serving "
                    "users in India. Covered entities must designate a Point of Contact (PoC) whose name, "
                    "designation, email, and 24x7 phone number are registered with CERT-In for bidirectional "
                    "incident advisories. Non-compliance or willful failure to furnish required telemetry and "
                    "incident reports attracts penal provisions under Section 70B(7) of the IT Act, including "
                    "imprisonment up to one year or a fine up to INR 1,00,000 (1 lakh), or both."
                ),
            },
            {
                "section_id": "§1.2",
                "section_title": "Six-Hour Mandatory Reporting Window & Annex-I Triggers",
                "text": (
                    "Every covered entity must mandatorily report specified cyber incidents to CERT-In within "
                    "6 hours of noticing such incidents or being brought to notice about them. Annex-I lists "
                    "20 reportable incident categories, including targeted scanning or probing of critical "
                    "networks, compromise of critical systems, unauthorised access of IT systems or data, "
                    "defacement or malicious injection on websites, malicious code attacks (ransomware, worms, "
                    "trojans), attacks on servers and database applications, data breaches and data leaks, "
                    "identity theft and spoofing, denial of service (DoS/DDoS) attacks, attacks on IoT/OT "
                    "devices and cloud infrastructure, and attacks on mobile apps or digital payment systems. "
                    "If complete forensic root-cause details are unavailable at hour 6, an initial preliminary "
                    "notice containing known indicators of compromise (IoCs) must be filed within 6 hours, "
                    "followed by supplemental updates within 24 to 72 hours."
                ),
            },
            {
                "section_id": "§1.3",
                "section_title": "Incident Report Payload Format & Official Submission Channels",
                "text": (
                    "Initial 6-hour incident submissions to CERT-In must be transmitted via the official "
                    "incident portal (incident@cert-in.org.in), automated STIX/TAXII threat feeds, or the "
                    "dedicated 24x7 helpline (+91-11-24368572). Required payload fields include: (a) entity "
                    "name, sector, and PoC verification token; (b) exact detection timestamp in IST (UTC+05:30) "
                    "and estimated onset timestamp; (c) affected system hostnames, public IPv4/IPv6 addresses, "
                    "ASNs, and cloud region identifiers; (d) Annex-I incident category code; (e) preliminary "
                    "impact assessment covering CIA triad (Confidentiality, Integrity, Availability); and "
                    "(f) observed IoCs such as malicious SHA-256 file hashes, C2 domains, and attacker IPs."
                ),
            },
        ],
    },
    {
        "doc_id": "CERT-LOG-02",
        "doc_title": "ICT System Log Retention, NTP Synchronization & Audit Trail Standards",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2022-2026",
        "sections": [
            {
                "section_id": "§2.1",
                "section_title": "180-Day Rolling Log Retention Policy",
                "text": (
                    "All covered entities must enable and securely maintain comprehensive logs of all ICT "
                    "systems for a rolling period of 180 days within Indian jurisdiction. Mandatory log sources "
                    "include firewall and IDS/IPS traffic logs, authentication and IAM access logs (SSH, RDP, "
                    "SSO, MFA challenges), DNS query logs, web/API gateway access logs, endpoint detection and "
                    "response (EDR) telemetry, database audit logs, and hypervisor/container orchestration audit "
                    "events. Logs may be stored on-premise or in MeitY-empaneled Indian cloud regions, provided "
                    "they remain immediately queryable for forensic retrieval upon CERT-In requisition."
                ),
            },
            {
                "section_id": "§2.2",
                "section_title": "IST Time Synchronization via NIC and NPL NTP Servers",
                "text": (
                    "To guarantee cross-organisational timeline correlation during cyber investigations, all "
                    "ICT systems, routers, servers, SIEM collectors, and security appliances must synchronize "
                    "their system clocks with the Network Time Protocol (NTP) servers of the National Informatics "
                    "Centre (NIC) at samay1.nic.in / samay2.nic.in or the National Physical Laboratory (NPL) of "
                    "India. Entities operating multi-cloud or global infrastructures may use Stratum-1/Stratum-2 "
                    "internal NTP relays provided the upstream reference is traceable to NPL/NIC Indian Standard "
                    "Time (IST, UTC+05:30) with maximum clock drift strictly constrained within +/- 50 milliseconds."
                ),
            },
            {
                "section_id": "§2.3",
                "section_title": "Forensic Readiness & Tamper-Evident WORM Storage",
                "text": (
                    "Retained 180-day security logs must be protected against log-wiping or ransomware encryption "
                    "using Write-Once-Read-Many (WORM) immutable object locks or append-only cryptographic hash "
                    "chaining (SHA-256 Merkle log sealing). Centralized SIEM pipelines must separate log-write "
                    "credentials from domain administrator accounts so compromised endpoint admins cannot alter "
                    "historical audit trails. Periodic quarterly restore drills must verify that archived 180-day "
                    "logs can be rehydrated and parsed within 4 hours of a CERT-In Section 70B(6) order."
                ),
            },
        ],
    },
    {
        "doc_id": "CERT-KYC-03",
        "doc_title": "VPN, Cloud, Data Center & Virtual Private Server Subscriber KYC Rules",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2022-2026",
        "sections": [
            {
                "section_id": "§3.1",
                "section_title": "Five-Year Subscriber Record Retention Mandate",
                "text": (
                    "Data centres, Virtual Private Server (VPS) providers, Cloud Service Providers (CSPs), and "
                    "Virtual Private Network (VPN) service providers offering services in India are legally "
                    "required to capture and retain validated customer registration records for a minimum "
                    "period of 5 years after cancellation or withdrawal of the subscription. This 5-year "
                    "subscriber retention obligation is distinct from the 180-day operational ICT system log "
                    "retention mandate and applies equally to individual retail VPN subscribers and enterprise "
                    "cloud tenants."
                ),
            },
            {
                "section_id": "§3.2",
                "section_title": "Mandatory Subscriber KYC Fields & Verification",
                "text": (
                    "Mandatory subscriber records collected by VPN, VPS, and cloud providers include: (1) validated "
                    "legal name of the subscriber/entity; (2) period of hire including exact activation and "
                    "deactivation timestamps; (3) IPs allotted to and used by the customer alongside NAT/PAT port "
                    "mapping logs; (4) verified email address, IP address, and timestamp captured at initial "
                    "registration; (5) stated purpose for hiring the service; (6) validated residential/office "
                    "address and contact telephone numbers; and (7) ownership pattern of corporate subscribers. "
                    "Verification must leverage Aadhaar e-KYC, DigiLocker, Video-KYC, or GSTIN/PAN verification "
                    "for domestic entities."
                ),
            },
            {
                "section_id": "§3.3",
                "section_title": "Cross-Border Mirroring & Law Enforcement Production SLAs",
                "text": (
                    "Foreign-headquartered VPN and cloud providers serving Indian residents cannot circumvent "
                    "KYC retention by routing traffic through offshore virtual servers while claiming a no-logs "
                    "policy. Where primary infrastructure resides abroad, validated subscriber records and "
                    "India-facing session metadata must be accessible via a registered Indian PoC or mirrored "
                    "in compliance with CERT-In lawful orders. Routine CERT-In Section 70B(6) data requests "
                    "must be fulfilled within 24 hours, while emergency threat-to-life or active CII attack "
                    "requests require production within 2 hours."
                ),
            },
        ],
    },
    {
        "doc_id": "CERT-VDA-04",
        "doc_title": "Virtual Digital Asset (VDA) & Web3 Exchange Security Controls",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2022-2026",
        "sections": [
            {
                "section_id": "§4.1",
                "section_title": "VDA Transaction, Wallet Attribution & Five-Year Retention",
                "text": (
                    "Virtual Asset Service Providers (VASPs), Virtual Digital Asset (VDA) exchanges, and "
                    "custodian wallet providers operating in India must retain all Know Your Customer (KYC) "
                    "records and complete records of financial transactions for a period of 5 years, aligned "
                    "with both CERT-In Directions and Prevention of Money Laundering Act (PMLA) FIU-IND rules. "
                    "Retained transaction telemetry must bind on-chain transaction hashes, source/destination "
                    "wallet addresses, fiat rail UTR references, device fingerprints, and login IP addresses "
                    "so law enforcement can reconstruct fund flows across off-chain and on-chain ledgers."
                ),
            },
            {
                "section_id": "§4.2",
                "section_title": "Smart Contract Audits, MPC & Hot-Wallet Exposure Thresholds",
                "text": (
                    "CERT-In Web3 security advisories (2024–2026) recommend that regulated VDA custodians keep "
                    "at least 90% of client digital assets in air-gapped Multi-Party Computation (MPC) or "
                    "hardware-security-module (HSM) cold storage with multi-signature (minimum 3-of-5) quorum "
                    "approval. Hot wallets must enforce automated per-hour withdrawal velocity caps and real-time "
                    "circuit breakers. Any smart contract handling public deposits must undergo independent "
                    "static analysis and formal verification prior to mainnet deployment and after every proxy "
                    "upgrade."
                ),
            },
            {
                "section_id": "§4.3",
                "section_title": "Ransomware & Unauthorized Crypto-Drain Escalation Protocol",
                "text": (
                    "Unauthorized hot-wallet drains, private key compromises, bridge exploits, and ransomware "
                    "extortion demands against Indian VASPs qualify as high-severity Annex-I incidents "
                    "triggering the mandatory 6-hour CERT-In notification. The 6-hour submission must attach "
                    "affected smart contract addresses, attacker destination wallet addresses, transaction "
                    "hashes, and compromised validator/signer logs to enable immediate cross-exchange address "
                    "blacklisting and I4C cybercrime freeze coordination."
                ),
            },
        ],
    },
    {
        "doc_id": "CERT-SBOM-05",
        "doc_title": "Software Bill of Materials (SBOM) & Supply Chain Vulnerability Management",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2024-2026",
        "sections": [
            {
                "section_id": "§5.1",
                "section_title": "CycloneDX & SPDX SBOM Mandatory Formats",
                "text": (
                    "CERT-In's Technical Guidelines on Software Bill of Materials (SBOM) require public-sector "
                    "entities, critical infrastructure operators, and regulated fintech software vendors to "
                    "generate and maintain machine-readable SBOMs in either CycloneDX (JSON/XML, v1.4+) or "
                    "SPDX (v2.3/v3.0) formats for every production release. Each SBOM must inventory direct "
                    "and transitive dependencies, package URLs (pURL), cryptographic SHA-256 component hashes, "
                    "supplier provenance, license identifiers, and known Vulnerability Exploitability eXchange "
                    "(VEX) status statements."
                ),
            },
            {
                "section_id": "§5.2",
                "section_title": "Critical CVE 72-Hour Patching & Mitigation SLA",
                "text": (
                    "When CERT-In issues a High or Critical Vulnerability Note (CVSS v3.1/v4.0 base score >= 7.0 "
                    "or actively exploited zero-day in the KEV catalog), regulated entities must perform automated "
                    "SBOM impact lookups within 12 hours and deploy vendor patches or compensating virtual-patching "
                    "controls (WAF rules, feature disablement, micro-segmentation) within 72 hours for "
                    "internet-facing assets. Unpatched exposures exceeding 72 hours require formal risk-acceptance "
                    "sign-off by the CISO and documented compensating isolation."
                ),
            },
            {
                "section_id": "§5.3",
                "section_title": "Third-Party CI/CD Pipeline & Open-Source Dependency Governance",
                "text": (
                    "Software suppliers delivering builds to Indian government or banking networks must enforce "
                    "SLSA Level 2+ build provenance attestation, signed container images (Sigstore/Cosign), and "
                    "automated secret scanning in CI/CD pipelines. Dependency confusion and typosquatting risks "
                    "must be mitigated via private artifact mirrors with hash-pinning (lockfiles) and mandatory "
                    "SBOM diff checks prior to production promotion."
                ),
            },
        ],
    },
    {
        "doc_id": "CERT-CLOUD-06",
        "doc_title": "Sovereign Cloud, Zero-Trust Architecture & API Security Baseline",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2023-2026",
        "sections": [
            {
                "section_id": "§6.1",
                "section_title": "MeitY-Empaneled Cloud Data Residency & Encryption Sovereignty",
                "text": (
                    "Government ministries, PSU banks, and designated critical sector workloads hosted on "
                    "public or hybrid clouds must reside in MeitY-empaneled Cloud Service Provider (CSP) data "
                    "centres physically located within India (e.g., Mumbai, Hyderabad, Pune, Chennai regions). "
                    "Data at rest must be encrypted with AES-256-GCM using Customer-Managed Keys (CMK) or "
                    "Bring-Your-Own-Key (BYOK) HSMs controlled inside Indian jurisdiction, ensuring foreign "
                    "cloud administrators cannot decrypt regulated citizen or telemetry payloads."
                ),
            },
            {
                "section_id": "§6.2",
                "section_title": "Zero-Trust Identity, Phishing-Resistant MFA & mTLS Mesh",
                "text": (
                    "CERT-In Zero-Trust Architecture guidelines mandate eliminating implicit network trust "
                    "based on VPN perimeter location. All privileged administrative access to cloud control "
                    "planes, Kubernetes clusters, and production databases must enforce phishing-resistant MFA "
                    "(FIDO2/WebAuthn hardware keys) combined with Just-In-Time (JIT) ephemeral elevation "
                    "capped at 4 hours. East-west microservice communication inside VPCs must use mutual TLS "
                    "(mTLS 1.3) with short-lived SPIFFE/X.509 workload certificates rotated every 24 hours."
                ),
            },
            {
                "section_id": "§6.3",
                "section_title": "API Rate Limiting, OAuth2 Scopes & WAF Telemetry",
                "text": (
                    "Public and partner-facing REST/GraphQL APIs must enforce OAuth 2.1 / OpenID Connect "
                    "short-lived JWTs (<= 15-minute access token TTL), strict schema validation against "
                    "OpenAPI 3.1 specifications, and per-client token-bucket rate limiting to prevent BOLA "
                    "(Broken Object Level Authorization) and credential stuffing. All API gateway rejections "
                    "(HTTP 401/403/429) and WAF blocks must stream into the 180-day SIEM repository in real time."
                ),
            },
        ],
    },
    {
        "doc_id": "CERT-DPDP-07",
        "doc_title": "DPDP Act 2023 Breach Notification & CERT-In Dual Reporting Matrix",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2023-2026",
        "sections": [
            {
                "section_id": "§7.1",
                "section_title": "Dual Escalation to Data Protection Board (DPB) & CERT-In",
                "text": (
                    "When a cyber security incident also compromises personal digital data of Data Principals "
                    "in India, the Data Fiduciary faces a dual statutory reporting obligation: (1) notify "
                    "CERT-In within 6 hours under Section 70B(6) of the IT Act, and (2) notify both the Data "
                    "Protection Board of India (DPB) and every affected Data Principal without delay under "
                    "Section 8(6) of the Digital Personal Data Protection (DPDP) Act, 2023. Filing with CERT-In "
                    "alone does not satisfy the DPDP Act obligation, and failure to report personal data "
                    "breaches to the DPB attracts administrative penalties up to INR 200 crore."
                ),
            },
            {
                "section_id": "§7.2",
                "section_title": "Personal Data Breach Classification & Harm Assessment",
                "text": (
                    "Under the DPDP Rules notification workflow, Data Fiduciaries must deliver an initial "
                    "concise notice to affected users in plain language (English or any Eighth Schedule Indian "
                    "language chosen by the user) describing the nature, extent, and timing of the breach, "
                    "likely consequences for the individual, mitigation measures implemented, and contact details "
                    "of the grievance officer. A detailed follow-up report must be filed with the DPB within "
                    "72 hours detailing affected record counts, root cause, and remediation steps."
                ),
            },
            {
                "section_id": "§7.3",
                "section_title": "Significant Data Fiduciary DPIA, Audit & DPO Mandates",
                "text": (
                    "Entities notified by the Central Government as Significant Data Fiduciaries (SDFs) based "
                    "on data volume, sensitivity, and national security impact must appoint an India-resident "
                    "Data Protection Officer (DPO) reporting directly to the Board, engage an independent data "
                    "auditor annually, and perform Data Protection Impact Assessments (DPIAs) before launching "
                    "high-risk AI profiling or large-scale telematics/biometric processing pipelines."
                ),
            },
        ],
    },
    {
        "doc_id": "CERT-OT-08",
        "doc_title": "Critical Information Infrastructure (NCIIPC) & OT/ICS Security Directives",
        "domain": "CERT-In Cyber Security",
        "effective_period": "2022-2026",
        "sections": [
            {
                "section_id": "§8.1",
                "section_title": "NCIIPC Protected System Dual Notification & Sectors",
                "text": (
                    "Organizations operating Protected Systems designated under Section 70 of the IT Act "
                    "across critical sectors—Power & Energy, Banking & Financial Services (BFSI), Telecom, "
                    "Transport (Railways, Aviation, Smart Highways), Government, and Strategic Public Enterprises—"
                    "must report cyber incidents simultaneously to CERT-In (within 6 hours) and the National "
                    "Critical Information Infrastructure Protection Centre (NCIIPC) within 6 hours via encrypted "
                    "out-of-band channels."
                ),
            },
            {
                "section_id": "§8.2",
                "section_title": "Purdue Model OT/ICS Segmentation & Unidirectional Gateways",
                "text": (
                    "Operational Technology (OT) and Industrial Control Systems (ICS/SCADA) must maintain strict "
                    "network isolation from corporate IT networks using an Industrial DMZ (Purdue Level 3.5) "
                    "and unidirectional security gateways (data diodes) for telemetry replication. Direct "
                    "internet exposure of Modbus, DNP3, OPC-UA, or IEC 61850 controllers is strictly prohibited, "
                    "and vendor remote maintenance requires jump-hosts with recorded session playback."
                ),
            },
            {
                "section_id": "§8.3",
                "section_title": "Ransomware Containment & Bi-Annual Cyber Crisis Drills",
                "text": (
                    "Critical sector entities must conduct bi-annual Cyber Crisis Management Plan (CCMP) "
                    "tabletop and red-team drills aligned with CERT-In's Cyber Swachhta Kendra advisories. "
                    "Immutable offline golden backups for PLCs, HMIs, and Active Directory domain controllers "
                    "must satisfy a Recovery Time Objective (RTO) <= 4 hours and Recovery Point Objective "
                    "(RPO) <= 15 minutes for Tier-1 national infrastructure."
                ),
            },
        ],
    },
    {
        "doc_id": "AIS140-HW-09",
        "doc_title": "AIS-140 Vehicle Location Tracking (VLT) Device Hardware & Environmental Specs",
        "domain": "AIS-140 Fleet Telematics",
        "effective_period": "2018-2026",
        "sections": [
            {
                "section_id": "§9.1",
                "section_title": "Automotive Grade Enclosure, IP65 & Voltage Protection",
                "text": (
                    "Under Automotive Industry Standard AIS-140 (Intelligent Transportation Systems — VLT "
                    "Device & Emergency Button Requirements), every commercial passenger, school bus, and "
                    "national permit goods vehicle must install a type-approved Vehicle Location Tracking "
                    "Device (VLTD). The VLT enclosure must meet a minimum IP65 ingress protection rating "
                    "(dust-tight and water-jet resistant), operate reliably across -20 deg C to +75 deg C "
                    "(storage up to +85 deg C), and withstand 9V to 32V DC vehicle electrical transients "
                    "including reverse polarity and ISO 7637-2 load-dump surges without rebooting or data loss."
                ),
            },
            {
                "section_id": "§9.2",
                "section_title": "Dual-Constellation GNSS (NavIC/IRNSS + GPS) Positioning Accuracy",
                "text": (
                    "AIS-140 Amendment-3 mandates that all VLT devices incorporate a multi-constellation GNSS "
                    "receiver supporting India's regional NavIC (IRNSS L5 / S-band or dual-frequency L1/L5) "
                    "alongside GPS and GLONASS. Horizontal positioning accuracy must achieve <= 15 meters CEP "
                    "(Circular Error Probable) under open-sky conditions, with Cold Start Time-To-First-Fix "
                    "(TTFF) <= 35 seconds, Hot Start <= 2 seconds, and continuous velocity/heading calculation "
                    "for accurate speed-governor cross-verification."
                ),
            },
            {
                "section_id": "§9.3",
                "section_title": "Internal Backup Battery & Physical Tamper Detection",
                "text": (
                    "Every AIS-140 VLTD must house an internal rechargeable automotive-grade Li-ion or LiFePO4 "
                    "backup battery capable of sustaining normal telemetry transmission for a minimum of 4 hours "
                    "upon disconnection of the main vehicle battery. Upon main power cut, enclosure opening "
                    "(casing tamper switch), or GNSS antenna cut/short-circuit, the device must immediately "
                    "trigger a high-priority tamper alert packet to the state backend with the last valid "
                    "NavIC/GPS coordinates and timestamp."
                ),
            },
        ],
    },
    {
        "doc_id": "AIS140-SOS-10",
        "doc_title": "Emergency Panic Button (SOS) Architecture & Public Safety Dispatch",
        "domain": "AIS-140 Fleet Telematics",
        "effective_period": "2018-2026",
        "sections": [
            {
                "section_id": "§10.1",
                "section_title": "Panic Switch Placement, Tactile Design & Wiring Standards",
                "text": (
                    "Public transport vehicles (buses, taxis, autos, school transport) regulated under MoRTH "
                    "G.S.R. 1095(E) and AIS-140 must install illuminated, red-colored, recessed panic (SOS) "
                    "buttons positioned within easy reach of passengers—typically 1 button per 2 meters or "
                    "near every seating row in buses, plus a driver-accessible emergency switch. Switches must "
                    "be wired via dedicated fire-retardant automotive harnesses with pull-up/pull-down fault "
                    "monitoring so wire-cut tampering generates a distinct diagnostic fault code."
                ),
            },
            {
                "section_id": "§10.2",
                "section_title": "Emergency Packet Priority & Dual-IP Routing Architecture",
                "text": (
                    "AIS-140 requires VLT devices to maintain dual-IP routing capability: IP1 points to the "
                    "State Transport Department / RTO Emergency Backend Server, while IP2 points to the fleet "
                    "operator's commercial tracking platform (or a designated secondary authority IP). Regular "
                    "PVT telemetry goes to both IPs, whereas pressing an SOS button triggers an immediate EA "
                    "(Emergency Alert) packet transmitted strictly with highest QoS priority to IP1/Emergency "
                    "Server every 5 seconds until an explicit acknowledgment (ACK) is received from the control "
                    "center."
                ),
            },
            {
                "section_id": "§10.3",
                "section_title": "State Emergency Response Support System (112 ERSS) Integration",
                "text": (
                    "State VLTD monitoring centers must integrate over secure REST/WebSocket APIs with India's "
                    "unified Emergency Response Support System (ERSS Dial-112) operated by State Police. When "
                    "an AIS-140 SOS alert arrives, the VLTD backend enriches the raw packet with vehicle "
                    "registration number (VRN), chassis/VIN, owner contact, route permit, real-time speed, "
                    "and live map URL, dispatching it to the nearest 112 Police Control Room (PCR) console "
                    "within <= 3 seconds of packet ingestion."
                ),
            },
        ],
    },
    {
        "doc_id": "AIS140-PROTO-11",
        "doc_title": "AIS-140 Telemetry Packet Protocol, Transmission Cadence & Buffering",
        "domain": "AIS-140 Fleet Telematics",
        "effective_period": "2018-2026",
        "sections": [
            {
                "section_id": "§11.1",
                "section_title": "Standard ASCII/JSON Packet Schema, Headers & CRC Checksums",
                "text": (
                    "Standard AIS-140 telemetry frames use delimited ASCII packets starting with '$' header and "
                    "ending with '*' followed by a 16-bit CRC checksum (e.g., $PVT for Normal Position-Velocity-Time, "
                    "$EPB for Emergency Panic Button, $ALT for Alert packets, $HEL for Health packets). "
                    "Mandatory fields in every $PVT frame include: Vendor ID, Firmware Version, Packet Type, "
                    "Alert ID (01–17), Packet Status ('L' for Live, 'H' for History), IMEI (15 digits), Vehicle "
                    "Registration Number, GPS Fix ('1'/'0'), DDMMYYYY date, HHMMSS UTC/IST time, Latitude/Longitude "
                    "with N/S/E/W hemisphere, Speed (km/h), Heading, Satellite Count, Altitude, PDOP, HDOP, "
                    "Network Operator, Ignition Status, Main Power Status, Main Input Voltage, Internal Battery "
                    "Voltage, Emergency Status, GSM Signal Strength, and MCC/MNC/LAC/CellID."
                ),
            },
            {
                "section_id": "§11.2",
                "section_title": "Dynamic Ignition-On, Ignition-Off & Emergency Ping Frequencies",
                "text": (
                    "AIS-140 specifies configurable transmission cadences managed via OTA SMS/TCP commands: "
                    "(a) Ignition ON (normal movement): default 10-second interval (configurable between 5s and "
                    "60s); (b) Ignition OFF (parked/sleep mode): default 10-minute (600s) heartbeat interval "
                    "to conserve vehicle battery; (c) Emergency / SOS state: 5-second burst interval until "
                    "server-side clearance; and (d) Health packet ($HEL): transmitted every 30 minutes reporting "
                    "flash buffer utilization, voltage rail diagnostics, and analog/digital I/O pin states."
                ),
            },
            {
                "section_id": "§11.3",
                "section_title": "Offline Dead-Zone Storage (40,000 Records) & Store-and-Forward",
                "text": (
                    "To handle cellular dead zones along highways and hilly terrain, every AIS-140 VLTD must "
                    "include non-volatile flash memory capable of buffering a minimum of 40,000 complete "
                    "telemetry records in FIFO circular order. Once 2G/4G LTE cellular connectivity resumes, "
                    "the device must automatically transmit buffered records marked with Packet Status 'H' "
                    "(History) in chronological or priority-interleaved order without blocking live 'L' packets "
                    "or SOS emergency alerts."
                ),
            },
        ],
    },
    {
        "doc_id": "AIS140-SIM-12",
        "doc_title": "Embedded M2M eSIM, Dual-Operator Failover & OTA Firmware Security",
        "domain": "AIS-140 Fleet Telematics",
        "effective_period": "2020-2026",
        "sections": [
            {
                "section_id": "§12.1",
                "section_title": "Automotive eSIM Dual-Profile Roaming Mandate",
                "text": (
                    "AIS-140 mandates soldered automotive-grade M2M eSIMs (MFF2 form factor rated -40 deg C to "
                    "+105 deg C) rather than removable plastic SIM cards that can be stolen or shaken loose "
                    "by chassis vibration. Each eSIM must carry dual-operator fallback profiles (primary and "
                    "secondary Indian telecom MNO profiles via GSMA eUICC SGP.02/SGP.32) enabling automatic "
                    "carrier switchover within 60 seconds if the primary cellular network loses signal or PDP "
                    "context."
                ),
            },
            {
                "section_id": "§12.2",
                "section_title": "Cryptographically Signed FOTA Updates & Rollback Safeguards",
                "text": (
                    "Firmware Over-The-Air (FOTA) updates to deployed AIS-140 devices must be signed using "
                    "ECDSA P-256 or RSA-2048 manufacturer keys and verified by an immutable secure bootloader "
                    "prior to flashing. Devices must implement dual-bank A/B flash partitioning so an "
                    "interrupted FOTA transfer or post-update boot watchdog failure automatically rolls back "
                    "to the last known-good signed firmware within 30 seconds without bricking the VLTD."
                ),
            },
            {
                "section_id": "§12.3",
                "section_title": "TLS 1.3 Mutual Authentication & Dynamic Key Rotation",
                "text": (
                    "Modernized AIS-140 v2/2025 backend gateways require encrypted TCP/MQTT transport using "
                    "TLS 1.3 with device-unique X.509 client certificates provisioned inside a hardware secure "
                    "element (ATECC608 / TPM) to block IMEI spoofing and replay attacks. Plaintext TCP sockets "
                    "are deprecated for new state RFPs, and session keys must rotate automatically every 24 "
                    "hours or upon cellular IP re-assignment."
                ),
            },
        ],
    },
    {
        "doc_id": "AIS140-RTO-13",
        "doc_title": "VAHAN Portal Integration, ARAI/ICAT Type Approval & Fitment Certification",
        "domain": "AIS-140 Fleet Telematics",
        "effective_period": "2018-2026",
        "sections": [
            {
                "section_id": "§13.1",
                "section_title": "ARAI/ICAT Type Approval, COP & EMI/EMC Certification Flow",
                "text": (
                    "Before a VLTD model can be sold or fitted onto commercial vehicles in India, the OEM must "
                    "secure Type Approval Certification (TAC) from an authorized testing agency under CMVR Rule "
                    "126—specifically ARAI (Pune), ICAT (Manesar), GARC (Chennai), or CIRT (Pune). Testing "
                    "validates AIS-140 functional packets, SOS latency, NavIC accuracy, IP65 environmental "
                    "stress, and AIS-004 EMI/EMC immunity. Approved OEMs undergo annual Conformity of "
                    "Production (COP) audits to retain VAHAN OEM whitelist status."
                ),
            },
            {
                "section_id": "§13.2",
                "section_title": "VAHAN / VLTD Backend Registration & Fitment Activation",
                "text": (
                    "During fitment at an RTO-authorized Retro-Fitment Center (RFC), the technician binds the "
                    "VLTD's 15-digit IMEI, eSIM ICCID, and TAC number against the vehicle's Engine Number, "
                    "Chassis Number, and VRN on the MoRTH VAHAN / State VLTD portal. Activation requires "
                    "receiving at least one live $PVT health packet and one verified test $EPB (SOS) test "
                    "packet at the state backend before the VAHAN Fitment Certificate (Form-A140) is digitally "
                    "issued for RTO registration or permit grant."
                ),
            },
            {
                "section_id": "§13.3",
                "section_title": "Annual Fitness Renewal, Device Transfer & Deactivation Rules",
                "text": (
                    "During annual RTO Vehicle Fitness Certificate (FC) renewal, the VAHAN portal performs a "
                    "live API check confirming the registered VLTD is actively transmitting valid NavIC/GPS "
                    "packets within the preceding 24 hours and has an active eSIM subscription. If a vehicle "
                    "is scrapped or a VLTD is replaced due to hardware failure, the RFC must record an "
                    "authenticated de-mapping event on VAHAN so the old IMEI cannot spoof another vehicle."
                ),
            },
        ],
    },
    {
        "doc_id": "AIS140-CAN-14",
        "doc_title": "Heavy Commercial Vehicle CAN-Bus Diagnostics & Driver Behavior Telemetry",
        "domain": "AIS-140 Fleet Telematics",
        "effective_period": "2021-2026",
        "sections": [
            {
                "section_id": "§14.1",
                "section_title": "SAE J1939 & ISO 15765 CAN-Bus Parameter Extraction",
                "text": (
                    "AIS-140-compliant telematics gateways for BS-VI heavy commercial trucks and intercity "
                    "coaches optionally bridge to the vehicle's SAE J1939 (250/500 kbps) or ISO 15765-4 "
                    "CAN-FD 2.0B diagnostic bus in strictly read-only listen-only mode (CAN transceiver TX pin "
                    "disabled via hardware diode/jumper). Supported PGNs include engine RPM, odometer, fuel "
                    "level, AdBlue/DEF level, coolant temperature, and Diagnostic Trouble Codes (DTC SPN/FMI) "
                    "without injecting frames onto safety-critical braking or steering buses."
                ),
            },
            {
                "section_id": "§14.2",
                "section_title": "Harsh Braking, Overspeed & Geo-Fencing Alert Thresholds",
                "text": (
                    "Built-in 3-axis MEMS accelerometers (minimum +/- 8g range, 100 Hz sampling) inside the "
                    "VLTD detect harsh acceleration (>= 0.35g), harsh braking (<= -0.45g), sharp cornering "
                    "(>= 0.40g lateral), and vehicle tilt/rollover (> 45 degrees). Overspeed alerts (Alert ID "
                    "17) trigger when GNSS speed exceeds the state-configured speed-governor limit (e.g., "
                    "80 km/h for M2/M3 buses, 60 km/h for school buses) continuously for >= 10 seconds, while "
                    "route-deviation geo-fencing alerts fire within 30 seconds of corridor exit."
                ),
            },
            {
                "section_id": "§14.3",
                "section_title": "Electric Commercial Fleet BMS & Thermal Runaway Telematics",
                "text": (
                    "For electric buses and commercial EVs compliant with AIS-156 / AIS-038 Rev.2 alongside "
                    "AIS-140, the VLTD ingests Battery Management System (BMS) CAN frames reporting State of "
                    "Charge (SoC), cell-group min/max temperatures, and insulation resistance. If any battery "
                    "module exceeds 60 deg C or exhibits rapid dT/dt (> 5 deg C/min) indicative of thermal "
                    "runaway, the VLTD triggers an immediate Priority-1 thermal hazard alert over IP1/IP2 "
                    "and flashes the cabin dashboard warning."
                ),
            },
        ],
    },
    {
        "doc_id": "AIS140-AUD-15",
        "doc_title": "Backend VLTD Control Center SLA, Audit Logging & Data Privacy",
        "domain": "AIS-140 Fleet Telematics",
        "effective_period": "2020-2026",
        "sections": [
            {
                "section_id": "§15.1",
                "section_title": "State VLTD Backend 99.5% Uptime & Ingestion Latency SLA",
                "text": (
                    "State Transport Department VLTD Command & Control Centers must maintain >= 99.5% annual "
                    "availability hosted in MeitY-empaneled Indian data centres with active-active disaster "
                    "recovery (RPO <= 5 minutes, RTO <= 30 minutes). Packet ingestion pipelines must handle "
                    "bursts of >= 50,000 packets/second with end-to-end ingestion-to-dashboard latency <= 2 "
                    "seconds for normal $PVT packets and <= 1 second for $EPB SOS emergency frames."
                ),
            },
            {
                "section_id": "§15.2",
                "section_title": "RTO Enforcement Escalation & Tamper Alert Workflows",
                "text": (
                    "When a registered vehicle transmits repeated main-battery-cut, casing-tamper, or GNSS-jamming "
                    "alerts, or remains offline ('dark vehicle') for > 72 hours while active trip permits exist, "
                    "the VLTD backend automatically flags the VRN on the RTO Enforcement Dashboard and sends "
                    "automated SMS/email cure notices to the permit holder. Unresolved tamper flags exceeding "
                    "7 days trigger automatic suspension of route permit renewal on VAHAN until physical "
                    "RFC inspection."
                ),
            },
            {
                "section_id": "§15.3",
                "section_title": "Fleet Telemetry Retention, CERT-In Alignment & Privacy Controls",
                "text": (
                    "State VLTD backends and commercial fleet SaaS platforms are covered entities under CERT-In "
                    "Directions 2022 and DPDP Act 2023. Accordingly, backend infrastructure security and API "
                    "audit logs must be retained for 180 days with NIC/NPL IST NTP synchronization, while raw "
                    "vehicle GPS movement histories are retained for 90 to 365 days per State Transport policy "
                    "with role-based access control (RBAC) masking driver PII from unauthorized viewers."
                ),
            },
        ],
    },
]


def build_corpus() -> List[CorpusChunk]:
    """Generate structured corpus files and return the list of 45 CorpusChunk objects."""
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    chunks: List[CorpusChunk] = []

    for doc in RAW_DOCUMENTS:
        doc_id = doc["doc_id"]
        doc_title = doc["doc_title"]
        domain = doc["domain"]
        effective_period = doc["effective_period"]

        md_lines = [
            f"# {doc_id}: {doc_title}",
            f"- **Domain:** {domain}",
            f"- **Effective Period:** {effective_period}",
            "",
        ]

        for sec in doc["sections"]:
            section_id = sec["section_id"]
            section_title = sec["section_title"]
            text = sec["text"].strip()
            citation_tag = f"[{doc_id} {section_id}]"
            chunk_id = f"{doc_id}_{section_id.replace('§', 'S').replace('.', '_')}"

            chunk = CorpusChunk(
                chunk_id=chunk_id,
                doc_id=doc_id,
                doc_title=doc_title,
                domain=domain,
                section_id=section_id,
                section_title=section_title,
                citation_tag=citation_tag,
                effective_period=effective_period,
                text=text,
            )
            chunks.append(chunk)

            md_lines.extend(
                [
                    f"## {section_id} {section_title}",
                    f"**Citation Tag:** `{citation_tag}`",
                    "",
                    text,
                    "",
                ]
            )

        doc_path = DOCS_DIR / f"{doc_id}.md"
        doc_path.write_text("\n".join(md_lines), encoding="utf-8")

    CHUNKS_PATH.write_text(
        json.dumps([asdict(c) for c in chunks], indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return chunks


if __name__ == "__main__":
    generated = build_corpus()
    doc_count = len({c.doc_id for c in generated})
    print(f"Built VeriCite corpus: {doc_count} documents, {len(generated)} sections -> {CHUNKS_PATH}")
