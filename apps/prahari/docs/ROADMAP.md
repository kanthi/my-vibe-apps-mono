# Prahari: roadmap

Each phase ends with something that runs end to end. Phases after P0 can be reordered; the order below is the default (see `DECISIONS.md`).

Platform rule: the agent core, uplink and inventory build and run on **Linux, macOS and Windows from P0** (CI on all three). Deep sensors land per OS in the order **Linux → macOS → Windows**, because eBPF needs no vendor approval, macOS needs the Endpoint Security entitlement, and Windows deep hooks eventually need a signed driver.

## P0 — Foundations

- Cargo workspace, `proto/` with `agent.v1`, CI (fmt, clippy, test, cargo-deny) on Linux/macOS/Windows
- `prahari-server`: Postgres via sqlx migrations, internal CA, enrollment tokens, agent gateway (bidi gRPC stream, mTLS), heartbeats
- `prahari-agent`: runs as systemd / launchd / Windows service, enrolls, keeps the stream alive with backoff, offline queue in SQLite
- Inventory: hostname, OS, hardware, users, installed software, network interfaces
- Console: admin sign-in (password + TOTP to start), fleet list with header cards (enrolled, online now), endpoint detail page
- Enrollment tokens and per-OS install commands from the console; revoke an agent (CRL) and a Revoked systems list
- Audit trail: every admin action recorded (who, when, from where, before / after)
- Configuration page: console URL, retention, signing keys / CA status
- `deploy/docker-compose.yml`: server + Postgres
- **Done when**: a Linux VM, the tart macOS VM and a Windows VM enroll and show up live in the console

## P1 — Visibility and detection

- Event model (`prahari-event`) and local event bus
- Linux eBPF sensors: process, file, network, DNS
- macOS: FSEvents + unified log + process polling fallback; Endpoint Security system extension behind a feature flag (tart VM)
- Windows: ETW process / file / network
- `prahari-detect`: Sigma subset + IOC matching on the agent; alerts upload immediately
- Console: dashboard, endpoint timeline, telemetry search, alert queue with incident grouping
- **Done when**: running a Sigma test case (e.g. a reverse shell one-liner) on a VM raises an alert in the console within 10 s

## P2 — Data loss prevention v1

- `prahari-classify`: pattern + validator classifiers, secrets, keywords, text extraction for PDF / Office / archives
- Policy editor in the console (classifier set + channel + action)
- Channels: data-at-rest discovery, removable media, clipboard, cloud sync folders
- Browser extension: upload / paste inspection via native messaging
- End-user notifications with justification flow
- Incidents with redacted snippets
- **Done when**: copying a file of test card numbers to USB is blocked on Linux and macOS, and logged with a redacted snippet

## P3 — Malware protection (absorbed Vorix plan)

- `prahari-engine-clam`: supervised clamd + freshclam, INSTREAM scanning
- YARA via yara-x, rule packs pushed by the server
- On-demand, scheduled and downloads-watch scans; quarantine vault with restore; Vorix 1.2.x vault importer
- OS AV feed: Defender event log, XProtect via unified log
- Console: scan jobs, quarantine across the fleet
- **Done when**: EICAR in a downloads folder is quarantined in < 5 s and visible in the console

## P4 — Control and posture

- Device control (USB allow / read-only / block)
- Application control (audit mode first, then enforce)
- Posture checks + score: encryption, firewall, screen lock, updates, SIP / Gatekeeper / Secure Boot
- Vulnerability matching against OSV / NVD
- File integrity monitoring
- Web filtering (agent DNS filter + browser extension rules) and bandwidth & web analytics
- **Done when**: a device-posture dashboard shows real scores for all three VMs

## P5 — Response and hardening

- Response actions: kill, quarantine, isolate host (firewall), collect bundle, run signed script; two-person approval
- Tamper protection, uninstall token, watchdog
- RBAC roles, tamper-evident audit log (hash chain) with export, OIDC sign-in
- Integrations: webhooks, Slack, syslog / CEF
- Fuzzing of extractors and protocol; `cargo-audit` gate
- **Done when**: an analyst can isolate a VM from the console and release it, and both actions are in the audit log

## P6 — Packaging and scale

- Installers: .deb / .rpm with signed repo, notarized .pkg, MSI
- Signed auto-update for the agent, staged rollouts from the console
- ClickHouse telemetry backend, evidence object store, retention jobs
- Windows deep sensors (minifilter) if needed; macOS ES entitlement in production
- Multi-tenant mode
- **Done when**: a fresh machine installs from a package, enrolls with a token on the command line, and updates itself
