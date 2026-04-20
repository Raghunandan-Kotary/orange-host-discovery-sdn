# Host Discovery Service using Mininet and POX

Student details:
- Name: Raghunandan Kotary
- SRN: PES1UG24AM391

## Problem statement

Implement the **Orange problem** assigned topic: **Host Discovery Service**.

The controller must:
- Automatically detect and maintain a list of hosts in the SDN network
- Detect host join events
- Maintain a host database
- Display host details
- Update the database dynamically

The project also follows the common SDN assignment requirements from the course guidelines:
- Mininet topology with an OpenFlow controller
- Explicit match-action flow rules
- PacketIn handling in the controller logic
- At least two test scenarios
- Proof of execution using screenshots/logs

## Design overview

This solution uses:
- **Mininet** for topology emulation
- **POX** as the OpenFlow controller
- **OpenFlow 1.0** for flow installation

Topology:

```mermaid
graph TD
    C["POX Controller"] --> S["Open vSwitch s1"]
    H1["h1\n10.0.0.1"] --> S
    H2["h2\n10.0.0.2"] --> S
    H3["h3\n10.0.0.3"] --> S
```

Why this topology:
- A single-switch topology keeps the demo simple and easy to explain in viva.
- Three hosts make it easy to show both initial discovery and dynamic host database updates.
- The switch starts with no forwarding knowledge, so PacketIn events and explicit flow installation are visible during the demo.

## How the controller works

The POX controller in [controller/host_discovery_pox.py](controller/host_discovery_pox.py) performs four main tasks:

1. Learns the source MAC and ingress port from each PacketIn event.
2. Updates the host database with switch ID, port, MAC address, IP address, protocol type, timestamps, and packet count.
3. Logs host join events and prints periodic host database snapshots.
4. Installs explicit flow rules when the destination host has already been learned on the switch.

The reusable host tracking logic lives in [controller/host_state.py](controller/host_state.py), which also has unit tests in [tests/test_host_state.py](tests/test_host_state.py).

## Repository structure

```text
orange-host-discovery-sdn/
├── controller/
│   ├── host_discovery_pox.py
│   └── host_state.py
├── docs/
│   ├── artifacts/
│   ├── DEMO_RUNBOOK.md
│   ├── TEST_CASES.md
│   └── screenshots/
├── scripts/
│   ├── automate_demo.py
│   ├── dump_flows.sh
│   ├── render_artifacts.py
│   ├── run_capture_pipeline.sh
│   ├── run_mininet.sh
│   └── run_pox.sh
├── tests/
│   └── test_host_state.py
└── topology/
    └── host_discovery_topo.py
```

## Setup and execution

### Prerequisites

Install these in Ubuntu/WSL:
- Mininet
- Open vSwitch
- POX controller
- `iperf`
- `python3`

Suggested setup commands:

```bash
sudo apt update
sudo apt install -y mininet openvswitch-switch iperf wireshark
git clone https://github.com/noxrepo/pox.git ~/pox
```

### Run the project

Terminal 1:

```bash
cd ~/orange-host-discovery-sdn
chmod +x scripts/*.sh
./scripts/run_pox.sh
```

Terminal 2:

```bash
cd ~/orange-host-discovery-sdn
sudo mn -c
./scripts/run_mininet.sh
```

## Test scenarios

### Scenario 1: Initial host discovery

```bash
net
h1 ping -c 3 h2
iperf h1 h2
sh ./scripts/dump_flows.sh
```

Expected output:
- `h1` and `h2` are discovered and logged.
- Ping succeeds.
- iperf succeeds.
- Flow table shows explicit forwarding rules installed by the controller.

### Scenario 2: Dynamic host database update

```bash
h3 ping -c 3 h1
iperf h3 h1
sh ./scripts/dump_flows.sh
```

Expected output:
- `h3` is discovered when it starts sending traffic.
- The host database snapshot updates from 2 hosts to 3 hosts.
- Additional flows appear for `h3` traffic.

## Proof of execution

The final screenshots should be stored in [docs/screenshots](docs/screenshots) using the checklist in [docs/screenshots/README.md](docs/screenshots/README.md).

Required evidence:
- Controller startup
- Mininet topology
- Ping result
- iperf result
- Flow table after initial discovery
- Host join log for `h3`
- Host database snapshot
- Flow table after the dynamic update

The PNG files in `docs/screenshots/` were rendered directly from the real controller logs, Mininet outputs, ping results, iperf results, and `ovs-ofctl` flow dumps collected during the automated demo run.

## Validation

The host database logic includes small regression-style checks that can be run locally:

```bash
python3 -m unittest discover -s tests
```

For the full Mininet demo flow, follow [docs/DEMO_RUNBOOK.md](docs/DEMO_RUNBOOK.md) and [docs/TEST_CASES.md](docs/TEST_CASES.md).

To generate the complete evidence set automatically after the environment is ready:

```bash
POX_HOME=/home/mukul/pox sudo -E bash scripts/run_capture_pipeline.sh
```

## References

1. Mininet Walkthrough: http://mininet.org/walkthrough
2. POX Controller Documentation and source: https://github.com/noxrepo/pox
3. Open vSwitch `ovs-ofctl` manual: https://man7.org/linux/man-pages/man8/ovs-ofctl.8.html
4. SDN Mininet - Orange Student Guidelines (course PDF provided by the user)
