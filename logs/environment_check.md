# Environment Check Log

Date: 2026-04-17
Workspace: `C:/Users/HP/OneDrive/Desktop/Host-Discovery-Service`

## Commands executed

1. `python --version` -> `Python 3.10.6`
2. `ryu-manager --version` -> command not found in host shell
3. `mn --version` -> command not found in host shell
4. `wsl -e bash -lc "python3 --version"` -> `Python 3.12.3`
5. `wsl -e bash -lc "which mn && mn --version"` -> exit code 1 (mininet absent)
6. `wsl -e bash -lc "which ryu-manager && ryu-manager --version"` -> exit code 1 (ryu absent)
7. `wsl -e bash -lc "sudo -n true"` -> password required

## Observation

Full Mininet+Ryu execution in this session was blocked by missing packages and non-interactive sudo password requirement.
Use `run_all.sh` inside a sudo-enabled Ubuntu session to execute all mandatory tests and generate logs.
