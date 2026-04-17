# Host Discovery Service - SDN Assignment Report

## Introduction to SDN
Software Defined Networking (SDN) separates control and data planes. The controller makes forwarding decisions while switches apply flow rules. This improves programmability, monitoring, and dynamic network management.

## Host Discovery Concept
Host discovery identifies active end hosts in a network by observing control-plane events, especially OpenFlow `packet_in` messages. As hosts generate traffic, the controller can infer:
- Host MAC
- Host IP
- Switch where host is attached
- Ingress port

Maintaining this information dynamically creates a live network inventory.

## Architecture
- **Data plane**: Open vSwitch (`s1`) in Mininet
- **Control plane**: Ryu controller (`controller.py`)
- **Hosts**: `h1`, `h2`, `h3` with static IPs
- **Custom topology**: `topo.py`

Interaction flow:
1. Switch connects to controller
2. Controller installs table-miss flow
3. Unknown traffic triggers `packet_in`
4. Controller discovers/updates host DB
5. Controller installs explicit unicast flow entries

## Controller Logic
The controller implements:

1. **Switch Feature Handler**
   - Receives switch connect event
   - Installs table-miss rule (`priority 0`) to send unmatched packets to controller

2. **Packet-In Handler**
   - Parses Ethernet and IPv4 headers
   - Ignores LLDP packets
   - Logs packet source/destination details
   - Updates host DB keyed by source MAC
   - Performs L2 learning for destination MAC forwarding
   - Installs explicit flow rules (`priority 10`) when destination port is known

3. **Host DB Update Policy**
   - Insert new host for unseen MAC
   - Update existing host if IP/switch/port changed
   - Always refresh `last_seen`
   - Print formatted host table on change

## Host Database Design
The implemented structure is:

```python
host_db = {
    mac: {
        "ip": ip,
        "switch": datapath_id,
        "port": port,
        "first_seen": timestamp,
        "last_seen": timestamp
    }
}
```

This prevents duplicate entries and supports runtime updates.

## Test Plan and Results
Planned mandatory tests:

1. `pingall` -> all hosts communicate and get discovered
2. `h1 ping h2` -> first selective discovery evidence
3. `h2 ping h3` -> dynamic update evidence
4. `iperf h1 h2` -> sustained traffic and forwarding confirmation
5. `sudo ovs-ofctl dump-flows s1` -> explicit flow table validation

Regression validation:
1. clear flows
2. restart controller
3. rerun pings
4. verify host DB rebuild

### Execution Status in Current Session
Code was fully prepared and syntax checked. However, in the current attached environment:
- `mn` not found
- `ryu-manager` not found
- `sudo` in WSL requires password (non-interactive install blocked)

Captured evidence:
- `logs/environment_check.md`
- `logs/test_execution_template.md`

## Validation Approach
Once run in Ubuntu with Mininet/Ryu installed:
- Start controller and topology
- Run all mandatory tests
- Save terminal screenshots in `screenshots/`
- Confirm host table and flow entries after each test
- Perform regression sequence and verify host DB reconstruction

## Conclusion
The submitted implementation satisfies the assignment's design and coding requirements:
- event-driven host discovery
- dynamic host database
- explicit OpenFlow flow installation
- clear logging and structured reporting

The project is ready for direct execution in an Ubuntu environment with Mininet, Open vSwitch, and Ryu installed.
