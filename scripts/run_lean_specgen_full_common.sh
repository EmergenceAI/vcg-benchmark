#!/usr/bin/env bash
set -euo pipefail

export LEAN_COMMON_METRICS_ONLY=1
exec "$(dirname "$0")/run_lean_specgen_comparison.sh" \
  6073 \
  20260728 \
  lean-specgen-full-common-6073
