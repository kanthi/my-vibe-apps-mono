# Security audit: Cloudflare R2 ISO upload (2026-11-23)

## Scope

A read-only review of the plan to publish the Tanix ISO to Cloudflare R2:

- `.github/workflows/build-iso.yml`
- `docs/building.md`, section "Automatic builds"
- `.gitignore`, `.env.example`, and the git history of `apps/tanix`

No Cloudflare account was logged into or changed. The workflow has never run, and it stays inert while Tanix lives in the incubator repo. So every finding below is about what will happen once the repo is extracted and the setup steps in `docs/building.md` are followed.

**Nothing else is on Cloudflare.** `kanthi.in` uses GoDaddy name servers (`ns35/ns36.domaincontrol.com`), and both the apex and `www` point straight to GitHub Pages. No Workers or Pages project, `wrangler` config or Cloudflare login exists in `~/Workspace/Repos`. A live, read-only audit of dashboard settings (SSL/TLS, HSTS, WAF, DNS, token scope) needs a named zone and `npx wrangler login` or a Cloudflare connector first.

## Summary

| # | Severity | Finding |
|---|----------|---------|
| 1 | Medium | Actions are pinned by movable tags in the job that holds the R2 write key |
| 2 | Medium | The docs don't say how narrow the R2 token must be |
| 3 | Medium | Any writer can run the workflow from any branch with the R2 secrets |
| 4 | Medium | The checksum sits next to the ISO and can't detect tampering |
| 5 | Low | No `permissions:` block, so `GITHUB_TOKEN` gets the repo default |
| 6 | Low | A public `r2.dev` bucket has no rate limits or abuse controls |
| 7 | Low | Two runs at once can leave the ISO and checksum mismatched |
| 8 | Info | Upload checksums are turned off |

What is already right:
- No secrets in the files or the git history.
- The secrets are exposed only in the upload step's `env`.
- `.gitignore` ignores `.env*`.
- There is no `pull_request` or `pull_request_target` trigger, so forks never get the secrets.
- `flake.lock` pins nixpkgs to one commit.

## Findings

### 1. Medium: actions pinned by movable tags in the job that holds the R2 write key

**Evidence.** `build-iso.yml` uses `actions/checkout@v4` and `cachix/install-nix-action@v31`. `install-nix-action` also installs whatever Nix version it defaults to that day. These steps run in the same job as the R2 upload, and before it.

**Why it matters.** A tag can be moved to other code, as happened in the tj-actions/changed-files compromise in 2025. An action can't read the upload step's `env` directly. But a compromised action that runs earlier can change the runner: for example, swap the `aws` binary, or put a hook in `PATH`. The upload step would then hand it the R2 key, or upload an ISO it has changed.

**Fix.**
- Pin each action to a full commit SHA, with the tag in a comment: `actions/checkout@<sha> # v4.x.y`.
- Pin Nix with `install_url` (or the action's version input).
- Add `.github/dependabot.yml` with `package-ecosystem: github-actions` so the pins get updated by reviewed PRs.

### 2. Medium: the docs don't say how narrow the R2 token must be

**Evidence.** `docs/building.md` step 2 only says "create an API token with write access to that bucket".

**Why it matters.** Cloudflare's R2 token page offers broader options first: *Admin Read & Write* covers every bucket in the account and can create and delete buckets. A token created in a hurry is likely to be that broad. If it leaks from CI, everything in R2 is exposed.

**Fix.** Change step 2 to say exactly what to choose:
- **R2 → Manage API tokens → Create API token**
- Permission: **Object Read & Write**
- **Apply to specific buckets only**, naming only the Tanix bucket
- Optionally a TTL, and IP filtering left off (GitHub runner IPs vary)

Don't use an account-wide Cloudflare API token, or one from the user's main profile. Rotate the key if a workflow run or the repo is ever suspected of a compromise.

### 3. Medium: any writer can run the workflow from any branch with the R2 secrets

**Evidence.** The triggers are `workflow_dispatch` and `push: tags: v*`. The secrets are planned as repository secrets (`docs/building.md` step 3).

**Why it matters.** Anyone with write access can push a branch that edits the workflow, then dispatch it or push a `v*` tag. That run reads the repository secrets and can publish any file as "latest". With a single maintainer this risk is small. It grows with any collaborator or any leaked GitHub token that can push.

**Fix.**
- Create a GitHub **Environment** (for example `r2-release`), put the three R2 secrets in it instead of the repository, and add `environment: r2-release` to the `iso` job.
- Limit the environment's deployment refs to tags matching `v*` (and `main` if dispatch should stay).
- Optionally require a reviewer.
- Add a tag ruleset so only the maintainer can create `v*` tags.

### 4. Medium: the checksum sits next to the ISO and can't detect tampering

**Evidence.** The same run, with the same key, uploads `tanix-latest-aarch64.iso` and `tanix-latest-aarch64.iso.sha256` to the same bucket. Each run overwrites both, so no earlier copy survives to compare against.

**Why it matters.** The `.sha256` only catches a broken download. Anyone who can write one file (a leaked R2 key, or findings 1 or 3) can replace both. People who install an OS from this ISO have nothing they can trust to check it against.

**Fix.** Use any one of these:
- (a) **GitHub artifact attestation.** Add `permissions: id-token: write, attestations: write` and `actions/attest-build-provenance` on the ISO. Users run `gh attestation verify tanix-latest-aarch64.iso --repo <owner>/tanix`. This proves which repo, commit and workflow built it.
- (b) **Signature.** Sign it with minisign or cosign, using a key that is not in R2 and not in the same secret set, and publish the public key in the README.
- (c) **Published hash.** At least, also publish the hash where the R2 key can't reach, such as the job summary or a GitHub release note, together with the commit SHA.

### 5. Low: no `permissions:` block, so `GITHUB_TOKEN` gets the repo default

**Evidence.** `build-iso.yml` has no `permissions:` key.

**Why it matters.** The job gets the repo or org default. That is read-only for new repos, but it can be write-all if the default was changed, or if the extracted repo carries older settings. Nothing in the job needs to write to GitHub, so a compromised step would get write rights it never needs.

**Fix.** Add this at the top level:

```yaml
permissions:
  contents: read
```

Add `id-token: write` and `attestations: write` only if 4a is adopted.

### 6. Low: a public `r2.dev` bucket has no rate limits or abuse controls

**Evidence.** `docs/building.md` step 2 says "turn on public access for it". In practice that means the `r2.dev` development URL.

**Why it matters.**
- Cloudflare describes `r2.dev` as meant for development: it is rate-limited, and caching, WAF and rate-limit rules can't be put in front of it.
- Downloads cost nothing in egress, but every GET is a billable Class B operation once past the free monthly amount. A script hammering a 3 GB file costs operations, not bandwidth.
- Anything else ever put in the bucket is public too.

Public read access itself is fine, since the ISO is meant to be public.

**Fix.**
- Keep the bucket only for the ISO and its checksum, and give the token write access to this bucket alone (see finding 2).
- Set a billing notification in Cloudflare.
- If downloads grow, serve it from a custom domain on a Cloudflare zone, which allows caching and rate-limit rules, and turn `r2.dev` off. This needs a domain whose DNS is on Cloudflare. `kanthi.in` currently isn't.

### 7. Low: two runs at once can leave the ISO and checksum mismatched

**Evidence.** There is no `concurrency:` key. A tag push and a manual dispatch can overlap, and each uploads the ISO and then the `.sha256`.

**Why it matters.** The ISO from one run can end up next to the checksum from the other. That looks exactly like tampering to anyone who checks.

**Fix.**

```yaml
concurrency:
  group: publish-iso
  cancel-in-progress: false
```

### 8. Info: upload checksums are turned off

**Evidence.** `AWS_REQUEST_CHECKSUM_CALCULATION: when_required` and `AWS_RESPONSE_CHECKSUM_VALIDATION: when_required`. The comment says R2 rejected the newer default checksums.

**Why it matters.** Without them, a corrupted 3 GB upload isn't caught by the server. This is about reliability, not an attack. Whether R2 now accepts the CLI's default CRC checksums was not checked.

**Fix.**
- On the first real run, try without these two variables.
- If R2 still rejects the upload, keep them, and add a step afterwards that downloads the object's `ETag`/size with `aws s3api head-object` and compares the size with the local file.

## Suggested order

1. On extraction: findings 5, 7 and 1, all edits to the workflow file.
2. When creating the token and secrets: findings 2 and 3, which are setup choices plus a doc update.
3. Before announcing the download: finding 4.
4. Finding 6, once there are real users.
