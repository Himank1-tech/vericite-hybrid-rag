# CERT-LOG-02: ICT System Log Retention, NTP Synchronization & Audit Trail Standards
- **Domain:** CERT-In Cyber Security
- **Effective Period:** 2022-2026

## §2.1 180-Day Rolling Log Retention Policy
**Citation Tag:** `[CERT-LOG-02 §2.1]`

All covered entities must enable and securely maintain comprehensive logs of all ICT systems for a rolling period of 180 days within Indian jurisdiction. Mandatory log sources include firewall and IDS/IPS traffic logs, authentication and IAM access logs (SSH, RDP, SSO, MFA challenges), DNS query logs, web/API gateway access logs, endpoint detection and response (EDR) telemetry, database audit logs, and hypervisor/container orchestration audit events. Logs may be stored on-premise or in MeitY-empaneled Indian cloud regions, provided they remain immediately queryable for forensic retrieval upon CERT-In requisition.

## §2.2 IST Time Synchronization via NIC and NPL NTP Servers
**Citation Tag:** `[CERT-LOG-02 §2.2]`

To guarantee cross-organisational timeline correlation during cyber investigations, all ICT systems, routers, servers, SIEM collectors, and security appliances must synchronize their system clocks with the Network Time Protocol (NTP) servers of the National Informatics Centre (NIC) at samay1.nic.in / samay2.nic.in or the National Physical Laboratory (NPL) of India. Entities operating multi-cloud or global infrastructures may use Stratum-1/Stratum-2 internal NTP relays provided the upstream reference is traceable to NPL/NIC Indian Standard Time (IST, UTC+05:30) with maximum clock drift strictly constrained within +/- 50 milliseconds.

## §2.3 Forensic Readiness & Tamper-Evident WORM Storage
**Citation Tag:** `[CERT-LOG-02 §2.3]`

Retained 180-day security logs must be protected against log-wiping or ransomware encryption using Write-Once-Read-Many (WORM) immutable object locks or append-only cryptographic hash chaining (SHA-256 Merkle log sealing). Centralized SIEM pipelines must separate log-write credentials from domain administrator accounts so compromised endpoint admins cannot alter historical audit trails. Periodic quarterly restore drills must verify that archived 180-day logs can be rehydrated and parsed within 4 hours of a CERT-In Section 70B(6) order.
