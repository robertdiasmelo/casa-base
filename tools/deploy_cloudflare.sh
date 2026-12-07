#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
npx --yes wrangler@latest pages deploy site \
  --project-name=casa-base \
  --branch=main \
  --commit-dirty=true
