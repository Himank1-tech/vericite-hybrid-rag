# AIS140-AUD-15: Backend VLTD Control Center SLA, Audit Logging & Data Privacy
- **Domain:** AIS-140 Fleet Telematics
- **Effective Period:** 2020-2026

## §15.1 State VLTD Backend 99.5% Uptime & Ingestion Latency SLA
**Citation Tag:** `[AIS140-AUD-15 §15.1]`

State Transport Department VLTD Command & Control Centers must maintain >= 99.5% annual availability hosted in MeitY-empaneled Indian data centres with active-active disaster recovery (RPO <= 5 minutes, RTO <= 30 minutes). Packet ingestion pipelines must handle bursts of >= 50,000 packets/second with end-to-end ingestion-to-dashboard latency <= 2 seconds for normal $PVT packets and <= 1 second for $EPB SOS emergency frames.

## §15.2 RTO Enforcement Escalation & Tamper Alert Workflows
**Citation Tag:** `[AIS140-AUD-15 §15.2]`

When a registered vehicle transmits repeated main-battery-cut, casing-tamper, or GNSS-jamming alerts, or remains offline ('dark vehicle') for > 72 hours while active trip permits exist, the VLTD backend automatically flags the VRN on the RTO Enforcement Dashboard and sends automated SMS/email cure notices to the permit holder. Unresolved tamper flags exceeding 7 days trigger automatic suspension of route permit renewal on VAHAN until physical RFC inspection.

## §15.3 Fleet Telemetry Retention, CERT-In Alignment & Privacy Controls
**Citation Tag:** `[AIS140-AUD-15 §15.3]`

State VLTD backends and commercial fleet SaaS platforms are covered entities under CERT-In Directions 2022 and DPDP Act 2023. Accordingly, backend infrastructure security and API audit logs must be retained for 180 days with NIC/NPL IST NTP synchronization, while raw vehicle GPS movement histories are retained for 90 to 365 days per State Transport policy with role-based access control (RBAC) masking driver PII from unauthorized viewers.
