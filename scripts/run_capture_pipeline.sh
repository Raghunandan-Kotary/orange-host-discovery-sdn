#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ARTIFACT_DIR="${REPO_ROOT}/docs/artifacts"

mkdir -p "${ARTIFACT_DIR}"
rm -f "${ARTIFACT_DIR}"/*.txt "${ARTIFACT_DIR}"/*.log

POX_HOME="${POX_HOME:-/home/mukul/pox}" bash "${REPO_ROOT}/scripts/run_pox.sh" >"${ARTIFACT_DIR}/pox_full.log" 2>&1 &
POX_PID=$!

cleanup() {
  kill "${POX_PID}" >/dev/null 2>&1 || true
  wait "${POX_PID}" 2>/dev/null || true
}
trap cleanup EXIT

sleep 8
python3 "${REPO_ROOT}/scripts/automate_demo.py"

grep -E "Host Discovery Service started|Switch connected" "${ARTIFACT_DIR}/pox_full.log" >"${ARTIFACT_DIR}/01_pox_controller_start.txt"
grep -E "\\[HOST_JOIN\\].*00:00:00:00:00:03|HOST DATABASE SNAPSHOT" "${ARTIFACT_DIR}/pox_full.log" >"${ARTIFACT_DIR}/06_h3_host_join_log.txt"
grep -A 4 "HOST DATABASE SNAPSHOT" "${ARTIFACT_DIR}/pox_full.log" | tail -n 5 >"${ARTIFACT_DIR}/07_host_database_snapshot.txt"

python3 "${REPO_ROOT}/scripts/render_artifacts.py"
