# Prahari: Market Research & Planning Discussion

*Date: 2026-11-23*  
*Context: Competitive landscape analysis, feature benchmarking, and strategic recommendations against `docs/PRODUCT.md`, `docs/FEATURES.md`, `docs/ARCHITECTURE.md`, `docs/ROADMAP.md`, and `docs/DECISIONS.md`.*

## Executive Summary

Prahari sits in a genuine market white space: there is currently **no actively maintained, self-hostable open-source platform** that combines a lightweight cross-platform agent (Windows, macOS, Linux) with unified EDR, real-time Endpoint DLP, USB/App Control, posture checks, and a single console.

- **Open-source real-time Endpoint DLP is effectively nonexistent.** Legacy projects like OpenDLP (2012) and MyDLP (2014) are abandoned, leaving only standalone classifier libraries and Linux-only USB authorization daemons ([Open-Source DLP Audit](https://jazz.security/dlp-explained/dlp-basics/are-there-good-open-source-dlp-tools/)).
- **Open-source EDR/SIEM is fragmented or heavy.** Operators have to choose between heavy JVM/OpenSearch stacks ([Wazuh](https://wazuh.com/)), hunting-first DFIR tools ([Velociraptor](https://github.com/Velocidex/velociraptor)), cloud-only platforms ([LimaCharlie](https://limacharlie.io/)), Linux-only eBPF engines ([Aqua Tracee](https://github.com/aquasecurity/tracee), [Cilium Tetragon](https://github.com/cilium/tetragon)), or early-stage local Rust agents without a console ([Kunai](https://github.com/kunai-project/kunai), [Rustinel](https://github.com/Karib0u/rustinel)).
- **Commercial unified suites suffer from cloud lock-in, SKU sprawl, and weak Linux/macOS parity.** Even at $60–$230+/endpoint/year, SMB and mid-market teams (20–500 seats) face aggressive module upsells, Windows-only DLP, or heavy local agent overhead.

---

## 1. Open-Source EDR, XDR & Rust Agents

| Project | License & Self-Hosting | Agent Stack & OS | Core Strengths | Key Gaps vs. Prahari |
| :--- | :--- | :--- | :--- | :--- |
| **[Wazuh](https://wazuh.com/)** ([GitHub](https://github.com/wazuh/wazuh)) | GPLv2 / AGPLv3 ([LICENSE](https://github.com/wazuh/wazuh/blob/main/LICENSE)); heavy stack (OpenSearch/Java, Node.js, Filebeat) | C/C++ (Win, macOS, Linux, AIX, Solaris); logs, Auditd, `libbpf` | Unmatched OSS breadth: SIEM, CIS posture ([SCA](https://documentation.wazuh.com/current/user-manual/capabilities/sec-config-assessment/index.html)), FIM, CVE scanning, [ClamAV integration](https://documentation.wazuh.com/current/user-manual/capabilities/malware-detection/clam-av-logs-collection.html) | Heavy RAM footprint (~20 GB even for small clusters, [Benchmark](https://wazuh.com/blog/measuring-wazuh-performance-and-operational-efficiency/)), no native Sigma, no DLP/USB/App Control, no local agent log persistence ([Limitations](https://www.siriusopensource.com/en-us/blog/problems-and-operational-limitations-wazuh)) |
| **[Velociraptor](https://www.rapid7.com/products/velociraptor/)** ([GitHub](https://github.com/Velocidex/velociraptor)) | AGPLv3; **single static binary** (server + GUI + client) | Go (Win, macOS, Linux, FreeBSD); [Windows ETW](https://sigma.velocidex.com/docs/models/windows_etw_base/) & [Linux eBPF](https://sigma.velocidex.com/docs/artifacts/linux.ebpf.monitoring/) | Best-in-class DFIR/hunting (VQL), native on-endpoint Sigma & YARA, live shell, Win/Linux quarantine | Hunting-first (no real-time AV/EPP, no DLP, no turnkey CIS/CVE dashboard, no macOS quarantine, [Quarantine Docs](https://www.velociraptor-docs.org/docs/clients/quarantine/)) |
| **[LimaCharlie](https://limacharlie.io/)** ([Docs](https://docs.limacharlie.io/)) | Commercial SaaS (free tier: 2 sensors; $3/endpoint/mo, [Pricing](https://limacharlie.io/pricing-calculator)) | Native (~50 MB disk+RAM, <1% CPU, [FAQ](https://docs.limacharlie.io/8-reference/faq/sensor-installation/)); Win, macOS, Linux, Chrome, K8s | Closest conceptual twin: EDR + SIEM + [App Control](https://docs.limacharlie.io/5-integrations/extensions/limacharlie/app-control/) + DLP + Vuln + FIM + Velociraptor | **Strictly cloud-only on GCP** ([General FAQ](https://docs.limacharlie.io/8-reference/faq/general/)); no native USB control suite |
| **[OpenEDR](https://www.openedr.com/)** ([GitHub](https://github.com/ComodoSecurity/openedr)) | CASL (non-OSI source-available); self-hosted requires manual C++ build + ELK | C++ Windows kernel minifilter + callbacks (public repo is **Windows-only**) | Deep Windows kernel telemetry & process treeview | Public repo stale since 2022; cloud console not self-hostable; free cloud capped at 3-day retention ([Heimdal](https://heimdalsecurity.com/blog/open-source-edr-tools/)) |
| **[Elkeid](https://github.com/bytedance/Elkeid)** | Split (GPLv2 driver / Apache-2.0 agent & server / Custom Console); heavy Kafka + MongoDB + Redis stack | Rust agent + C driver + Go server (**Linux-only** in CE) | Proven Rust host agent + RASP architecture | Heavy enterprise gating (no Windows, FIM, or response actions in CE); [Elkeid-HUB](https://github.com/bytedance/Elkeid-HUB) archived Jan 2026 |
| **[Aqua Tracee](https://aquasecurity.github.io/tracee/latest)** ([GitHub](https://github.com/aquasecurity/tracee)) | Apache-2.0; single binary / K8s DaemonSet (no built-in UI) | Go + C eBPF via `libbpfgo` (**Linux-only**) | Rich behavioral signatures (Go/Rego/CEL) & forensic artifact capture | Linux/K8s-only; detection-focused rather than full prevention; requires external SIEM/UI |
| **[Cilium Tetragon](https://tetragon.io/)** ([GitHub](https://github.com/cilium/tetragon)) | Apache-2.0; single daemon / K8s DaemonSet (no built-in UI) | C eBPF + Go daemon (**Linux-only**) | In-kernel BPF-LSM filtering & synchronous enforcement (`SIGKILL` / syscall override) ([Overview](https://tetragon.io/docs/overview/)) | Linux/K8s-only; no fleet console, DLP, USB, or posture management |
| **[Kunai](https://kunai.rocks/)** ([GitHub](https://github.com/kunai-project/kunai)) | GPL-3.0; single static MUSL binary (no console) | **Rust** + Aya eBPF (**Linux-only**) | Validates Rust + Aya eBPF for ordered, enriched Sysmon-style events, IOC/YARA, process kill | Linux-only local agent; no central server, fleet console, or DLP |
| **[Rustinel](https://github.com/Karib0u/rustinel)** ([Docs](https://docs.rustinel.io)) | Apache-2.0; single binary (local NDJSON; no console yet) | **Rust** (Win ETW, Linux eBPF, experimental macOS ES + `/dev/bpf`) | Directly validates Prahari's cross-platform Rust + Sigma/YARA/IOC engine design | Early-stage local detection engine only; no server, fleet management, or DLP |

---

## 2. Fleet Management, Posture, App Control & Device Control

Self-hosted teams today must combine 3–4 separate tools because no single open-source project unifies inventory, posture, binary allowlisting, and USB control across all three OSes.

| Platform | License & Self-Hosting | OS Support | Standout Features | Key Intentional Gaps |
| :--- | :--- | :--- | :--- | :--- |
| **[Fleet (FleetDM)](https://github.com/fleetdm/fleet) + [osquery](https://github.com/osquery/osquery)** | MIT core / Commercial EE ($7/host/mo, [Review](https://www.openmsp.ai/blog/fleet-mdm-review)); self-hostable ([FAQ](https://github.com/fleetdm/fleet/blob/main/docs/Get%20started/FAQ.md)) | Win, macOS, Linux (incl. NixOS/Arch), ChromeOS, iOS/Android | 400+ CIS policies, hourly NVD/OVAL/EPSS/KEV vuln pipeline ([Vuln Docs](https://github.com/fleetdm/fleet/blob/main/docs/Contributing/vulnerability-management/vulnerability-processing.md)), GitOps YAML, transparent "My Device" tray UX | No real-time malware blocking, no native DLP, no native binary/USB allowlisting |
| **[Santa](https://github.com/northpolesec/santa)** (+ [Moroz](https://github.com/groob/moroz) / [Rudolph](https://github.com/airbnb/rudolph) / [Zentral](https://github.com/zentralopensource/zentral) / [Workshop](https://northpole.security/workshop)) | Apache-2.0 agent; MIT sync servers; Commercial Workshop | **macOS only** (Endpoint Security + Network Extension) | `MONITOR`/`LOCKDOWN` binary allowlisting, **File Access Authorization (FAA)** against infostealers ([FAA](https://northpole.security/features/file-access-authorization)), [removable media blocking & read-only remounts](https://northpole.security/docs/santa/features/removable-media-blocking) | macOS-only; ignores interpreted scripts; no CIS/CVE scanning or content DLP |
| **[USBGuard](https://github.com/USBGuard/usbguard)** | GPL-2.0; local daemon | **Linux only** | Kernel-level USB VID/PID/serial/class authorization & BadUSB protection ([Website](https://usbguard.github.io/)) | Linux-only; no central server/console; no file-level DLP or read-only remounts |
| **[Kolide (1Password Device Trust)](https://1password.com/product/device-trust)** | Commercial SaaS ([Launcher](https://github.com/kolide/launcher) open-core) | Win, macOS, Linux (incl. NixOS), mobile | Benchmark **end-user self-remediation UX** (auth-time checks, step-by-step fix guides, exemption flows, GDPR privacy center) ([End-User Docs](https://support.1password.com/device-trust-end-user-remediation/)) | SaaS-only; not an MDM/EDR/DLP; no app/USB blocking or CVE scanner |
| **[Tactical RMM](https://github.com/amidaware/tacticalrmm)** & **[MeshCentral](https://github.com/Ylianst/MeshCentral)** | Tactical: source-available (Mac/Linux & signing paid, [Sponsor](https://docs.tacticalrmm.com/sponsor/)); MeshCentral: Apache-2.0 | Win/macOS/Linux (+ agentless Intel AMT in MeshCentral) | MSP-grade remote shell/KVM, scripting, Windows patching (Tactical); ~70 MB RAM footprint (MeshCentral) | Pure IT/remote access; no CIS compliance, CVE scanning, EDR, or DLP |

*Note: A public web/GitHub search for `"Vorix Endpoint"` returned no public product, documentation, or repository—confirming the Vorix head-office console reference is purely internal/private.*

---

## 3. Endpoint DLP & Insider Risk (Prahari's Sharpest Wedge)

### Open-Source Building Blocks (No Complete Endpoint DLP Exists)
- **Abandoned legacy OSS DLP:** OpenDLP (last release Aug 2012) and MyDLP Community Edition (last commit Feb 2014) are unmaintained ([Open-Source DLP Audit](https://jazz.security/dlp-explained/dlp-basics/are-there-good-open-source-dlp-tools/)).
- **Reusable OSS classifier/secret engines:**
  - **[Microsoft Presidio](https://github.com/microsoft/presidio)** (MIT, active 2026): PII analyzer (regex, checksums, spaCy NER, context scoring), anonymizer, and OCR image redactor.
  - **[Betterleaks](https://github.com/betterleaks/betterleaks)** (MIT, active successor to [Gitleaks](https://github.com/gitleaks/gitleaks)): regex + CEL secret detection with optional live credential verification.
  - **[TruffleHog](https://github.com/trufflesecurity/trufflehog)** (AGPL-3.0): 700+ credential detectors with active live API verification.

### Commercial Endpoint DLP Benchmarks

| Platform | Deployment & OS Parity | Core Detection | Standout Channels & UX | Known Pain Points |
| :--- | :--- | :--- | :--- | :--- |
| **[Netwrix Endpoint Protector](https://www.endpointprotector.com/)** | SaaS or **on-prem virtual appliance**; **Win, macOS, Linux** (x86-64 & ARM64, kernel-neutral Linux, [Supportability](https://docs.netwrix.com/docs/endpointprotector/supportability/client-supportability)) | PII/PHI templates, N-gram source code, OCR, endpoint DPI | Granular USB/BT/MTP, browsers/GenAI (ChatGPT/Claude/Copilot, [CAP AI](https://docs.netwrix.com/docs/endpointprotector/admin/cap_module/capai)), webmail DPI, **Block & Remediate** (time-bound self-override, [Remediation KB](https://docs.netwrix.com/docs/endpointprotector/kb/content-aware-protection-and-dpi/enabling-user-remediation-in-content-aware-protection-policies)), FIPS 140-3 USB encryption | Linux **Wayland** falls back to copy-time blocking; **Snap** apps can miss file CAP hooks ([CAP Policies](https://docs.netwrix.com/docs/endpointprotector/admin/cap_module/cappolicies)); USB encryption is Win/macOS-only |
| **[Safetica](https://safetica.com/resources/blogs/top-data-loss-prevention-software-in-2024)** | Cloud or On-Prem (Windows Server + MS SQL); **Win & macOS only** ([Requirements](https://support.safetica.com/en/knowledge-base/system-requirements-and-compatibility-overview)) | Regex, context, MIP labels, OCR | **Clipboard classification spreading** (pasted text inherits source sensitivity, [Docs](https://support.safetica.com/en/knowledge-base/restriction-spreading)), **volume-aware escalation** ([Docs](https://support.safetica.com/en/knowledge-base/policies-dynamic-action)), RDP clipboard | No Linux or WSL client; `Block (with override)` unsupported on macOS and Print ([Docs](https://support.safetica.com/en/knowledge-base/safetica-11-block-with-override)) |
| **[Cyberhaven](https://www.cyberhaven.com/solutions/modernize-dlp)** | Cloud SaaS + lightweight sensor; Win, macOS, Linux | **Data Lineage** graph + Linea AI + regex/OCR ([How It Works](https://www.cyberhaven.com/product/how-data-lineage-works)) | Tracks origin across copy/rename/zip/AI; **inline kernel hooks** prevent USB race conditions ([Eng Blog](https://www.cyberhaven.com/engineering-blog/hybrid-endpoint-dlp-inline-out-of-band)); covers Cursor/Claude Code/MCP | Cloud-only; commercial enterprise pricing |
| **[Nightfall AI](https://help.nightfall.ai/data-exfiltration-prevention/exfiltration_endpoint/endpoint-exfiltration-prevention)** | Cloud SaaS + endpoint agent & MDM profiles; Win & macOS in endpoint docs | Fine-tuned ML, 22 doc classifiers, LLM prompt detectors, OCR | Git push, CLI/AI coding assistants, raw clipboard paste, floating justification panel with optional admin approval ([Docs](https://help.nightfall.ai/data-exfiltration-prevention/exfiltration_endpoint/policies/advanced_settings/automated_action/temporary-exception-requests-user-justification-and-override-workflow)) | Cloud-first; no Windows ARM; endpoint docs focus on Win/macOS |
| **[Strac](https://www.strac.io/endpoint-dlp)** | Cloud SaaS or customer-hosted AWS/Azure; Win, macOS, Linux | Contextual ML, 255 data elements (160 national IDs), OCR, lineage | 14 independently governed channels (incl. AirDrop/BT, typed text, GenAI, MCP), **inline redaction & tokenization/vaulting**, privacy-first (no keylogging) | Commercial cloud/customer-tenant SaaS |
| **[Teramind](https://www.teramind.co/solutions/legal-data-loss-prevention/)**, **[Forcepoint](https://www.forcepoint.com/product/dlp-data-loss-prevention)** & **[Symantec DLP](https://techdocs.broadcom.com/us/en/symantec-security-software/information-security/data-loss-prevention/16-1/about-discovering-and-preventing-data-loss-on-endpoints/guidelines-for-authoring-endpoint-policies.html)** | On-prem / hybrid (heavy server stacks) | EDM, IDM/fingerprinting, VML, Risk-Adaptive, live screen OCR (Teramind) | Deepest enterprise inspection + behavioral risk scoring + RDP takeover (Teramind) | Heavy infrastructure (Oracle/dedicated analytics servers); Symantec lacks Linux EDM/VML and several macOS channels ([Comparison](https://jazz.security/dlp-explained/dlp-basics/best-enterprise-dlp-software/)) |

---

## 4. Commercial Unified Endpoint Benchmarks (20–500 Seats)

| Platform | Approx. Pricing & Model | What Admins Love | Common 20–500 Seat Complaints |
| :--- | :--- | :--- | :--- |
| **[Microsoft Defender](https://www.microsoft.com/en-us/security/microsoft-defender-pricing)** + **[Purview DLP](https://learn.microsoft.com/en-us/purview/endpoint-dlp-learn-about)** | P1 ~$3/mo, P2 ~$5.20/mo ([O365HQ](https://o365hq.com/blog/defender-for-business-vs-defender-for-endpoint-plan-1-vs-plan-2-which-one-for-your-size)), Defender Suite $12/mo, M365 E5 $60/mo; Cloud-managed | Zero extra Windows agent, Automatic Attack Disruption, strong M365 economics | Brutal SKU sprawl (separate Server & E5/Purview licenses), confusing portals, **no Linux Purview DLP**, no ransomware rollback |
| **[CrowdStrike Falcon](https://www.crowdstrike.com/en-us/pricing/)** | Go $59.99/yr (≤100), Pro $99.99/yr, Enterprise $184.99/yr (+ paid Exposure & Data Security); 100% Cloud | Ultra-lightweight single sensor, top threat intel & OverWatch hunting | Aggressive module upsells push TCO far past $185/yr; no native Web Filtering or App Control; 100% cloud-dependent |
| **[SentinelOne](https://www.sentinelone.com/platform-packages/)** | Core $69.99/yr, Control $79.99/yr, Complete $179.99/yr, Commercial $229.99/yr ([UnderDefense](https://underdefense.com/blog/sentinelone-pricing-2026-packages-comparison/)); Cloud console | Autonomous offline AI, Storyline attack-chain UX, 1-click Windows VSS rollback ([FAQ](https://www.sentinelone.com/faq/)) | Heavier local CPU/RAM footprint, short 14-day retention on Complete, no native DLP/Web/App Control |
| **[Sophos Endpoint](https://www.sophos.com/en-us/products/endpoint-security/tech-specs)** | Quote-based (~$28–$85+/yr, [ZeroMetric](https://zerometric.net/review/sophos-endpoint/)); Cloud-managed | True all-in-one EPP (AV + Device + Web + App + basic DLP in base tiers), CryptoGuard remote rollback | Heavy CPU spikes (`SEDService.exe`), **Windows-only DLP** ([Docs](https://docs.sophos.com/central/customer/help/en-us/ManageYourProducts/EndpointProtection/datalossprevention/)), bolted-together console, separate Linux server SKU |
| **[Huntress Managed EDR](https://www.huntress.com/pricing-review)** | $8.99/endpoint/mo MSRP (incl. 24/7 SOC + Managed Defender); Cloud | Dead-simple flat pricing, human SOC triage, lightweight agent | Deliberately not a full EPP: no Device Control, Web Filtering, App Control, DLP, or self-service shell |

---

## 5. Strategic Takeaways & Feature Upgrades for Prahari

Prahari's planned architecture (single Rust agent + shared `prahari-classify` / `prahari-detect` crates + gRPC/mTLS + Postgres-first `EventStore` trait + Linux → macOS → Windows sensor rollout) aligns strongly with market gaps. Six high-leverage refinements to consider:

1. **Add GenAI, AI Coding Tools & `git push` to DLP Channels (P2):** Modern DLP leaders (Cyberhaven, Nightfall, Strac, Netwrix EPP) treat ChatGPT/Claude/Copilot uploads, Cursor/Claude Code prompts, MCP servers, and `git push` secret leaks as primary exfiltration channels. Prahari's browser extension + process/CLI telemetry can cover web GenAI and `git push` early.
2. **Add Infostealer File Access Authorization (FAA) to P1/P4:** Borrow [Santa's FAA](https://northpole.security/features/file-access-authorization) model—restrict which signed binaries can read `~/.ssh/*`, `~/.aws/*`, `.env`, browser cookie DBs, or password vaults, reusing Prahari's macOS ES and Linux fanotify/eBPF hooks.
3. **Bake Anti-False-Positive Mechanics into `prahari-classify`:** Pair regex + checksum validators (Luhn, Verhoeff/Aadhaar, PAN, secret prefixes) with **context-word proximity**, **volume-aware thresholds** (e.g., 1 card = notify, 10+ cards = block, like Safetica), and **lightweight clipboard/file lineage** (tracking whether pasted text came from a classified file).
4. **Design Around Real Linux & Inline-Hook Caveats:**
   - **Wayland** blocks focused-window paste inspection—plan a copy-time clipboard fallback (per Netwrix EPP's field findings).
   - **Snap/Flatpak** sandboxes can bypass naive file hooks.
   - Keep USB/file DLP on the synchronous `Verdict` path (50 ms budget) to prevent write-then-alert race conditions (per Cyberhaven's inline-hook architecture).
5. **Adopt Kolide/Fleet's "Honest Security" End-User UX:** Add a local **"My Device" transparency view** showing exactly what Prahari collects plus step-by-step posture remediation instructions so developers and 20–500 person teams trust the agent.
6. **Guard Against Scope Creep (Define a Sharp v1 Wedge):** Shipping **P0 (Fleet/mTLS) + P1 (Rust EDR/Sigma) + P2 (Cross-Platform DLP + USB Control)** already delivers a capability combination no other open-source project offers. Defer Web Filtering and Bandwidth Analytics behind P3/P4 unless needed for an immediate Vorix migration.

---

## 6. Recommendations on Open Decisions (`docs/DECISIONS.md`)

- **Phase Order (`F1` — P1 Visibility → P2 DLP → P3 Malware):** **Keep this order.** Malware scanning (ClamAV + YARA) is a crowded commodity; cross-platform self-hosted DLP + USB control is Prahari's sharpest differentiator. Consider pulling basic USB allow/block from P4 into P2 so USB device control and USB content DLP ship together.
- **License (`O2` — GPL via Vorix vs. Apache-2.0):** **Favor Apache-2.0 (or AGPLv3 server + Apache-2.0 agent) and clean-room reimplement the ClamAV sidecar** rather than porting GPL-2.0 Vorix code. A thin Rust `clamd` INSTREAM client is small, and avoiding GPL-2.0 lock-in preserves long-term licensing flexibility.
- **Desktop UI (`O1` — Tauri 2 + Leptos vs. Native):** **Start with a minimal native tray icon + web-rendered "My Device" / justification popout (or Tauri 2 + Leptos).** Maintaining SwiftUI + WinUI 3 + GTK4 alongside three OS sensor layers adds heavy maintenance overhead before P3.
- **Server Architecture (`F2`) & Multi-Tenancy (`O5`):** Keep the single `prahari-server` binary with Postgres and `tenant_id` in the schema from P0, deferring multi-tenant UI until P6.

---

## 7. Architecture Deep Dive: Rust vs. Go, Linux eBPF & NixOS Appliance

### A. Rust vs. Go Split (Revisiting `D2` & `D4`)

| Option | Pros | Trade-offs |
| :--- | :--- | :--- |
| **All-Rust** (`tokio` + `axum` + `tonic` + `sqlx`) | Zero FFI/bridge for shared `prahari-classify` and `prahari-detect` crates; single Cargo workspace; predictable tail latency on ingest | Slower compile/iteration loops on CRUD, RBAC, OIDC, webhooks, and enterprise integrations; smaller UI ecosystem if sticking with Leptos |
| **Rust Agent + Go Server** ([Elkeid](https://github.com/bytedance/Elkeid)-style split) | Fast server iteration (`net/http`, gRPC/Connect, OIDC, OSV/NVD/CEF/syslog, K8s/cloud APIs); trivial cross-compilation; keeps endpoint agent tiny and GC-free in Rust | Needs a clean bridge to share the Rust DLP/Sigma engines so rules never drift |

- **Zero-CGO Shared Engine Bridge:** If the server moves to Go, compile `prahari-classify` and `prahari-detect` to **WebAssembly** and run them inside the Go server via **[wazero](https://github.com/wazero/wazero)** (a zero-dependency, zero-CGO WebAssembly runtime in pure Go). This preserves one Rust source of truth for classifiers/detection and sandboxes hostile PDF/Office parsing on the server.
- **Console UI (`D4`):** Whether the server is Rust or Go, embedding a lightweight TypeScript UI (React/Vite or SvelteKit) into the single server binary gives faster iteration on SIEM timelines, filterable fleet tables, and DLP policy editors than Leptos WASM.

### B. Linux eBPF + Synchronous Enforcement Stack

Using **[Aya](https://github.com/aya-rs/aya)** for the Linux sensor keeps the entire eBPF pipeline in pure Rust (no `libbpf`, `bcc`, or C toolchain), with BTF/CO-RE and single static MUSL binaries (proven by [Kunai](https://github.com/kunai-project/kunai)).

- **Telemetry / EDR (async):** Aya eBPF tracepoints/kprobes (`sched_process_exec`, socket/DNS hooks, `openat`) for low-overhead process trees, network connections, and DNS visibility.
- **File DLP, Infostealer FAA & App Control (synchronous blocking):** Because standard eBPF tracepoints are observe-only, layer two enforcement mechanisms:
  - **`fanotify` (`FAN_OPEN_PERM` / `FAN_ACCESS_PERM`) as the universal baseline:** Works on stock Ubuntu, Debian, RHEL, and Arch kernels without custom boot flags, fitting the 50 ms `Verdict` budget for USB writes and sensitive-file reads.
  - **BPF-LSM as an optional fast path:** Like [Cilium Tetragon](https://tetragon.io/docs/overview/), attach to `lsm/bprm_check_security` and `lsm/file_open` for in-kernel blocking whenever `CONFIG_BPF_LSM=y` and `lsm=...,bpf` are enabled.
- **USB Device Control:** Pair udev/sysfs USB authorization ([USBGuard](https://github.com/USBGuard/usbguard)-style VID/PID/serial/class blocking) with `fanotify` content inspection on allowed mounts.

### C. NixOS as the Prahari Appliance Base (`prahari-appliance`)

Shipping a **NixOS-based turnkey security appliance** directly addresses the deployment friction that hurts [Wazuh](https://wazuh.com/) and [Elkeid](https://github.com/bytedance/Elkeid), while matching the drop-in virtual appliance experience of [Netwrix Endpoint Protector](https://www.endpointprotector.com/).

- **One Nix flake, every target format:** Build bare-metal ISO, Proxmox/KVM `qcow2`, VMware OVA, and cloud AMIs via native `nixos-rebuild build-image` or [nixos-generators](https://github.com/nix-community/nixos-generators)—plus layered OCI images for `docker compose` users from the exact same flake.
- **Hardened by default:** Read-only `/nix/store`, strict `systemd` sandboxing (`ProtectSystem=strict`, `DynamicUser`, `SystemCallFilter`), declarative `nftables` allowing only mTLS gRPC and HTTPS console ports, and LUKS + TPM2 disk encryption protecting the internal CA private key and DLP evidence vault.
- **Atomic upgrades & instant rollback:** Generational NixOS updates (or A/B `systemd-sysupdate`) enable clean boot-time rollback if a server or Postgres upgrade fails.
- **First-boot bootstrap UX:** Minimal console TUI showing appliance IP, TLS fingerprint, and one-time admin bootstrap token, with all runtime state isolated in `/var/lib/prahari`.
- **Endpoints remain native:** Endpoints install standard `.deb`, `.rpm`, `.pkg`, and `.msi` packages (plus an optional NixOS module for NixOS endpoints).

---

## 8. EPP, EDR & Open XDR Architecture

Design Prahari as a rock-solid **EDR + Endpoint DLP core** that is **XDR-ready from day one** without bloating v1 scope:

| Layer | Core Question | Capabilities | Prahari Target |
| :--- | :--- | :--- | :--- |
| **EPP** | *"Block known bad before it lands."* | Malware (`clamd` + `yara-x`), USB/Device Control, App Control, Endpoint DLP | P2–P4 |
| **EDR** | *"What happened on this host, how did it spread, and how do I stop it?"* | Process-tree lineage, file/network/DNS/auth telemetry, Sigma/IOC detection, timeline, isolate/kill/forensic bundle/live shell | P1 + P5 |
| **XDR** | *"How does this connect to identity, network, and cloud/SaaS—and how do I contain across all of them?"* | Cross-domain correlation (IdP + Firewall/NDR + Cloud/SaaS + Endpoint) into one incident graph + cross-domain response | XDR-ready OCSF schema in P0/P1; Adapters in P5/P6 |

### EDR Foundations (P1)
- **Deterministic Process Lineage (CPID):** Assign every process a unique, non-reusable ID (host ID + PID + start timestamp, aligned with [OCSF](https://github.com/ocsf/ocsf-schema) and [OCSF Common Process Identifier](https://github.com/orgs/ocsf/repositories)) so PID reuse never breaks process trees. Attach CPID to every file, DNS, socket, and DLP event.
- **Split Detection:** Fast stateless/short-window Sigma & IOC rules on the agent (offline-capable, instant alert/kill) plus stateful multi-event/multi-host correlation on the server.
- **Tamper-Resilient Local Ring Buffer:** SQLite WAL queue dropping low-severity telemetry first while never dropping alerts.
- **Response Primitives:** Host isolation (firewall allowlist to `prahari-server`), process kill, file quarantine, forensic bundle, and audited two-person-approved live shell.

### Lightweight Open XDR via Ingest Adapters (P5/P6)
Following [LimaCharlie's Adapter model](https://docs.limacharlie.io/1-getting-started/core-concepts/), normalize all events to **[OCSF](https://ocsf.io/)** in `prahari-event` so external logs share the exact same detection engine, incident grouper, and timeline UI:

- **High-signal Adapters:** Identity/IdP (Entra ID, Okta, Google Workspace, Authentik, Keycloak), Network/NDR/Firewalls (Syslog/CEF/JSON from OPNsense/pfSense, Suricata, Zeek, Tailscale/WireGuard), and Code/SaaS (GitHub/GitLab audit logs, AWS CloudTrail, M365/Google Drive).
- **Cross-Domain Correlations:**
  - *Identity + Endpoint:* Suspicious IdP login + new SSH key or reverse shell → 1 incident → isolate host + revoke SSO session.
  - *Network + Endpoint:* Suricata C2 alert on an internal IP → linked straight to the exact process tree, binary hash, and logged-in user on that host.
  - *SaaS + Endpoint DLP:* Bulk cloud download + USB copy or GenAI paste → single insider-risk incident.

