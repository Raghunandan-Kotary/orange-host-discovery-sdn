#!/usr/bin/env bash
set -euo pipefail

sudo ovs-ofctl -O OpenFlow10 dump-flows s1
