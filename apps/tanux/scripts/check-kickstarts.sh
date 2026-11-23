#!/usr/bin/env bash
# Validate every Tanux Kickstart (desktop and server ISO) and check DNF5
# package resolution. Run on macOS. Optional args: an ISO name, edition IDs or
# iso/edition (e.g. server, kde, server/minimal).
set -euo pipefail

cd "$(dirname "$0")/.."
APP="$PWD"
MACHINE="${TANUX_BUILDER:-tanux-builder}"

./scripts/build-rpms.sh >/dev/null

if [ -f /etc/fedora-release ] && command -v ksvalidator >/dev/null 2>&1; then
  python3 scripts/check_kickstarts.py "$@"
else
  orb -m "$MACHINE" bash -lc "cd '$APP' && python3 scripts/check_kickstarts.py $*"
fi
