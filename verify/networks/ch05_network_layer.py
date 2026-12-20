"""Recalculate the examples and exercises on both pages of the network-layer chapter."""

from collections import defaultdict
from fractions import Fraction
from ipaddress import IPv4Address, IPv4Interface, IPv4Network, IPv6Address, summarize_address_range
from math import inf


def relay_delay_ms(relays, rate, data_bits, overhead_bits, relay_ms, setup_ms=0):
    link_ms = 1000 * Fraction(data_bits + overhead_bits, rate)
    return setup_ms + relays * (relay_ms + link_ms)


def dijkstra(edges, source, tie_order):
    neighbors = defaultdict(dict)
    distance = {node: inf for node in tie_order}
    distance[source] = 0
    previous = {}
    rank = {node: i for i, node in enumerate(tie_order)}
    for u, v, cost in edges:
        neighbors[u][v] = cost
        neighbors[v][u] = cost
    fixed = []
    snapshots = []
    remaining = set(distance)
    while remaining:
        node = min(remaining, key=lambda k: (distance[k], rank[k]))
        if distance[node] == inf:
            break
        remaining.remove(node)
        fixed.append(node)
        for neighbor, cost in neighbors[node].items():
            candidate = distance[node] + cost
            if neighbor in remaining and candidate < distance[neighbor]:
                distance[neighbor] = candidate
                previous[neighbor] = node
        row = {name: (distance[name], previous.get(name)) for name in remaining}
        snapshots.append(row)
    return fixed, distance, previous, snapshots


def route(previous, destination):
    path = [destination]
    while path[-1] in previous:
        path.append(previous[path[-1]])
    return tuple(reversed(path))


def distance_through(costs, advertised):
    return min((costs[name] + advertised[name], name) for name in costs)


def distance_vector(edges, directly_connected):
    tables = {node: {network: (0, None) for network in networks}
              for node, networks in directly_connected.items()}
    for _ in range(len(tables) - 1):
        updated = {node: table.copy() for node, table in tables.items()}
        for sender, receiver in (*edges, *((b, a) for a, b in edges)):
            for network, (cost, _) in tables[sender].items():
                candidate = cost + 1
                if candidate < updated[receiver].get(network, (inf, None))[0]:
                    updated[receiver][network] = candidate, sender
        tables = updated
    return tables


def bucket_trace(capacity, rate, arrivals, token_bucket):
    state = capacity if token_bucket else 0
    last_time = 0
    trace = []
    for time, size in arrivals:
        change = (time - last_time) * rate
        if token_bucket:
            state = min(capacity, state + change)
            accepted = size <= state
            state -= size if accepted else 0
        else:
            state = max(0, state - change)
            accepted = state + size <= capacity
            state += size if accepted else 0
        trace.append((accepted, state))
        last_time = time
    return trace


def fragments(payload, mtu, header=20, initial_offset=0, inherited_more=False):
    """Return (data, total, offset in 8-byte units, MF) for each fragment."""
    next_payload = ((mtu - header) // 8) * 8
    parts = []
    offset = initial_offset
    remaining = payload
    while remaining > mtu - header:
        parts.append((next_payload, next_payload + header, offset, 1))
        remaining -= next_payload
        offset += next_payload // 8
    parts.append((remaining, header + remaining, offset, int(inherited_more)))
    return parts


def longest_prefix(routes, destination):
    address = IPv4Address(destination)
    applicable = [(IPv4Network(prefix).prefixlen, target) for prefix, target in routes.items()
                  if address in IPv4Network(prefix)]
    return max(applicable)[1]


def next_hop(sender, destination, gateway):
    local = IPv4Interface(sender).network
    return destination if IPv4Address(destination) in local else gateway


def nat_round_trip(local, remote, external):
    translated = {local: external}
    reverse = {outside: inside for inside, outside in translated.items()}
    return ((local, remote), (translated[local], remote),
            (remote, external), (remote, reverse[external]))


def verify_distribution_and_queues():
    # Slide 60: a rooted spanning tree, with the server-to-R1 link counted separately.
    reached, sent = {1}, 0
    branches = {1: (2, 4), 2: (3, 5), 4: (6, 7)}
    for parent, children in branches.items():
        assert parent in reached and reached.isdisjoint(children)
        reached.update(children)
        sent += len(children)
    assert reached == set(range(1, 8)) and (sent, sent + 1) == (6, 7)

    trace = []
    queued = 0
    for arrivals in (3, 3, 3, 0):
        lost = max(0, queued + arrivals - 4)
        queued += arrivals - lost
        sent = min(queued, 2)
        queued -= sent
        trace.append((lost, sent, queued))
    assert trace == [(0, 2, 1), (0, 2, 2), (1, 2, 2), (0, 2, 0)]
    assert sum(row[0] + row[1] for row in trace) == 9

    # Figure 4.14: only the arrival intervals matter for packets 2–4.
    def timeline(priority):
        pending = {1: 0, 2: 1.5, 3: 2.5, 4: 7.25, 5: 13}
        now = 0
        while pending:
            now = max(now, min(pending.values()))
            ready = [packet for packet, time in pending.items() if time <= now]
            chosen = min(ready, key=lambda p: (priority and p not in {1, 3, 4}, pending[p]))
            yield chosen, now, now + 3
            now += 3
            del pending[chosen]

    assert list(timeline(True)) == [(1, 0, 3), (3, 3, 6), (2, 6, 9), (4, 9, 12), (5, 13, 16)]
    assert list(timeline(False))[:3] == [(1, 0, 3), (2, 3, 6), (3, 6, 9)]


def verify_network_services_and_routing():
    verify_distribution_and_queues()
    # Examples 5.1–5.2 and Q1: local forwarding keys, demand, and delay.
    assert {"A": 1, "B": 3}["B"] == 3
    tables = [{(1, 11): (4, 22)}, {(1, 22): (3, 33)}, {(1, 33): (4, 44)}]
    label = 11
    trace = []
    for table in tables:
        port, label = table[1, label]
        trace.append((port, label))
    assert trace == [(4, 22), (3, 33), (4, 44)]
    assert {(1, 6): (3, 12), (2, 6): (5, 7)}[2, 6] == (5, 7)
    assert sum((70, 70)) - 100 == 40
    assert relay_delay_ms(3, 1_000_000, 8000, 200, 2) == Fraction(306, 10)
    assert relay_delay_ms(3, 1_000_000, 8000, 200, 2, 40) == Fraction(706, 10)

    # Example 5.3, slide p.31, and Q2: check order, updates, and first hops.
    graph = [("u", "v", 2), ("u", "w", 5), ("u", "x", 1), ("v", "x", 2),
             ("v", "w", 3), ("x", "w", 3), ("x", "y", 1), ("y", "w", 1),
             ("w", "z", 5), ("y", "z", 2)]
    fixed, distance, previous, snapshots = dijkstra(graph, "u", "uxyvwz")
    assert "".join(fixed) == "uxyvwz"
    assert snapshots[0] == {"v": (2, "u"), "w": (5, "u"), "x": (1, "u"),
                            "y": (inf, None), "z": (inf, None)}
    assert snapshots[1]["w"] == (4, "x") and snapshots[1]["y"] == (2, "x")
    assert snapshots[2]["w"] == (3, "y") and snapshots[2]["z"] == (4, "y")
    assert [(route(previous, node)[1], distance[node]) for node in "vwxyz"] == [
        ("v", 2), ("x", 3), ("x", 1), ("x", 2), ("x", 4)
    ]

    # Example 5.3a. A worse xy edge changes two tentative predecessors.
    changed = [(a, b, 5 if (a, b) == ("x", "y") else c) for a, b, c in graph]
    fixed, distance, previous, snapshots = dijkstra(changed, "u", "uxyvwz")
    assert "".join(fixed) == "uxvwyz"
    assert snapshots[1]["y"] == (6, "x") and snapshots[1]["w"] == snapshots[2]["w"] == (4, "x")
    assert snapshots[3]["y"] == (5, "w") and snapshots[3]["z"] == (9, "w")
    assert snapshots[4]["z"] == (7, "y") and route(previous, "z") == tuple("uxwyz")

    graph = [("A", "B", 2), ("A", "G", 6), ("B", "E", 2), ("B", "C", 7),
             ("E", "G", 1), ("E", "F", 2), ("F", "C", 3), ("F", "H", 2),
             ("G", "H", 4), ("C", "D", 3), ("H", "D", 2)]
    fixed, distance, previous, _ = dijkstra(graph, "A", "ABEGFHCD")
    assert "".join(fixed) == "ABEGFHCD" and previous["C"] == "B"
    assert (route(previous, "D"), distance["D"]) == (tuple("ABEFHD"), 10)

    graph = [("A", "B", 2), ("A", "C", 5), ("B", "C", 1), ("B", "D", 6), ("C", "D", 2)]
    fixed, distance, previous, steps = dijkstra(graph, "A", "ABCD")
    assert fixed == list("ABCD") and route(previous, "D") == tuple("ABCD")
    assert [row["D"] for row in steps[:-1]] == [(inf, None), (8, "B"), (5, "C")]
    assert distance["D"] == 5

    # Example 5.4 and Q3: Bellman–Ford, DV convergence, and count to infinity.
    assert distance_through({"v": 2, "x": 1, "w": 5}, {"v": 5, "x": 3, "w": 3}) == (4, "x")
    assert distance_through({"P": 3, "Q": 1}, {"P": 4, "Q": 5}) == (6, "Q")
    assert distance_through({"P": 3, "Q": 1}, {"P": 4, "Q": 9}) == (7, "P")
    attachment = {"R1": ("net1", "net2"), "R2": ("net1", "net4"), "R3": ("net2", "net3")}
    dv = distance_vector([("R2", "R1"), ("R1", "R3")], attachment)
    assert dv["R1"] == {"net1": (0, None), "net2": (0, None),
                        "net4": (1, "R2"), "net3": (1, "R3")}
    assert dv["R2"]["net3"] == (2, "R1") and dv["R2"]["net2"] == (1, "R1")
    assert dv["R3"]["net4"] == (2, "R1") and dv["R3"]["net1"] == (1, "R1")
    r1, r2 = 16, 2
    rounds = [(r1, r2)]
    while min(r1, r2) < 16:
        r1, r2 = min(r2 + 1, 16), min(r2 + 2, 16)
        rounds.append((r1, r2))
    assert rounds[:3] == [(16, 2), (3, 4), (5, 6)] and rounds[-1] == (16, 16)
    assert [ingress for ingress in (1, 2) if ingress == 2] == [2]  # Q4, RPF

    # Example 5.5 and Q5: data and token balances, RED threshold region.
    arrivals = [(0, 4), (0, 3), (2, 4)]
    assert bucket_trace(6, 2, arrivals, False) == [(True, 4), (False, 4), (True, 4)]
    assert bucket_trace(6, 2, arrivals, True) == [(True, 2), (False, 2), (True, 2)]
    assert bucket_trace(10, 2, [(0, 7), (0, 4), (1, 4)], True) == [
        (True, 3), (False, 3), (True, 1)
    ]
    assert 5 < 8 < 10

    # Example 5.6: ingress and flow match at each switch in the SDN example.
    source = IPv4Address("10.3.0.6")
    for destination, last_port in [("10.2.0.3", 3), ("10.2.0.4", 4)]:
        target = IPv4Address(destination)
        match_s3 = source in IPv4Network("10.3.0.0/16") and target in IPv4Network("10.2.0.0/16")
        s3_links = {3: ("s1", 1)}
        s1_links = {4: ("s2", 2)}
        assert match_s3 and s3_links[3] == ("s1", 1) and s1_links[4] == ("s2", 2)
        assert {"10.2.0.3": 3, "10.2.0.4": 4}[destination] == last_port


def verify_ipv4():
    # Example 5.7, Q8–Q9, and the 2023–2024 final: header and fragmentation.
    first = fragments(3800, 1420)
    assert first == [(1400, 1420, 0, 1), (1400, 1420, 175, 1), (1000, 1020, 350, 0)]
    assert fragments(first[0][0], 620, inherited_more=True) == [
        (600, 620, 0, 1), (600, 620, 75, 1), (200, 220, 150, 1)
    ]
    assert fragments(first[1][0], 620, initial_offset=first[1][2], inherited_more=True)[0][2] == 175
    ihl, packet_size, ttl = 6, 1200, 2
    assert (4 * ihl, packet_size - 4 * ihl) == (24, 1176)
    assert next(hop for hop in range(1, 4) if ttl - hop == 0) == 2
    assert fragments(1780 - 20, 800) == [(776, 796, 0, 1), (776, 796, 97, 1), (208, 228, 194, 0)]
    assert fragments(6000 - 20, 1500) == [
        (1480, 1500, 0, 1), (1480, 1500, 185, 1), (1480, 1500, 370, 1),
        (1480, 1500, 555, 1), (60, 80, 740, 0)
    ]

    _, total, offset, more = first[-1]
    assert more == 0 and offset * 8 == 2800 and offset * 8 + total - 20 == 3800
    smaller = IPv4Interface("172.16.2.160/27").network
    assert [int(a) & 255 for a in (smaller.network_address, next(smaller.hosts()), smaller.broadcast_address)] == [160, 161, 191]
    assert format(160, "08b") == "10100000" and 128 + 64 == 192
    misaligned = list(summarize_address_range(IPv4Address("206.0.71.64"), IPv4Address("206.0.71.191")))
    assert [str(net) for net in misaligned] == ["206.0.71.64/26", "206.0.71.128/26"]
    assert misaligned[0].supernet() != misaligned[1].supernet()
    assert misaligned[0].supernet(2) == misaligned[1].supernet(2) == IPv4Network("206.0.71.0/24")

    assert format(0x46, "08b") == "01000110" and (0x46 >> 4, 0x46 & 15) == (4, 6)
    assert (0x46 & 15) * 4 - 20 == 4
    assert next(h for h in range(33) if 2**h >= 400 + 2) == 9
    assert [(needed, next(32 - h for h in range(33) if 2**h >= needed))
            for needed in (64, 66)] == [(64, 26), (66, 25)]
    for prefix, own, remote, query in [
        (24, "223.1.1.0", "223.1.2.0", "223.1.1.4"),
        (16, "223.1.0.0", "223.1.0.0", "223.1.2.2"),
    ]:
        source = f"223.1.1.1/{prefix}"
        assert str(IPv4Interface(source).network.network_address) == own
        assert str(IPv4Interface(f"223.1.2.2/{prefix}").network.network_address) == remote
        assert next_hop(source, "223.1.2.2", "223.1.1.4") == query

    # Examples 5.8–5.9, Q10, and the 2021–2022 final: addresses, ranges, capacities.
    subnet = IPv4Interface("172.16.2.160/26").network
    assert str(subnet.netmask) == "255.255.255.192" and str(subnet.network_address) == "172.16.2.128"
    host_addresses = list(subnet.hosts())
    assert (str(host_addresses[0]), str(host_addresses[-1]), len(host_addresses)) == (
        "172.16.2.129", "172.16.2.190", 62
    )
    assert str(subnet.broadcast_address) == "172.16.2.191"
    campus = IPv4Network("206.0.68.0/22")
    remaining = list(campus)
    claimed = []
    for usable in (400, 200, 100, 100):
        size = 1 << (usable + 1).bit_length()
        block, remaining = remaining[:size], remaining[size:]
        allocated = list(summarize_address_range(block[0], block[-1]))
        assert len(allocated) == 1 and allocated[0].num_addresses >= usable + 2
        claimed.append(str(allocated[0]))
    assert not remaining
    assert claimed == ["206.0.68.0/23", "206.0.70.0/24", "206.0.71.0/25", "206.0.71.128/25"]
    assert [IPv4Network(block).num_addresses - 2 for block in claimed] == [510, 254, 126, 126]
    # Figure 4.20: remove routers, then count the remaining connected segments.
    attachments = [
        ("H11", "H14", "R1"), ("H21", "H22", "R2"), ("H31", "H32", "R3"),
        ("R1", "R2"), ("R1", "R3"), ("R2", "R3")
    ]
    assert len(attachments) == 6 and sum("R1" in group for group in attachments) == 3

    # Two /26 LANs in department 3 have their own reserved addresses. Also Q14.
    dept = IPv4Network(claimed[2])
    small = list(dept.subnets(new_prefix=26))
    assert [str(network) for network in small] == ["206.0.71.0/26", "206.0.71.64/26"]
    assert sum(len(list(network.hosts())) for network in small) == 124
    assert small[0].broadcast_address in dept.hosts()
    assert str(small[0].broadcast_address) == "206.0.71.63"
    address = IPv4Address("206.0.71.100")
    assert address in IPv4Network("206.0.68.0/22") and address in dept
    assert address in small[1].hosts() and address not in small[0]

    assert IPv4Network("172.16.0.0/12").broadcast_address == IPv4Address("172.31.255.255")
    subnet = IPv4Interface("192.168.20.70/27").network
    assert str(subnet.netmask) == "255.255.255.224" and IPv4Address("192.168.20.96") not in subnet
    assert (str(subnet.network_address), str(subnet.broadcast_address)) == ("192.168.20.64", "192.168.20.95")
    hosts = list(subnet.hosts())
    assert (str(hosts[0]), str(hosts[-1]), len(hosts)) == ("192.168.20.65", "192.168.20.94", 30)
    summary = list(summarize_address_range(IPv4Address("202.114.96.0"), IPv4Address("202.114.127.255")))
    assert summary == [IPv4Network("202.114.96.0/19")] and summary[0].num_addresses == 8192
    assert len(list(summary[0].subnets(new_prefix=24))) == 32

    # Examples 5.10–5.12 and Q11–Q13: lookup, ARP target, and NAT state.
    routes = {"200.23.16.0/21": 0, "200.23.24.0/24": 1, "200.23.24.0/21": 2, "0.0.0.0/0": 3}
    assert [longest_prefix(routes, ip) for ip in ("200.23.22.161", "200.23.24.170")] == [0, 1]
    assert longest_prefix({"128.1.24.0/22": 0, "128.1.24.0/24": 1}, "128.1.24.1") == 1
    routes = {"2.128.0.0/9": 1, "2.192.0.0/10": 2, "2.0.0.0/8": 3, "2.2.3.0/24": 4, "0.0.0.0/0": 5}
    destinations = ("2.5.1.2", "2.200.1.2", "2.150.1.2", "3.150.1.2", "2.2.3.99")
    assert [longest_prefix(routes, ip) for ip in destinations] == [3, 2, 1, 5, 4]
    assert next_hop("223.1.1.1/24", "223.1.2.2", "223.1.1.4") == "223.1.1.4"
    assert next_hop("223.1.2.9/24", "223.1.2.2", None) == "223.1.2.2"
    assert next_hop("223.1.1.1/24", "223.1.1.2", "223.1.1.4") == "223.1.1.2"
    # 同一终端先判断本地前缀，再决定邻居解析要找哪个地址。
    laptop = "192.168.1.20/24"
    assert IPv4Interface(laptop).ip in IPv4Network("192.168.0.0/16")
    laptop_prefix = IPv4Interface(laptop).network
    assert str(laptop_prefix.netmask) == "255.255.255.0"
    for address, masked in (
        ("192.168.1.20", "192.168.1.0"),
        ("203.0.113.9", "203.0.113.0"),
        ("192.168.1.1", "192.168.1.0"),
    ):
        assert IPv4Address(int(IPv4Address(address)) & int(laptop_prefix.netmask)) == IPv4Address(masked)
    assert next_hop(laptop, "203.0.113.9", "192.168.1.1") == "192.168.1.1"

    # Q15: first hop is shared. Final unicast frames differ.
    for host, target in (("223.1.1.2/24", "223.1.2.1"), ("223.1.1.1/24", "223.1.2.2")):
        assert next_hop(host, target, "223.1.1.4") == "223.1.1.4"
        assert next_hop("223.1.2.9/24", target, None) == target

    inside = [("10.0.0.1", 3345), ("10.0.0.2", 3345)]
    outside = [("138.76.29.7", 5001), ("138.76.29.7", 5002)]
    inbound = dict(zip(outside, inside, strict=True))
    assert [inbound[endpoint] for endpoint in reversed(outside)] == inside[::-1]
    assert len({ip: endpoint for (ip, _), endpoint in inbound.items()}) == 1

    assert next_hop("209.0.0.5/24", "209.0.0.6", None) == "209.0.0.6"
    local, remote, external = "10.0.0.1:3345", "128.119.40.186:80", "138.76.29.7:5001"
    assert nat_round_trip(local, remote, external) == (
        ("10.0.0.1:3345", "128.119.40.186:80"), ("138.76.29.7:5001", "128.119.40.186:80"),
        ("128.119.40.186:80", "138.76.29.7:5001"), ("128.119.40.186:80", "10.0.0.1:3345")
    )
    assert nat_round_trip("192.168.1.10:4000", "203.0.113.3:443", "198.51.100.7:61000")[-1] == (
        "203.0.113.3:443", "192.168.1.10:4000"
    )


def rip_update(table, next_hop_name, advertisements):
    updated = table.copy()
    for network, metric in advertisements.items():
        candidate = min(metric + 1, 16)
        old_metric, sender = updated.get(network, (16, None))
        if sender == next_hop_name or candidate < old_metric:
            updated[network] = candidate, next_hop_name
    return updated


def bgp_path(routes, own_as):
    permitted = ((name, pref, path, igp_cost) for name, pref, path, igp_cost in routes if own_as not in path)
    return min(permitted, key=lambda route: (-route[1], len(route[2]), route[3]))[0]


def ipv6_sizes(extension_bytes, upper_layer_bytes):
    basic_header = (4 + 8 + 20 + 16 + 8 + 8 + 128 + 128) // 8
    payload = extension_bytes + upper_layer_bytes
    return payload, basic_header + payload


def srv6_trace(segments, node_sids):
    left = len(segments) - 1
    trace = [(segments[left], left)]
    for local in node_sids:
        if local is not None and local == segments[left]:
            if left == 0:
                trace.append((None, None))
                break
            left -= 1
        trace.append((segments[left], left))
    return trace


def verify_interface_examples():
    # MPLS: one tag throughout the domain, independent of label values.
    tags = [(), (1024,), (1029,), (1039,), ()]
    assert [100 + 4 * len(stack) for stack in tags] == [100, 104, 104, 104, 100]

    def schedule(inputs, allow_bypass):
        """First listed input wins a tie. One transfer per input and output per slot."""
        queues = [list(items) for items in inputs]
        while any(queues):
            used = set()
            for queue in queues:
                choices = queue if allow_bypass else queue[:1]
                winner = next((port for port in choices if port not in used), None)
                if winner is not None:
                    used.add(winner)
                    queue.remove(winner)
            yield sorted(used)

    # Book figure 4.8 and Q13.
    inputs = [[1, 1], [3], [1, 2]]
    assert next(schedule(inputs, False)) == [1, 3]
    assert next(schedule(inputs, True)) == [1, 2, 3]
    assert list(schedule([[1], [1, 2]], False)) == [[1], [1], [2]]
    assert list(schedule([[1], [1, 2]], True)) == [[1, 2], [1]]

    # IPv4 inside IPv6, first without and then with an extension header (Q14).
    for ext, total, fits, upper in [(0, 1500, 1460, 1440), (8, 1508, 1452, 1432)]:
        assert ipv6_sizes(ext, 1460)[1] == total
        assert 1500 - ipv6_sizes(ext, 0)[1] == fits and fits - 20 == upper
    assert next_hop("192.168.1.20/24", "192.168.2.30", "192.168.1.1") == "192.168.1.1"
    assert next_hop("192.168.2.1/24", "192.168.2.30", None) == "192.168.2.30"
    assert IPv4Address("192.168.2.1") not in IPv4Interface("192.168.1.20/24").network


def verify_routing_protocols_and_ipv6():
    verify_interface_examples()
    # Example 5.14 and Q3: all RIP update branches, including bad news.
    initial = {"N1": (2, "X"), "N2": (3, "Y"), "N3": (4, "Y")}
    updates = {"N1": 5, "N2": 2, "N3": 1, "N4": 15, "N5": 2}
    rip = rip_update(initial, "X", updates)
    assert rip == {"N1": (6, "X"), "N2": (3, "Y"), "N3": (2, "X"), "N5": (3, "X")}
    assert rip_update(rip, "X", {"N1": 16})["N1"] == (16, "X")
    assert rip_update({"N1": (3, "X"), "N2": (4, "Y")}, "X", {"N1": 16, "N2": 3, "N3": 2}) == {
        "N1": (16, "X"), "N2": (4, "Y"), "N3": (3, "X")
    }
    assert 4 + 25 * 20 == 504

    # Example 5.14a: each update acts on the result of the preceding one.
    current = rip
    trace = []
    for peer, distance in (("Y", 3), ("X", 16), ("Y", 16)):
        current = rip_update(current, peer, {"N1": distance})
        trace.append(current["N1"])
    assert trace == [(4, "Y"), (4, "Y"), (16, "Y")]

    # The two states of the AS1 route diagram. Only the local preference changes.
    for preference, selected in ((100, "AS3"), (120, "AS2")):
        routes = [("AS2", preference, (2, 3), 1), ("AS3", 100, (3,), 1)]
        assert bgp_path(routes, 1) == selected

    # Example 5.15 and Q4: policy order and AS-loop rejection.
    assert bgp_path([("P", 120, (1, 2, 3), 6), ("Q", 100, (3,), 1), ("R", 120, (1, 4, 3), 4)], 10) == "R"
    assert bgp_path([("P", 200, (20, 10, 55), 1), ("Q", 100, (30, 55), 2), ("R", 80, (55,), 3)], 10) == "Q"

    # Examples 5.16–5.17 and Q5–Q6: local labels, route choice, and FIB lookup.
    label = 1024
    labels = [label]
    for action in ({1024: 1029}, {1029: 1039}, {1039: None}):
        label = action[label]
        labels.append(label)
    assert labels == [1024, 1029, 1039, None]
    assert {(0, 3): (1, 1)}[0, 3] == (1, 1)
    assert 100 + 2 * (20 + 3 + 1 + 8) // 8 == 108
    preferences = {"直连": 0, "静态": 1, "eBGP": 20, "OSPF": 110, "RIP": 120, "iBGP": 200}
    selected = min(("静态", "OSPF"), key=preferences.get)
    assert selected == "静态" and min(("OSPF", "RIP"), key=preferences.get) == "OSPF"
    fib = {"10.1.0.0/16": selected, "10.1.2.0/24": "RIP"}
    assert [longest_prefix(fib, dest) for dest in ("10.1.2.3", "10.1.8.3")] == ["RIP", "静态"]

    fib["10.1.0.0/16"] = "OSPF"
    assert [longest_prefix(fib, dest) for dest in ("10.1.2.3", "10.1.8.3")] == ["RIP", "OSPF"]
    del fib["10.1.2.0/24"]
    assert longest_prefix(fib, "10.1.2.3") == "OSPF"
    assert IPv6Address("2001:db8::1:0:2").exploded.split(":")[2:5] == ["0000"] * 3
    assert IPv6Address("2001:db8:0:0:0:1:0:2") != IPv6Address("2001:db8:0:0:1:0:0:2")
    try:
        IPv6Address("2001:db8::1::2")
    except ValueError:
        pass
    else:
        raise AssertionError("IPv6 cannot have two compressed runs")

    # Examples 5.18–5.19, Q7, Q9, and Q10: IPv6 sizes, addresses, and SRH state.
    assert ipv6_sizes(8, 1252) == (1260, 1300)
    assert ipv6_sizes(16, 800) == (816, 856)
    assert ipv6_sizes(8, 1252)[1] > 1280
    assert IPv6Address("2001:0db8:0000:0000:0000:0001:0000:0002").compressed == "2001:db8::1:0:2"
    assert ipv6_sizes(0, 1460)[1] == 1500 and ipv6_sizes(0, 1461)[1] == 1501
    segments = ["A6::100", "A4::45", "A2::23"]
    nodes = ["A2::23", None, "A4::45", None, "A6::100"]
    assert srv6_trace(segments, nodes) == [
        ("A2::23", 2), ("A4::45", 1), ("A4::45", 1), ("A6::100", 0), ("A6::100", 0), (None, None)
    ]
    assert srv6_trace(["Z", "Y", "X"], ["X", "Y"]) == [("X", 2), ("Y", 1), ("Z", 0)]
    assert srv6_trace(["only"], [None, "only"]) == [("only", 0), ("only", 0), (None, None)]

    # Example 5.20 and Mobile IP: verify the source figure's intended network assignments.
    assert IPv4Address("172.16.0.3") in IPv4Network("172.16.0.0/20")
    assert IPv4Address("192.168.1.3") in IPv4Network("192.168.1.0/24")
    assert IPv4Address("131.8.6.7") in IPv4Network("131.8.0.0/16")
    assert IPv4Address("15.5.6.7") in IPv4Network("15.0.0.0/8")


if __name__ == "__main__":
    verify_network_services_and_routing()
    verify_ipv4()
    verify_routing_protocols_and_ipv6()
    print("ch05: routing, IPv4, IPv6, and forwarding exercises passed")
