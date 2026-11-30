# Prahari

> Sanskrit / Hindi for *sentinel*.

One agent, one console: endpoint protection, data loss prevention, device and app control, posture and response for Windows, macOS and Linux. Self-hostable, written in Rust.

**Status:** wip (planning; no code yet)

## Docs

| Doc | What it covers |
|---|---|
| [docs/PRODUCT.md](docs/PRODUCT.md) | Problem, personas, modules, DLP design, principles, success criteria |
| [docs/FEATURES.md](docs/FEATURES.md) | Feature list by console section (based on the Vorix head-office console, extended) |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Agent, sensors per OS, server, storage, wire protocol, repo layout, security of the product |
| [docs/ROADMAP.md](docs/ROADMAP.md) | Phases P0–P6 with a "done when" for each |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Settled decisions, flip-able defaults, open questions |

## Stack (planned)

- Agent: Rust (tokio), aya eBPF on Linux, Swift system extension on macOS, ETW / WFP on Windows
- Server: Rust (axum + tonic + sqlx), Postgres
- Console: Leptos
- Malware engine: ClamAV clamd sidecar + yara-x
- Wire: protobuf over gRPC with mTLS

## History

Prahari began as a Rust port of Vorix Endpoint Standalone (a Windows ClamAV front end). That plan is now the malware module (roadmap P3) of this wider platform.
