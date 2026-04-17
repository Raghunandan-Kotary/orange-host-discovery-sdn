"""
Custom Mininet topology for Host Discovery Service assignment.

Topology:
    h1 --- s1
    h2 --- s1
    h3 --- s1
"""

from mininet.topo import Topo


class MyTopo(Topo):
    """One-switch, three-host custom topology with static host IPs."""

    def build(self):
        s1 = self.addSwitch("s1")

        h1 = self.addHost("h1", ip="10.0.0.1/24")
        h2 = self.addHost("h2", ip="10.0.0.2/24")
        h3 = self.addHost("h3", ip="10.0.0.3/24")

        self.addLink(h1, s1)
        self.addLink(h2, s1)
        self.addLink(h3, s1)


topos = {"mytopo": (lambda: MyTopo())}
