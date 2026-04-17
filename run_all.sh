#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="$PROJECT_DIR/logs"
mkdir -p "$LOG_DIR"

exec > >(tee "$LOG_DIR/run_all.log") 2>&1

echo "[INFO] Starting Host Discovery Service end-to-end run"
echo "[INFO] Project: $PROJECT_DIR"

# Install dependencies (Ubuntu)
sudo apt-get update
sudo apt-get install -y mininet openvswitch-switch python3-pip
python3 -m pip install --upgrade pip
python3 -m pip install ryu

# Cleanup Mininet state
sudo mn -c

# Start Ryu controller in background
pushd "$PROJECT_DIR" >/dev/null
ryu-manager controller.py > "$LOG_DIR/controller.log" 2>&1 &
RYU_PID=$!
echo "[INFO] Ryu started, pid=$RYU_PID"
sleep 5

# Launch topology and run mandatory tests
sudo mn --custom topo.py --topo mytopo --controller remote <<'EOF' | tee "$LOG_DIR/mininet_tests.log"
pingall
h1 ping -c 3 h2
h2 ping -c 3 h3
iperf h1 h2
exit
EOF

# Dump flow table
sudo ovs-ofctl dump-flows s1 | tee "$LOG_DIR/flows.log"

# Regression validation
sudo ovs-ofctl del-flows s1 || true
sudo mn -c
sudo mn --custom topo.py --topo mytopo --controller remote <<'EOF' | tee "$LOG_DIR/regression.log"
pingall
exit
EOF

# Stop controller
kill "$RYU_PID" || true
popd >/dev/null

echo "[INFO] Completed. Collect screenshots into screenshots/ folder."
