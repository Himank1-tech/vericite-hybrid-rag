# CERT-SBOM-05: Software Bill of Materials (SBOM) & Supply Chain Vulnerability Management
- **Domain:** CERT-In Cyber Security
- **Effective Period:** 2024-2026

## §5.1 CycloneDX & SPDX SBOM Mandatory Formats
**Citation Tag:** `[CERT-SBOM-05 §5.1]`

CERT-In's Technical Guidelines on Software Bill of Materials (SBOM) require public-sector entities, critical infrastructure operators, and regulated fintech software vendors to generate and maintain machine-readable SBOMs in either CycloneDX (JSON/XML, v1.4+) or SPDX (v2.3/v3.0) formats for every production release. Each SBOM must inventory direct and transitive dependencies, package URLs (pURL), cryptographic SHA-256 component hashes, supplier provenance, license identifiers, and known Vulnerability Exploitability eXchange (VEX) status statements.

## §5.2 Critical CVE 72-Hour Patching & Mitigation SLA
**Citation Tag:** `[CERT-SBOM-05 §5.2]`

When CERT-In issues a High or Critical Vulnerability Note (CVSS v3.1/v4.0 base score >= 7.0 or actively exploited zero-day in the KEV catalog), regulated entities must perform automated SBOM impact lookups within 12 hours and deploy vendor patches or compensating virtual-patching controls (WAF rules, feature disablement, micro-segmentation) within 72 hours for internet-facing assets. Unpatched exposures exceeding 72 hours require formal risk-acceptance sign-off by the CISO and documented compensating isolation.

## §5.3 Third-Party CI/CD Pipeline & Open-Source Dependency Governance
**Citation Tag:** `[CERT-SBOM-05 §5.3]`

Software suppliers delivering builds to Indian government or banking networks must enforce SLSA Level 2+ build provenance attestation, signed container images (Sigstore/Cosign), and automated secret scanning in CI/CD pipelines. Dependency confusion and typosquatting risks must be mitigated via private artifact mirrors with hash-pinning (lockfiles) and mandatory SBOM diff checks prior to production promotion.
