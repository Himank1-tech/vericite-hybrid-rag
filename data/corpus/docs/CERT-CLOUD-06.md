# CERT-CLOUD-06: Sovereign Cloud, Zero-Trust Architecture & API Security Baseline
- **Domain:** CERT-In Cyber Security
- **Effective Period:** 2023-2026

## §6.1 MeitY-Empaneled Cloud Data Residency & Encryption Sovereignty
**Citation Tag:** `[CERT-CLOUD-06 §6.1]`

Government ministries, PSU banks, and designated critical sector workloads hosted on public or hybrid clouds must reside in MeitY-empaneled Cloud Service Provider (CSP) data centres physically located within India (e.g., Mumbai, Hyderabad, Pune, Chennai regions). Data at rest must be encrypted with AES-256-GCM using Customer-Managed Keys (CMK) or Bring-Your-Own-Key (BYOK) HSMs controlled inside Indian jurisdiction, ensuring foreign cloud administrators cannot decrypt regulated citizen or telemetry payloads.

## §6.2 Zero-Trust Identity, Phishing-Resistant MFA & mTLS Mesh
**Citation Tag:** `[CERT-CLOUD-06 §6.2]`

CERT-In Zero-Trust Architecture guidelines mandate eliminating implicit network trust based on VPN perimeter location. All privileged administrative access to cloud control planes, Kubernetes clusters, and production databases must enforce phishing-resistant MFA (FIDO2/WebAuthn hardware keys) combined with Just-In-Time (JIT) ephemeral elevation capped at 4 hours. East-west microservice communication inside VPCs must use mutual TLS (mTLS 1.3) with short-lived SPIFFE/X.509 workload certificates rotated every 24 hours.

## §6.3 API Rate Limiting, OAuth2 Scopes & WAF Telemetry
**Citation Tag:** `[CERT-CLOUD-06 §6.3]`

Public and partner-facing REST/GraphQL APIs must enforce OAuth 2.1 / OpenID Connect short-lived JWTs (<= 15-minute access token TTL), strict schema validation against OpenAPI 3.1 specifications, and per-client token-bucket rate limiting to prevent BOLA (Broken Object Level Authorization) and credential stuffing. All API gateway rejections (HTTP 401/403/429) and WAF blocks must stream into the 180-day SIEM repository in real time.
