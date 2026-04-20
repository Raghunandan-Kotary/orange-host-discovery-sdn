#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

sudo -E mn \
  --custom "${REPO_ROOT}/topology/host_discovery_topo.py" \
  --topo hostdiscovery \
  --controller remote,ip=127.0.0.1,port=6633 \
  --switch ovsk,protocols=OpenFlow10 \
  --link tc \
  --mac
