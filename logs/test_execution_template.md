# Test Execution Template

Use this checklist to document final execution in Ubuntu:

- [ ] `sudo mn -c`
- [ ] `ryu-manager controller.py` started successfully
- [ ] `sudo mn --custom topo.py --topo mytopo --controller remote`
- [ ] `pingall` passed
- [ ] `h1 ping -c 3 h2` passed
- [ ] `h2 ping -c 3 h3` passed
- [ ] `iperf h1 h2` ran successfully
- [ ] `sudo ovs-ofctl dump-flows s1` captured
- [ ] regression (`del-flows`, restart, pingall) validated

## Sample Host DB output (expected format)

MAC               | IP              | SWITCH   | PORT | FIRST_SEEN          | LAST_SEEN
------------------+-----------------+----------+------+---------------------+---------------------
00:00:00:00:00:01 | 10.0.0.1        | 1        | 1    | 2026-04-17 17:30:15 | 2026-04-17 17:30:27
00:00:00:00:00:02 | 10.0.0.2        | 1        | 2    | 2026-04-17 17:30:16 | 2026-04-17 17:30:28
00:00:00:00:00:03 | 10.0.0.3        | 1        | 3    | 2026-04-17 17:30:17 | 2026-04-17 17:30:29
