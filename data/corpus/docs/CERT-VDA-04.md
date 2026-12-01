# CERT-VDA-04: Virtual Digital Asset (VDA) & Web3 Exchange Security Controls
- **Domain:** CERT-In Cyber Security
- **Effective Period:** 2022-2026

## §4.1 VDA Transaction, Wallet Attribution & Five-Year Retention
**Citation Tag:** `[CERT-VDA-04 §4.1]`

Virtual Asset Service Providers (VASPs), Virtual Digital Asset (VDA) exchanges, and custodian wallet providers operating in India must retain all Know Your Customer (KYC) records and complete records of financial transactions for a period of 5 years, aligned with both CERT-In Directions and Prevention of Money Laundering Act (PMLA) FIU-IND rules. Retained transaction telemetry must bind on-chain transaction hashes, source/destination wallet addresses, fiat rail UTR references, device fingerprints, and login IP addresses so law enforcement can reconstruct fund flows across off-chain and on-chain ledgers.

## §4.2 Smart Contract Audits, MPC & Hot-Wallet Exposure Thresholds
**Citation Tag:** `[CERT-VDA-04 §4.2]`

CERT-In Web3 security advisories (2024–2026) recommend that regulated VDA custodians keep at least 90% of client digital assets in air-gapped Multi-Party Computation (MPC) or hardware-security-module (HSM) cold storage with multi-signature (minimum 3-of-5) quorum approval. Hot wallets must enforce automated per-hour withdrawal velocity caps and real-time circuit breakers. Any smart contract handling public deposits must undergo independent static analysis and formal verification prior to mainnet deployment and after every proxy upgrade.

## §4.3 Ransomware & Unauthorized Crypto-Drain Escalation Protocol
**Citation Tag:** `[CERT-VDA-04 §4.3]`

Unauthorized hot-wallet drains, private key compromises, bridge exploits, and ransomware extortion demands against Indian VASPs qualify as high-severity Annex-I incidents triggering the mandatory 6-hour CERT-In notification. The 6-hour submission must attach affected smart contract addresses, attacker destination wallet addresses, transaction hashes, and compromised validator/signer logs to enable immediate cross-exchange address blacklisting and I4C cybercrime freeze coordination.
