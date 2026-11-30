# Prahari: architecture

## System view

```text
 ┌──────────────────────────── ENDPOINT ───────────────────────────────┐        ┌──────────── SERVER ─────────────┐
 │                                                                     │        │                                 │
 │  user session                privileged (root / SYSTEM)             │        │  prahari-server (one binary)    │
 │  ─────────────               ────────────────────────────           │        │  ───────────────────────────    │
 │  prahari-desktop ─┐          prahari-agent (tokio)                  │ gRPC   │  agent gateway  (tonic, mTLS)   │
 │  prahari-tray ────┼─ IPC ──▶  ├─ sensors ──▶ event bus ──▶ engines  │ mTLS   │  enrollment + internal CA       │
 │  prahari (CLI) ───┤          │   (per OS)                 │        │◀──────▶│  policy service (signed)        │
 │  browser ext ─────┘          │                ┌───────────┘         │ (agent │  ingest → detection/correlation │
 │  (DLP: upload)               │                ▼                     │ dials  │  alerts → incidents             │
 │                              ├─ detection (Sigma, YARA, IOC)        │  out)  │  REST/OpenAPI (axum)            │
 │                              ├─ dlp (classify + channel enforce)    │        │  console UI (Leptos, served)    │
 │                              ├─ malware (clamd sidecar, vault)      │        │  jobs: feeds, reports, retention│
 │                              ├─ device / app control                │        │                                 │
 │                              ├─ posture, vuln inventory, FIM        │        │  Postgres   (state, alerts)     │
 │                              ├─ response actions                    │        │  ClickHouse (telemetry, later)  │
 │                              ├─ local store (SQLite WAL, queue)     │        │  object store (evidence, later) │
 │                              └─ uplink (batch, zstd, offline queue) │        └─────────────────────────────────┘
 │                                                                     │
 │  OS sensor components (outside the Rust binary where the OS forces it):                                         │
 │   Linux   : eBPF programs (aya)          macOS : System Extension (Swift) — Endpoint Security + Network Ext    │
 │   Windows : ETW + WFP (user mode) first, minifilter driver later                                               │
 └─────────────────────────────────────────────────────────────────────┘
```

## Endpoint

### prahari-agent

- One long-running service: systemd unit, launchd daemon, Windows service
- tokio runtime; each module is a crate implementing a common `Module` trait:

```rust
trait Module {
    fn name(&self) -> &'static str;
    async fn start(&mut self, ctx: ModuleCtx) -> Result<()>;   // gets bus, store, policy watch, action sink
    async fn on_policy(&mut self, policy: &Policy) -> Result<()>;
    async fn stop(&mut self) -> Result<()>;
}
```

- **Event bus**: in-process broadcast of typed `Event`s (OCSF-shaped). Sensors publish; engines subscribe with filters so DLP only sees file-write / clipboard / device events, etc.
- **Enforcement vs. observation**: some channels must decide *before* the action completes (USB write, exec, upload). Those go through a synchronous `Verdict` path with a strict time budget (default 50 ms, fail-open or fail-closed per policy); everything else is async.
- **Local store**: SQLite (WAL) for the outbound queue, cached policy, local alerts, quarantine index. Bounded size; oldest low-severity telemetry is dropped first, alerts never.
- **Uplink**: one long-lived gRPC bidirectional stream over mTLS. Agent → server: heartbeats, inventory, event batches (zstd), alerts, action results. Server → agent: policy updates, response actions, scan jobs, rule packs.
- **Self-protection**: config and binaries owned by root/SYSTEM, signed policy and rule packs, uninstall token, watchdog restart, tamper events reported. Deeper (kernel-level) tamper protection comes later.

### Per-OS sensors

| Concern | Linux | macOS | Windows |
|---|---|---|---|
| Process exec/exit | eBPF (`sched_process_exec`) via aya | Endpoint Security `AUTH_EXEC` / `NOTIFY_EXEC` | ETW (Kernel-Process), later minifilter / PsSetCreateProcessNotify |
| File events | fanotify (enforcement), eBPF / inotify (observation) | ES `AUTH_OPEN`, `NOTIFY_WRITE`, `NOTIFY_RENAME` | ETW Kernel-File, later minifilter |
| Network | eBPF (connect/accept, DNS) | Network Extension (content filter, DNS proxy) | ETW + WFP |
| USB / devices | udev + usbguard-style authorization | IOKit + ES `AUTH_MOUNT` | SetupAPI / WMI + device install policy |
| Clipboard | X11 / Wayland (limited) | NSPasteboard poll in user agent | Clipboard listener in user agent |
| Login / auth | journald / utmp / PAM | unified log, ES `AUTHENTICATION` | Security event log 4624/4625 |

**macOS caveat**: Endpoint Security requires an Apple-granted entitlement and a notarized system extension. Development runs in the tart VM with SIP relaxed; production needs the entitlement request. Until then, macOS falls back to FSEvents, unified log and OpenBSM (observe only, no blocking).

### User-session helpers

- **prahari-tray**: status, end-user notifications ("This copy to USB was blocked by policy *PCI data*: [Request exception]")
- **prahari-desktop**: small end-user window (status, scans, quarantine, justifications). UI toolkit is still open: Tauri + Leptos vs native per OS.
- **prahari** CLI: status, scan, logs, collect diagnostics; admin actions need OS admin + local auth
- **Browser extension** (Chromium + Firefox): DLP for uploads, pastes and form posts; talks to the agent over native messaging
- Local IPC: Unix socket / named pipe; the agent checks the caller's OS identity (SO_PEERCRED, getpeereid, pipe client SID) on every request

## Server

`prahari-server` is one Rust binary (axum + tonic) with internal services. It can be split later if scale demands it; the boundaries below are module boundaries, not network ones.

| Service | Job |
|---|---|
| **Gateway** | Terminates agent mTLS streams, rate limits, authenticates by client cert, fans in events |
| **Enrollment + CA** | Issues short-lived enrollment tokens; signs agent CSRs with an internal CA; rotates certs |
| **Policy** | Policy documents per group, versioned, Ed25519-signed, diffed and pushed |
| **Ingest** | Validates, enriches (asset, user, geo, threat intel), writes telemetry |
| **Detection** | Server-side Sigma + correlation rules over the stream (multi-event, multi-host) |
| **Alerts & incidents** | Dedup, group into incidents, assignment, status, comments, SLA |
| **Response** | Queues actions to agents, tracks results, requires approval for destructive ones |
| **Feeds** | ClamAV mirror proxy, YARA / Sigma rule packs, OSV / NVD for vulnerability, IOC lists |
| **API** | REST + OpenAPI, API tokens, webhooks, syslog / CEF export |
| **Console** | Serves the Leptos web UI; passkey / TOTP sign-in, OIDC later; RBAC; audit log |

### Storage

- **Postgres**: tenants, users, roles, assets, policies, rules, alerts, incidents, actions, audit log
- **Telemetry**: starts in Postgres (time-partitioned table) behind an `EventStore` trait; moves to ClickHouse when volume needs it
- **Evidence** (DLP copies, forensic bundles, quarantined samples): filesystem first, S3-compatible store later; encrypted at rest
- Retention per data class, configurable per tenant

### Wire protocol

- protobuf (`prost` / `tonic`), versioned packages `prahari.agent.v1`, `prahari.console.v1`
- Agents always dial out (works behind NAT); server never needs inbound access to endpoints
- All agent messages carry agent id, sequence number and monotonic + wall clock, so the server can detect gaps and replays

## Repository layout (target)

```text
apps/prahari/
├─ Cargo.toml                    # [workspace]
├─ proto/                        # .proto files (agent.v1, console.v1)
├─ crates/
│  ├─ prahari-core/              # ids, config, errors, crypto helpers, signing
│  ├─ prahari-event/             # OCSF-shaped event model
│  ├─ prahari-proto/             # generated protobuf + conversions
│  ├─ prahari-policy/            # policy schema, validation, signing
│  ├─ prahari-detect/            # Sigma + IOC + rule evaluation (agent AND server)
│  ├─ prahari-classify/          # DLP classifiers + content extraction (agent AND server)
│  ├─ prahari-engine-clam/       # clamd client, freshclam runner (from the Vorix plan)
│  ├─ prahari-agent/             # service binary, module host, uplink, local store
│  │   └─ src/platform/{linux,macos,windows}/
│  ├─ prahari-mod-*/             # one crate per agent module (dlp, malware, device, app, posture, fim, response…)
│  ├─ prahari-cli/               # `prahari` binary
│  ├─ prahari-tray/              # tray binary
│  ├─ prahari-server/             # server binary
│  └─ prahari-console/           # Leptos UI
├─ sensors/
│  ├─ linux-ebpf/                # aya eBPF programs
│  ├─ macos-sysext/              # Swift system extension (ES + NE), XPC to agent
│  └─ windows-driver/            # later
├─ extensions/browser/           # DLP browser extension
├─ rules/                        # bundled Sigma / YARA / DLP packs
├─ deploy/                       # docker-compose, Helm later
├─ packaging/                    # deb / rpm / pkg / msi
├─ xtask/                        # build, sign, package, fetch third-party
└─ docs/
```

## Security of the security product

Prahari runs as root on every endpoint and holds an organisation's most sensitive data, so it is a high-value target.

- mTLS agent ↔ server; certificate pinning to the Prahari internal CA
- Everything the server pushes that changes endpoint behaviour (policy, rules, scripts, updates) is signed with keys the agent pins; a compromised database alone cannot push code
- Destructive response actions (isolate, run script, delete) can require two-person approval
- Console: passkeys / TOTP, short sessions, RBAC (viewer, analyst, responder, admin, evidence-viewer), full audit log
- DLP evidence encrypted; redacted by default
- Memory-safe languages everywhere except unavoidable OS shims (Swift for the macOS extension; C for a future Windows driver)
- Fuzz the content extractors and protocol parsers (cargo-fuzz) — they parse hostile input as root
- Supply chain: pinned dependencies, `cargo-deny`, `cargo-audit`, reproducible release builds, signed artifacts
