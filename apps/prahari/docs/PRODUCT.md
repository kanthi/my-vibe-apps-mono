# Prahari: product definition

> Prahari (प्रहरी): Sanskrit/Hindi for *sentinel* or *watchman*.

## One line

One agent, one console: endpoint protection, data loss prevention, device and app control, posture and response for Windows, macOS and Linux, self-hostable and written in Rust.

## The problem

Small and mid-sized teams end up with five security tools that do not talk to each other: an antivirus, a DLP product, an MDM for disk encryption checks, a vulnerability scanner, and maybe a SIEM. Each ships its own agent, console, policy model and alert queue. Agents fight over CPU and kernel hooks, and an analyst has to pivot across tools to answer "what happened on this laptop?".

The enterprise answers (CrowdStrike, SentinelOne, Microsoft Defender + Purview, Forcepoint, Symantec DLP) are expensive, cloud-only, or both. The open source answers (Wazuh, osquery + Fleet, OpenEDR, ClamAV, OpenDLP) each cover one slice and are hard to combine.

## What Prahari is

A single privileged agent with pluggable **modules**, managed by a single **server + web console**. Every module shares the same:

- **event model**: one schema for process, file, network, device, user and content events
- **policy model**: one policy document per group of endpoints, versioned and signed
- **detection pipeline**: rules run on the endpoint (fast, works offline) and on the server (correlation across endpoints)
- **alert and incident queue**: a DLP violation, a malware hit and a suspicious login on the same laptop show up as one incident
- **response actions**: quarantine a file, kill a process, isolate a host, block a USB device, from one place

## Who it is for

| Persona | Needs |
|---|---|
| **IT admin at a 20–500 person company** | Install once, see every machine, know it is encrypted, patched and clean, get told when data walks out |
| **Security analyst** | One alert queue, a timeline per endpoint, search across telemetry, one-click response |
| **Homelab / self-hoster / dev team** | Self-hosted, no cloud dependency, sensible defaults, scriptable CLI and API |
| **End user** (the person whose laptop it is) | Not slowed down; clear, honest explanations when something is blocked; a way to justify an override |

## Modules

The full feature list, console section by console section, is in [`FEATURES.md`](FEATURES.md).

Each module can be switched on or off per policy. Modules marked **core** are always on.

| # | Module | What it does | Origin |
|---|---|---|---|
| 1 | **Fleet & inventory** (core) | Enrollment, heartbeats, hardware, OS, users, installed software, agent health | new |
| 2 | **Telemetry / EDR** | Process, file, network, DNS, login and persistence events from per-OS sensors; endpoint timeline | new |
| 3 | **Detection engine** | Sigma rules, YARA rules (yara-x), IOC lists (hash, domain, IP), behaviour rules; on-agent and server-side correlation | new |
| 4 | **Malware protection** | ClamAV (clamd sidecar) + YARA scans: on-demand, scheduled, downloads watch, quarantine vault, signed definition updates, OS AV feed (Defender, XProtect) | **absorbed from the Vorix port plan** |
| 5 | **Data loss prevention** | Classify content (PII, PCI, secrets, source code, custom), watch exfiltration channels, log / warn / justify / block | new |
| 6 | **Device control** | USB and removable media: allow, read-only, block by vendor, product, serial or class | new |
| 7 | **Application control** | Allow or block executables by hash, signer, path, or reputation; audit mode first | new |
| 8 | **Posture & compliance** | Disk encryption, firewall, screen lock, OS updates, SIP/Gatekeeper/SecureBoot, CIS-style checks, a score per device | new |
| 9 | **Vulnerability** | Match installed software against OSV / NVD / vendor feeds; prioritise by exposure | new |
| 10 | **File integrity monitoring** | Watch critical paths and config files; diff and alert | new |
| 11 | **Network protection** | Web filtering (DNS + browser extension), bandwidth and web analytics, host firewall policy, host isolation | Vorix console had web filtering (beta) and bandwidth analytics |
| 12 | **Response** | Kill, quarantine, isolate, collect forensic bundle, run signed script, (later) live response shell | new |
| 13 | **Console / SIEM-lite** | Alerts → incidents, endpoint timeline, telemetry search, dashboards, reports, audit log, RBAC, webhooks / Slack / syslog-CEF export | new |

### DLP in more detail

DLP is the module most people will judge Prahari by, so it gets its own design.

**Classifiers** (shared crate, runs on agent and server):

- Pattern + validator: credit cards (Luhn), IBAN, US SSN, Indian Aadhaar (Verhoeff) and PAN, passport numbers, email, phone
- Secrets: API keys and tokens (AWS, GCP, GitHub, Slack, Stripe, private keys) using entropy + known prefixes
- Keywords and dictionaries with proximity ("confidential" near a project name)
- Exact data match (EDM): the admin uploads a CSV of customer records; the server hashes it; agents match hashes, never plaintext
- Document fingerprinting: register sensitive documents; partial-match via rolling hashes
- File labels: honour sensitivity labels (Microsoft Purview MIP metadata) and Prahari's own extended attribute
- Later: ML classifier for source code, contracts, resumes, financial statements

**Content extraction**: plain text, PDF, DOCX/XLSX/PPTX, ODF, RTF, CSV, archives (zip, tar, 7z with depth and size limits), email (eml/msg). OCR for images is a later, opt-in feature.

**Channels**:

| Channel | Linux | macOS | Windows |
|---|---|---|---|
| Data at rest discovery (scheduled scans) | ✓ | ✓ | ✓ |
| Copy to USB / removable media | ✓ | ✓ | ✓ |
| Clipboard | ✓ (X11/Wayland limits) | ✓ | ✓ |
| Browser upload / paste (browser extension) | ✓ | ✓ | ✓ |
| Cloud sync folders (Drive, Dropbox, OneDrive, iCloud) | ✓ | ✓ | ✓ |
| Print | CUPS | CUPS | spooler |
| Screenshots / screen share | later | later | later |
| Network uploads (local proxy / TLS inspection) | later, opt-in | later, opt-in | later, opt-in |
| Email clients | later | later | later |

**Actions**: log only → notify user → require justification → block → (later) encrypt or redact.

**Privacy by design**: incidents store the classifier hit, a redacted snippet (`4111 **** **** 1111`), file hash and metadata. Full evidence copies are off by default; when on, they are encrypted to a key only the console's evidence role can read.

## What Prahari is not (v1)

- Not an MDM: it checks posture, it does not push apps or Wi-Fi profiles
- Not a cloud security (CSPM/CWPP) or email gateway product
- Not a managed service: no 24/7 SOC, no threat-intel feed of its own (it consumes public ones)
- Not a kernel-driver-first product: user-mode and OS-sanctioned frameworks first (eBPF, Endpoint Security, ETW); kernel drivers only where nothing else works

## Principles

1. **One agent.** Every module is a crate inside the same agent binary, not a separate process with its own updater.
2. **Works offline.** Policies are cached and enforced locally; events queue and upload later.
3. **Light.** Target < 1% average CPU and < 150 MB RSS on a typical laptop with all modules on.
4. **Honest to the end user.** Every block shows why, which policy, and how to ask for an exception.
5. **Secure by default.** mTLS everywhere, signed policies and updates, tamper protection, least-privilege console roles, audit log of every admin action.
6. **Self-hosted first.** One `docker compose up` for the server; a cloud-hosted option is a later deployment choice, not a different product.
7. **Open formats.** Sigma and YARA for rules, OpenAPI for the API, protobuf for the wire, OCSF-shaped events, CEF/syslog and webhooks out.

## How we will know it works

- Enroll an endpoint in under 2 minutes from a fresh console
- A test card number copied to a USB stick is blocked and appears as an incident within 10 seconds
- The EICAR file is detected and quarantined in a downloads folder within 5 seconds
- An endpoint offline for a day uploads its backlog without loss when it reconnects
- Agent overhead stays inside the budget above on the developer's own Macs and the Linux/Windows VMs
