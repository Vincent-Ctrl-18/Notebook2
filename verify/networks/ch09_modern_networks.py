"""Verify the hand calculations and forwarding traces in network chapter 9."""

from dataclasses import dataclass, field
from fractions import Fraction
from ipaddress import IPv4Address, IPv4Network
from itertools import product


def components(name):
    return tuple(part for part in name.split("/") if part)


@dataclass
class ContentRouter:
    fib: dict[str, int]
    content_store: set[str] = field(default_factory=set)
    pending: dict[str, set[int]] = field(default_factory=dict)

    def interest(self, name, incoming):
        if name in self.content_store:
            return "cached", (incoming,)
        if name in self.pending:
            self.pending[name].add(incoming)
            return "aggregated", ()
        path = components(name)
        matching = {}
        for prefix, port in self.fib.items():
            prefix_parts = components(prefix)
            if path[:len(prefix_parts)] == prefix_parts:
                matching[len(prefix_parts)] = port
        if not matching:
            return "discarded", ()
        self.pending[name] = {incoming}
        return "forwarded", (matching[max(matching)],)

    def data(self, name):
        incoming = self.pending.pop(name, None)
        if incoming is None:
            return "discarded", ()
        self.content_store.add(name)
        return "returned", tuple(sorted(incoming))


def match_flow(packet, rules):
    """Match the independent classroom rules in their given order."""
    for conditions, action in rules:
        for name, expected in conditions.items():
            actual = packet.get(name)
            if isinstance(expected, IPv4Network):
                if actual is None or IPv4Address(actual) not in expected:
                    break
            elif actual != expected:
                break
        else:
            return action
    return None


def distance(target, identifier):
    return int(target, 2) ^ int(identifier, 2)


def remaining_bandwidth(capacities, background):
    residuals = tuple(capacity - load for capacity, load in zip(capacities, background))
    return residuals, min(capacities), min(residuals)


def check_named_data_forwarding():
    # Example 9.3 and Q3–Q4: note the name component boundary.
    router = ContentRouter({"/course": 8, "/course/net": 7})
    name = "/course/net/x"
    assert router.interest(name, 1) == ("forwarded", (7,))
    assert router.pending[name] == {1}
    assert router.interest(name, 2) == ("aggregated", ())
    assert router.pending[name] == {1, 2}
    assert router.data(name) == ("returned", (1, 2))
    assert router.pending == {}
    assert router.interest(name, 1) == ("cached", (1,))

    # Prefix sharing permits a common outgoing interface but no aggregation.
    node = ContentRouter(router.fib)
    x, y = "/course/net/x", "/course/net/y"
    assert node.interest(x, 1) == node.interest(y, 2) == ("forwarded", (7,))
    assert node.pending == {x: {1}, y: {2}}
    assert node.data(y) == ("returned", (2,)) and node.pending == {x: {1}}
    assert node.data(x) == ("returned", (1,)) and not node.pending

    # Q15: the second request arrives while pending, after caching, or after eviction.
    for phase, count, result in [("pending", 1, "aggregated"), ("stored", 1, "cached"),
                                 ("evicted", 2, "forwarded")]:
        node = ContentRouter({"/course/net": 7})
        sent = int(node.interest(name, 1)[0] == "forwarded")
        if phase != "pending":
            node.data(name)
        if phase == "evicted":
            node.content_store.remove(name)
        action, _ = node.interest(name, 2)
        assert action == result and sent + int(action == "forwarded") == count

    router = ContentRouter({"/class": 5, "/class/net": 6})
    name = "/class/networks/p1"
    assert router.interest(name, 2) == ("forwarded", (5,))
    assert router.interest(name, 3) == ("aggregated", ())
    assert router.data(name) == ("returned", (2, 3))
    assert router.data("/class/not-requested") == ("discarded", ())
    assert router.interest("/outside/p1", 2) == ("discarded", ())


def check_openflow():
    # Example 9.4, Q6 and the independent examples from slides 51–52.
    source_prefix = IPv4Network("10.3.0.0/16")
    destination_prefix = IPv4Network("10.2.0.0/16")
    path_rules = {
        "s3": [({"ip_src": source_prefix, "ip_dst": destination_prefix}, 3)],
        "s1": [({"ingress": 1, "ip_src": source_prefix, "ip_dst": destination_prefix}, 4)],
        "s2": [
            ({"ingress": 2, "ip_dst": "10.2.0.3"}, 3),
            ({"ingress": 2, "ip_dst": "10.2.0.4"}, 4),
        ],
    }
    links = {("s3", 3): ("s1", 1), ("s1", 4): ("s2", 2)}
    for source, destination in product((5, 6), (3, 4)):
        node, incoming = "s3", {5: 2, 6: 1}[source]
        trace = []
        for _ in range(3):
            packet = {
                "ingress": incoming,
                "ip_src": f"10.3.0.{source}",
                "ip_dst": f"10.2.0.{destination}",
            }
            outgoing = match_flow(packet, path_rules[node])
            trace.append((node, incoming, outgoing))
            if (node, outgoing) in links:
                node, incoming = links[node, outgoing]

        ingress = 2 if source == 5 else 1
        assert trace == [("s3", ingress, 3), ("s1", 1, 4), ("s2", 2, destination)]
    assert match_flow({"ingress": 1, "ip_dst": "10.2.0.3"}, path_rules["s2"]) is None
    assert match_flow({"ip_dst": "51.6.0.8"}, [({"ip_dst": "51.6.0.8"}, 6)]) == 6
    assert match_flow({"tcp_dport": 22}, [({"tcp_dport": 22}, "drop")]) == "drop"
    assert match_flow(
        {"mac_dst": "22:A7:23:11:E1:02"}, [({"mac_dst": "22:A7:23:11:E1:02"}, 3)]
    ) == 3

    matched = [size for ingress, size in [(2, 100), (2, 200), (1, 300)]
               if match_flow({"ingress": ingress, "ip_dst": "10.2.0.4"}, path_rules["s2"]) == 4]
    assert (len(matched), sum(matched)) == (2, 300)


def check_distance_and_measurement():
    # Timeliness, video-buffer occupancy and systematic sampling.
    for delays, mean, latest, on_time in [([1, 1, 1, 9], 3, 9, 3), ([4] * 4, 4, 4, 4)]:
        assert sum(delays) / len(delays) == mean and max(delays) == latest
        assert sum(delay <= 5 for delay in delays) == on_time
    duration, rate, throughput = 4, 3, 2
    download = duration * rate / throughput
    assert download == 6
    assert [(max(0, download - b), max(0, b - download) + duration)
            for b in (2, 8)] == [(4, 4), (0, 6)]
    sizes = [100, 100, 100, 100, 1000] * 6
    for sample, ratio, mean in [(sizes, Fraction(1, 5), 280), (sizes[4::5], 1, 1000),
                                (sizes[0::5], 0, 100)]:
        assert Fraction(sample.count(1000), len(sample)) == ratio
        assert sum(sample) / len(sample) == mean
    assert list(range(1, len(sizes) + 1, 5)) == [1, 6, 11, 16, 21, 26]

    for lead, expected in [(6, (115, 15, 15)), (10, (111, 11, 19))]:
        received = 121 - lead
        assert (received, received - 100, 130 - received) == expected
        assert (received - 100) + (130 - received) == 30

    # Examples 9.6–9.7 and Q9, Q11–Q12.
    peers = ("1000", "1011", "0110")
    assert [distance("1010", peer) for peer in peers] == [2, 1, 12]
    assert min(peers, key=lambda peer: distance("1010", peer)) == "1011"
    peers = ("0100", "0111", "0001")
    scored = [distance("0101", peer) for peer in peers]
    assert scored == sorted(scored) == [1, 2, 4]
    # For nonzero distance, bit length minus one is the distance bucket.
    assert [value.bit_length() - 1 for value in scored] == [0, 1, 2]

    assert remaining_bandwidth((100, 40, 80), (30, 5, 60)) == ((70, 35, 20), 40, 20)
    sample = [sequence for sequence in range(1, 31) if sequence % 5 == 0]
    assert sample == [5, 10, 15, 20, 25, 30]
    assert Fraction(len(sample), 30) == Fraction(1, 5)
    assert remaining_bandwidth((60, 100), (10, 62)) == ((50, 38), 60, 38)


if __name__ == "__main__":
    check_named_data_forwarding()
    check_openflow()
    check_distance_and_measurement()
    print("NET-09 verified: NDN, OpenFlow, XOR distances, link capacity, and sampling")
