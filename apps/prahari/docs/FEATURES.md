# Prahari: feature list

Built from the Vorix Endpoint head-office console (screenshot, 2026-11-23) and extended to the full Prahari scope. Legend:

- **V**: exists in the Vorix console today; Prahari must match or beat it
- **N**: new in Prahari
- Phase: when it lands (see `ROADMAP.md`)

The console sidebar keeps Vorix's flat, task-named sections and adds Prahari's new ones.

## Console navigation

```text
OVERVIEW
  Dashboard                        N
ENDPOINTS
  Device fleet                     V
  Revoked systems                  V
  Device hardening                 V   (posture & compliance)
  Vulnerabilities                  N
DETECTION & RESPONSE
  Security alerts                  V   (→ alerts + incidents)
  Telemetry search / timeline      N
  Response actions                 N
MALWARE
  Scan activity                    V
  Quarantine                       V
DATA PROTECTION
  DLP incidents                    N
  DLP policies                     N
  Data discovery                   N
CONTROL
  USB policies                     V   (→ device control)
  Application control              N
  Web filtering · Beta             V
  Bandwidth & web analytics        V
GOVERNANCE
  Audit trail                      V
  Reports                          N
  Users & roles                    N
  Configuration & license          V
```

## 1. Device fleet (V, P0)

**Header cards** (all V):
- Enrolled devices: count of active registrations
- Online now: seen in the last N minutes (Vorix: 3)
- Scans with detections: among the latest N jobs
- Pending scans: queued or dispatched

Prahari adds (N): open incidents, devices with failing posture, agents out of date.

**Banners** (V): deployment notices (e.g. "Pilot deployment …"), patch alert strip ("Windows patch alerts: 0 PCs with missing security updates · 0 PCs awaiting a current successful check"). Prahari generalises the patch strip to all OSes (P4).

**Agent downloads** (V): per-OS download buttons (Vorix: Windows, Linux). Prahari: Windows, macOS, Linux packages, each with enrollment pre-filled (P0 → P6 for signed installers).

**Create enrollment token** (V, P0): limited-use, expiring, scoped to a group; shows a one-line install command.

**Tabs** (V): Active systems / Revoked systems.

**Fleet table columns** (V, Prahari equivalents):

| Column | Vorix shows | Prahari |
|---|---|---|
| Device | Hostname, IP (or "not reported"), OS + build, unresolved detections badge | + logged-in user, group, tags, OS icon |
| Status | Protection verified / unverified, online / offline | + agent health, module states, last policy applied |
| Protection & policies | Defender active, full-scan drives, USB storage state (e.g. awaiting confirmation), USB groups, missing security updates | + DLP policy, app control mode, posture score, encryption, firewall |
| Engine / signatures | ClamAV version / signature version / date | + YARA pack version, Sigma pack version |
| Last seen | Timestamp | + relative time, uplink lag |
| Actions | Agent version, console URL, pick drive, **Queue scan** | + isolate, collect bundle, run script, revoke, open timeline |

Also: search, filters (OS, status, group, posture, has alerts), bulk actions, CSV export, Refresh, Sign out (V).

## 2. Revoked systems (V, P0)

- Revoke an agent: its certificate goes on the CRL, the stream is closed, re-enrollment needs a new token
- List of revoked devices with who revoked, when and why; restore (re-issue) path
- Prahari: uninstall token per device; revoked agents can be told to self-uninstall (P5)

## 3. Security alerts (V → extended, P1)

- Vorix: ClamAV detections, Defender events, unresolved detections
- Prahari: one alert queue for every module (malware, detection rules, DLP, device control, posture, FIM)
- Severity, status (new / investigating / resolved / false positive), assignee, comments
- Grouping into **incidents** by endpoint, user and time window (N)
- Alert → endpoint timeline pivot (N)
- Notifications: email, Slack, webhook (N, P5)

## 4. Scan activity (V, P3)

- Job list: who queued it, target device, drives / paths, scan type (quick, full, custom), status (queued, dispatched, running, done, failed), files scanned, detections, duration
- Queue scan from the fleet table or in bulk for a group
- Schedules per group (weekly full, daily quick, downloads watch)
- Signature update history per device

## 5. Quarantine (V, P3)

- Fleet-wide quarantine: original path, device, detection name, SHA-256, time, state (quarantined / unresolved / restored / deleted)
- Vorix rule kept: detections move to protected quarantine; failures stay **unresolved** and visible
- Restore (never overwrite, never auto-exclude), delete permanently (confirmation), download sample (evidence role only), submit hash to allow list

## 6. USB policies (V → device control, P4)

- Vorix: USB storage state per device, USB groups, awaiting confirmation / check
- Prahari:
  - Policy per group: allow, read-only, block, audit only
  - Rules by device class, vendor id, product id, serial number
  - Approved device list (company-issued sticks)
  - User request flow: "Request access to this device" → admin approves for N hours
  - DLP on copy to allowed USB (content inspected, not just the device)
  - Device connect / disconnect history per endpoint

## 7. Web filtering · Beta (V, P4)

- Category and domain block / allow lists per group
- DNS-level filtering in the agent (all OSes), browser extension for path-level rules
- Safe search enforcement, block newly registered domains, threat-intel domain lists
- Block page that explains the rule and offers an exception request
- Prahari: DLP upload inspection lives in the same browser extension

## 8. Bandwidth & web analytics (V, P4)

- Per device and per user: bytes in / out, top domains, top apps by traffic
- Time-of-day charts, top talkers across the fleet
- Unusual upload volume as a DLP / exfiltration signal (N)
- Privacy controls: domains only, no full URLs, by default

## 9. Device hardening (V → posture & compliance, P4)

- Checks: disk encryption (BitLocker / FileVault / LUKS), firewall on, screen lock, auto-updates, missing security updates, SIP / Gatekeeper / Secure Boot, local admin count, Defender / XProtect state, remote access services
- CIS-style benchmark packs per OS
- Score per device and per group, trends over time
- Remediation hints; optional one-click fixes for safe items (enable firewall) (P5)

## 10. Audit trail (V, P0)

- Every admin action: sign-in, token created, policy change (with diff), scan queued, restore / delete, revoke, response action, settings change
- Who, when, from where (IP, user agent), before / after
- Append-only, tamper-evident (hash chain) (N, P5); export to syslog / SIEM

## 11. Configuration & license (V, P0 → P6)

- Server settings: console URL, retention, SMTP, integrations, signing keys, CA
- Agent settings defaults per group
- License / plan page: seat count, modules enabled, expiry (even if self-hosted and free, the page shows what is on)
- Backup and restore of server configuration

## New in Prahari (not in the Vorix console)

| Feature | Phase |
|---|---|
| Dashboard: risk overview, open incidents, posture trend, DLP trend, agents online | P1 |
| Endpoint timeline and telemetry search (process, file, network, DNS, login) | P1 |
| Detection rules: Sigma + IOC lists, enable / tune / suppress per group | P1 |
| DLP policies (classifiers × channels × actions) and DLP incidents with redacted evidence | P2 |
| Data discovery: where sensitive files sit across the fleet | P2 |
| End-user justification and exception requests | P2 |
| YARA rule packs | P3 |
| Application control (audit → enforce) | P4 |
| Vulnerabilities from software inventory (OSV / NVD) | P4 |
| File integrity monitoring | P4 |
| Response: isolate host, kill process, collect bundle, run signed script, two-person approval | P5 |
| Users & roles (RBAC), passkeys, OIDC | P5 |
| Reports (scheduled PDF / CSV) and integrations (Slack, webhooks, syslog / CEF) | P5 |
| Signed agent auto-update with staged rollouts | P6 |
| macOS agent (Vorix console only had Windows and Linux downloads) | P0 |

## End-user features (on the endpoint)

- Tray / menu-bar icon: protection status, last scan, open alerts
- Notifications for blocks with the reason and a "request exception" button
- Local scan of a file or folder (context menu)
- Local quarantine view (restore needs admin)
- CLI: `prahari status`, `prahari scan`, `prahari logs`, `prahari diag`
