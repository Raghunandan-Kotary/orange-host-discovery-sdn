# Host Discovery Service using Mininet + Ryu

## 1) Problem Statement
Traditional networks are difficult to observe and manage dynamically. In SDN, a centralized controller can collect host-level information from data-plane events and maintain a live network view.

This project implements a **Host Discovery Service** in Ryu that detects and tracks hosts in a Mininet topology during runtime.

## 2) Objective
- Automatically detect host join/activity events
- Maintain a dynamic host database (no duplicates)
- Update host entries when IP/switch/port changes
- Handle `packet_in` events and LLDP filtering
- Install explicit OpenFlow forwarding rules
- Demonstrate switch-controller interaction through logs and flow table

## 3) Topology Explanation
Custom Mininet topology (`topo.py`):
- 1 switch: `s1`
- 3 hosts: `h1`, `h2`, `h3`
- Static IPs:
  - `h1`: `10.0.0.1/24`
  - `h2`: `10.0.0.2/24`
  - `h3`: `10.0.0.3/24`

Logical view:
- `h1 --- s1`
- `h2 --- s1`
- `h3 --- s1`

## 4) Host Discovery Logic
Controller (`controller.py`) listens to `EventOFPPacketIn`:
1. Receive packet from switch
2. Ignore LLDP packets
3. Parse Ethernet header
4. Parse IPv4 header (if present)
5. Extract source host metadata:
   - MAC
   - IP
   - switch datapath ID
   - ingress port
6. Update host database and print table on any change

## 5) Host Database Design
```python
host_db = {
    "mac_addr": {
        "ip": "10.0.0.x or N/A",
        "switch": "dpid",
        "port": 1,
        "first_seen": "YYYY-mm-dd HH:MM:SS",
        "last_seen": "YYYY-mm-dd HH:MM:SS"
    }
}
```

Update behavior:
- New MAC -> insert new host record
- Existing MAC with changed IP/switch/port -> update record
- Existing MAC with same details -> refresh `last_seen`

## 6) Controller Logic (Step-by-Step)
1. On switch connect, install table-miss flow (priority `0`)
2. On `packet_in`:
   - log packet source/destination
   - discover/update host
   - print formatted host table when DB changes
3. Perform simple L2 learning (`mac_to_port`)
4. Install explicit unicast flows (priority `10`) when destination is known
5. Send packet out (`OFPPacketOut`)

## 7) Commands Used
Run inside Ubuntu VM/WSL:

```bash
sudo mn -c
ryu-manager controller.py
sudo mn --custom topo.py --topo mytopo --controller remote
```

Mininet CLI test commands:

```bash
pingall
h1 ping -c 3 h2
h2 ping -c 3 h3
iperf h1 h2
```

Flow dump:

```bash
sudo ovs-ofctl dump-flows s1
```

Regression validation:

```bash
sudo ovs-ofctl del-flows s1
sudo mn -c
ryu-manager controller.py
sudo mn --custom topo.py --topo mytopo --controller remote
pingall
```

## 8) Test Cases and Expected Output
- **Test 1 (`pingall`)**: All hosts reachable and discovered in host DB
- **Test 2 (`h1 ping h2`)**: First host discovery packet logs visible
- **Test 3 (`h2 ping h3`)**: Database updates and refreshed `last_seen`
- **Test 4 (`iperf h1 h2`)**: Traffic generation and forwarding confirmed
- **Test 5 (`dump-flows`)**: Explicit flow entries visible on `s1`

## 9) Output Artifacts
- `controller.py` -> Ryu app for discovery + flow install
- `topo.py` -> custom topology
- `report.md` -> assignment report
- `logs/` -> environment and execution log notes
- `screenshots/` -> add command screenshots as proof

## 10) References
- [Ryu SDN Framework Documentation](https://ryu.readthedocs.io/)
- [Mininet Walkthrough](http://mininet.org/walkthrough/)
- [Open vSwitch Documentation](https://docs.openvswitch.org/)
