# Prahari: agent worklog

## 2026-11-23: product plan written

**Done**
- Created `apps/prahari/` with README, `.gitignore`, and planning docs in `docs/`: PRODUCT, FEATURES, ARCHITECTURE, ROADMAP, DECISIONS.
- Scope widened from "Rust port of Vorix" to a unified security platform (EDR-lite, DLP, malware, device / app / web control, posture, vulnerability, FIM, response, SIEM-lite console). The Vorix port is now the malware module (P3).
- FEATURES.md is built from a screenshot of the Vorix head-office console (Device fleet, Security alerts, Revoked systems, Scan activity, Quarantine, USB policies, Web filtering beta, Bandwidth & web analytics, Device hardening, Audit trail, Configuration & license), plus Prahari's new sections.
- Added a catalog row in the root README.

**Settled** (see docs/DECISIONS.md): name Prahari; Rust agent and server (no Go), so DLP and detection crates run on both; Windows + macOS + Linux; Leptos console; clamd sidecar; gRPC + mTLS; Postgres first.

**Defaults the user has not confirmed**: phase order P1 visibility → P2 DLP → P3 malware; single server binary; password + TOTP sign-in first.

**Open**: desktop UI toolkit (Tauri vs native), license (GPL via Vorix code vs Apache and reimplement), macOS ES entitlement, Windows driver, multi-tenancy timing.

**Build / test status**: no code yet.

**Next**: on the user's go, start P0 (workspace, proto, server enrollment + CA + gateway, agent service + uplink + inventory, console fleet list, docker compose). Earlier Vorix plan page: https://claude.ai/artifact/MNYWjJna4rbyz4X4wBDXUN ; design canvas: https://claude.ai/artifact/UV5TvABzio1zjMYVPLM6tp

## 2026-11-23: docs consistency pass

- ROADMAP now matches FEATURES phase tags: P0 gains fleet header cards, enrollment-token UI, revocation + Revoked systems, audit trail, configuration page; P1 gains dashboard and incident grouping; P4 gains web filtering and bandwidth analytics; P5 audit item narrowed to tamper-evident hash chain + export.
- User is reviewing the docs before P0 starts. No code yet; nothing committed.
