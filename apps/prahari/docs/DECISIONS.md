# Prahari: decisions

## Settled

| # | Decision | Why |
|---|---|---|
| D1 | **Name: Prahari**, one platform; the earlier Vorix port plan becomes the **malware module** (P3) | User decision, 2026-11-23. Vorix was one slice of a wider goal. |
| D2 | **Rust for agent and server** (axum + tonic + sqlx). Go is not used. | Agent must be small, no GC pauses, close to OS APIs (aya eBPF, ETW, ES FFI). Server in Rust lets the DLP classifiers (`prahari-classify`) and detection engine (`prahari-detect`) be the *same crates* on agent and server, so a rule behaves identically in both places. A Rust agent + Go server split would duplicate those engines. |
| D3 | **Agent targets Windows, macOS and Linux**; core builds on all three from P0, deep sensors arrive Linux → macOS → Windows | Carried over from the earlier Prahari plan; order follows which OS lets us hook deepest soonest. |
| D4 | **Web console in Leptos**, served by the server | Carried over; keeps the whole stack in Rust. |
| D5 | **ClamAV as a supervised clamd sidecar**, plus yara-x | Carried over from the Vorix plan; signatures load once, scans are fast. |
| D6 | Lives in **`apps/prahari/`** in this incubator until it graduates | Repo convention. |
| D7 | Agent dials out over **gRPC bidi stream + mTLS**; protobuf on the wire | Works behind NAT; typed, versioned, other-language clients possible. |
| D8 | **Postgres first** for everything; telemetry behind an `EventStore` trait so ClickHouse can replace it later | One database to run in early phases. |

## Defaults (flip any of these)

| # | Default | Alternative |
|---|---|---|
| F1 | After P0, build **P1 visibility → P2 DLP → P3 malware** | Malware before DLP, since the Vorix plan is already detailed |
| F2 | Server is **one binary** with internal service modules | Separate microservices + NATS from the start |
| F3 | Console sign-in: **password + TOTP** in P0, passkeys and OIDC later | Passkeys from day one |
| F4 | End-user desktop UI deferred to P2 (tray + notifications first) | Build the full desktop window earlier |

## Open

| # | Question | Notes |
|---|---|---|
| O1 | **Desktop UI toolkit**: Tauri 2 + Leptos (one UI) vs native (SwiftUI / WinUI 3 / GTK4) | Mockups for both exist in the earlier design canvas. Not needed until P2. |
| O2 | **License** | Code ported from Vorix (GPL-2.0-or-later) would make those parts GPL. Options: GPL/AGPL for the whole project, or Apache-2.0 and reimplement rather than port Vorix code. ClamAV as a separate process is fine either way. |
| O3 | **macOS Endpoint Security entitlement** | Needed for real-time blocking on macOS. Dev uses the tart VM with SIP relaxed. Apply when P1 macOS work starts. |
| O4 | **Windows kernel driver** | Needs an EV certificate and Microsoft attestation signing. Defer until ETW + WFP prove insufficient. |
| O5 | Multi-tenant from the start, or single-tenant until P6 | Schema carries `tenant_id` from P0 either way. |
