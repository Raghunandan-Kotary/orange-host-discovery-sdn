#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
POX_HOME="${POX_HOME:-$HOME/pox}"

if [[ ! -f "${POX_HOME}/pox.py" ]]; then
  echo "POX was not found at ${POX_HOME}."
  echo "Clone it first, for example: git clone https://github.com/noxrepo/pox.git \"${POX_HOME}\""
  exit 1
fi

export PYTHONPATH="${REPO_ROOT}/controller:${PYTHONPATH:-}"

python3 "${POX_HOME}/pox.py" log.level --INFO host_discovery_pox
