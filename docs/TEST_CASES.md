# Test Cases

## Test Case 1: Initial discovery of active hosts

Objective:
Verify that the controller detects new hosts, stores their details, and installs explicit forwarding rules.

Steps:
1. Start the POX controller.
2. Start Mininet using the custom topology.
3. Run `h1 ping -c 3 h2`.
4. Run `iperf h1 h2`.
5. Dump the switch flows with `sh ./scripts/dump_flows.sh`.

Expected result:
- `h1` and `h2` appear in the host database.
- Ping succeeds with low latency.
- iperf shows end-to-end throughput.
- Flow table contains entries that map the learned destination MACs to output ports.

## Test Case 2: Host database update when a new host starts sending traffic

Objective:
Verify that a previously idle host is discovered dynamically and added to the host database.

Steps:
1. Keep the same Mininet session running.
2. Run `h3 ping -c 3 h1`.
3. Run `iperf h3 h1`.
4. Dump the switch flows again.

Expected result:
- Controller logs `HOST_JOIN` for `h3`.
- Host database snapshot grows from 2 hosts to 3 hosts.
- Additional forwarding flows appear for traffic involving `h3`.
- Connectivity remains correct for all active hosts.

## Basic regression check

After `h3` is discovered, run:

```bash
h1 ping -c 2 h2
h2 ping -c 2 h3
```

Expected result:
- Previously working paths still succeed.
- No host entries disappear from the controller snapshot.
