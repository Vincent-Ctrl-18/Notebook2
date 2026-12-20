"""Recalculate the MAC chapter's worked examples, self-tests, and past questions."""

from fractions import Fraction
from itertools import product
from math import ceil, exp, inf, isclose, log2


def queue_delay_ms(capacity, average_frame_bits, arrivals, channels=1):
    service_rate = Fraction(capacity, average_frame_bits * channels)
    arrival_rate = Fraction(arrivals, channels)
    return 1_000 / (service_rate - arrival_rate)


def aloha(load, vulnerable_frame_times):
    success = exp(-vulnerable_frame_times * load)
    return success, load * success


def collision_events(start_one, start_two, propagation):
    intersection = Fraction(start_one + start_two + propagation, 2)
    detection_two = start_one + propagation
    detection_one = start_two + propagation
    return intersection, detection_two, detection_one


def frame_fields(payload, vlan_tag=False):
    padding = max(0, 46 - payload)
    frame_bytes = 6 + 6 + 2 + payload + padding + 4
    return padding, frame_bytes + (4 if vlan_tag else 0)


def minimum_frame_bits(rate, one_way_seconds):
    return ceil(2 * rate * one_way_seconds)


def bit_time_us(bits, rate):
    return Fraction(bits * 1_000_000, rate)


def backoff_window(retry):
    if retry >= 16:
        return range(0)
    return range(2 ** min(retry, 10))


def wireless_exchange_durations(frame_times, sifs):
    """Calculate outstanding reservation at the end of each frame."""
    remaining = 0
    durations = []
    for frame_time in reversed(frame_times):
        durations.append(remaining)
        remaining += frame_time + sifs
    return tuple(reversed(durations))


def access_times_two_stations(counters, slot, sifs, data, ack):
    """Follow the idle slots of the specified two-station DCF example."""
    difs = sifs + 2 * slot
    remaining = list(counters)
    now = difs
    checkpoints = [(now, tuple(remaining))]
    while min(remaining) > 0:
        now += slot
        remaining = [count - 1 for count in remaining]
        checkpoints.append((now, tuple(remaining)))
    first = now
    busy_end = first + data + sifs + ack
    waiting_station = max(remaining)
    resume = busy_end + difs
    return checkpoints, busy_end, resume, resume + waiting_station * slot


def wireless_addresses(to_ds, from_ds, source, destination, bssid=None, ra=None, ta=None):
    match to_ds, from_ds:
        case (0, 0):
            return destination, source, bssid
        case (1, 0):
            return bssid, source, destination
        case (0, 1):
            return destination, bssid, source
        case (1, 1):
            return ra, ta, destination, source


def bridge_frames(port_vlans, frames):
    """Observe (ingress port, source, destination) in arrival order."""
    learned = {}
    outgoing = []
    for ingress, source, destination in frames:
        vlan = port_vlans[ingress]
        learned[vlan, source] = ingress
        target = learned.get((vlan, destination))
        if target is None:
            eligible = (port for port, vid in port_vlans.items() if vid == vlan)
        else:
            eligible = (target,)
        outgoing.append(tuple(sorted(port for port in eligible if port != ingress)))
    return outgoing, learned


def spanning_tree(bridge_ids, links):
    """Select root and ports in the chapter's point-to-point examples."""
    root = min(bridge_ids, key=bridge_ids.get)
    cost = {bridge: 0 if bridge == root else inf for bridge in bridge_ids}
    for _ in range(len(cost) - 1):
        for left, right, link_cost in links:
            a, b = left[0], right[0]
            cost[a] = min(cost[a], cost[b] + link_cost)
            cost[b] = min(cost[b], cost[a] + link_cost)

    root_ports = {}
    designated_ports = []
    candidates = {bridge: [] for bridge in bridge_ids if bridge != root}
    for left, right, link_cost in links:
        for local, neighbor in ((left, right), (right, left)):
            bridge, port = local
            sender, sender_port = neighbor
            if bridge != root:
                candidates[bridge].append((cost[sender] + link_cost,
                                           bridge_ids[sender], sender_port, port))
        designated_ports.append(min((left, right), key=lambda endpoint: (
            cost[endpoint[0]], bridge_ids[endpoint[0]], endpoint[1]
        )))
    for bridge, options in candidates.items():
        root_ports[bridge] = min(options)[-1]
    active = set(designated_ports) | set(root_ports.items())
    blocked = {endpoint for left, right, _ in links for endpoint in (left, right)} - active
    return root, cost, root_ports, designated_ports, blocked


def vlan_tag(pcp, dei, vid):
    tpid = 0x8100
    tci = pcp << 13 | dei << 12 | vid
    return tpid, tci


def two_switch_vlan_path(source_vid, target_vid, trunk_vlans):
    allowed = source_vid in trunk_vlans and source_vid == target_vid
    return [None, source_vid, None] if allowed else []


def verify_access_and_ethernet():
    # Three reservations in the figure on slide 41 with 24-bit frames.
    reservations = ["01010001", "01000100", "00100000"]
    elapsed = []
    payload = 0
    for slot_map, expected in zip(reservations, [(1, 3, 7), (1, 5), (2,)], strict=True):
        order = tuple(i for i, bit in enumerate(slot_map) if bit == "1")
        assert order == expected
        payload += 24 * len(order)
        elapsed.append(payload + len(slot_map) * (len(elapsed) + 1))
    assert elapsed == [80, 136, 168] and payload / elapsed[-1] == 6 / 7

    # Example 4.1 and Q1: rate units and per-channel sharing.
    assert queue_delay_ms(1_000_000, 1000, 800) == 5
    assert queue_delay_ms(1_000_000, 1000, 800, 4) == 20
    assert queue_delay_ms(1_200_000, 1200, 900) == 10
    assert queue_delay_ms(1_200_000, 1200, 900, 3) == 30

    unequal = [300, 200, 200, 100]
    service = 1_000_000 // 1_000
    assert sum(unequal) == 800 < service and sum(unequal) / service == 0.8
    assert [service // 4 - offered for offered in unequal] == [-50, 50, 50, 150]
    assert [10 + 2 * 9 + backoff * 9 for backoff in (2, 2)] == [46, 46]

    # Example 4.2 and Q2: Poisson zero-event probabilities and peak loads.
    for (load, frames), expected in {
        (0.5, 2): (0.3679, 0.1839), (0.5, 1): (0.6065, 0.3033),
        (1, 2): (0.1353, 0.1353), (1, 1): (0.3679, 0.3679),
    }.items():
        assert tuple(round(value, 4) for value in aloha(load, frames)) == expected
    for vulnerable_frames, peak in [(2, 0.5), (1, 1.0)]:
        candidates = [(i / 100, aloha(i / 100, vulnerable_frames)[1]) for i in range(301)]
        assert max(candidates, key=lambda item: item[1])[0] == peak

    # Example 4.3 and Q3: earliest local detection and independent contention.
    assert collision_events(0, 4, 5) == (Fraction(9, 2), 5, 9)
    almost_latest = collision_events(0, Fraction(4999, 1000), 5)[2]
    assert almost_latest < 10 and isclose(almost_latest, 10, abs_tol=0.0011)
    p = Fraction(1, 5)
    one_sender = sum(p ** sum(tries) * (1 - p) ** (2 - sum(tries))
                     for tries in product((False, True), repeat=2) if sum(tries) == 1)
    assert one_sender == Fraction(8, 25)

    # Example 4.4: reservation, bitwise elimination, and adaptive groups.
    stations = {1, 4, 6}
    bitmap = tuple(station in stations for station in range(8))
    assert [station for station, set_bit in enumerate(bitmap) if set_bit] == [1, 4, 6]
    assert [Fraction(24 * count, 24 * count + 8) for count in (1, 3, 8)] == [
        Fraction(3, 4), Fraction(9, 10), Fraction(24, 25)
    ]
    trace = []
    candidates = stations
    for shift in (2, 1, 0):
        surviving_bit = max((station >> shift) & 1 for station in candidates)
        candidates = {station for station in candidates if (station >> shift) & 1 == surviving_bit}
        trace.append(candidates)
    assert trace == [{4, 6}, {6}, {6}]
    assert Fraction(24, 24 + ceil(log2(8))) == Fraction(8, 9)
    assert [{1, 6} & set(group) for group in (range(8), range(4), range(4, 8))] == [
        {1, 6}, {1}, {6}
    ]

    # Example 4.5, Q4, and the 2021–2022 closed-book paper.
    rate = 10_000_000
    assert minimum_frame_bits(rate, Fraction(256, 10_000_000)) == 512
    assert frame_fields(28) == (18, 64)
    assert bit_time_us(8 * 64, rate) == Fraction(256, 5)
    assert bit_time_us(8 * 72, rate) == Fraction(288, 5)
    assert frame_fields(1500) == (0, 1518)
    one_way = Fraction(250, 200_000_000)
    assert 2 * one_way * 10**6 == Fraction(5, 2)
    assert minimum_frame_bits(100_000_000, one_way) == 250
    assert ceil(Fraction(250, 8)) == 32
    assert Fraction(512 * 200_000_000, 2 * 100_000_000) == 512
    exam_bits = minimum_frame_bits(1_000_000_000, Fraction(5, 250_000))
    assert exam_bits == 40_000 and exam_bits // 8 == 5_000

    # Changing the rate need not change the actual propagation delay.
    fast_rate = 100_000_000
    old_delay = Fraction(256, 10_000_000)
    assert bit_time_us(512, fast_rate) == Fraction("5.12")
    needed = minimum_frame_bits(fast_rate, old_delay)
    assert needed == 5120 and needed // 8 == 640
    assert bit_time_us(512, fast_rate) / 2 == Fraction("2.56")

    # Example 4.6 and Q5: retry indices, gap, and independent frame size.
    assert bit_time_us(96, rate) == Fraction(48, 5)
    assert backoff_window(1) == range(2)
    assert backoff_window(3) == range(8) and 5 in backoff_window(3)
    assert backoff_window(11) == range(1024)
    assert len(backoff_window(15)) == 1024 and not backoff_window(16)
    assert bit_time_us(5 * 512, rate) == 256
    assert frame_fields(42) == (4, 64)
    assert backoff_window(7) == range(128) and 7 in backoff_window(7)
    assert bit_time_us(7 * 512, rate) == Fraction(1792, 5)

    # Example 4.7: clean channel and an added competition interval.
    tx = bit_time_us(5000, rate)
    assert tx == 500 and Fraction(5, tx) == Fraction(1, 100)
    assert tx / (tx + 5) == Fraction(100, 101)
    assert tx / (tx + 5 + 2 * 5) == Fraction(100, 103)
    assert Fraction(1, 1 + 4) == Fraction(1, 5)


def verify_wireless():
    # Q14: the AP bridges both directions of the same wireless LAN.
    assert wireless_addresses(1, 0, "X", "Y", "AP") == ("AP", "X", "Y")
    assert wireless_addresses(0, 1, "X", "Y", "AP") == ("Y", "AP", "X")

    # Example 4.8 and Q6: carrier sense freezes the remaining slots.
    progress, busy_end, resume, second = access_times_two_stations((2, 4), 9, 10, 100, 30)
    assert progress == [(28, (2, 4)), (37, (1, 3)), (46, (0, 2))]
    assert (busy_end, resume, second) == (186, 214, 232)
    assert (16 + 9, 16 + 2 * 9) == (25, 34)
    window = 15
    for _ in range(2):
        window = 2 * (window + 1) - 1
    assert window == 63

    # Example 4.9 and Q7: NAV duration at each frame end.
    frames = (20, 15, 100, 30)
    assert wireless_exchange_durations(frames, 10) == (175, 150, 40, 0)
    assert sum(frames) + 3 * 10 == 195
    assert wireless_exchange_durations((18, 14, 60, 18), 16) == (140, 110, 34, 0)

    # Example 4.10 and Q8: wireless directions and fresh addresses after routing.
    assert wireless_addresses(1, 0, "A", "R1", "P1") == ("P1", "A", "R1")
    assert wireless_addresses(0, 1, "R2", "B", "P2") == ("B", "P2", "R2")
    assert wireless_addresses(0, 0, "A", "B", "IBSS") == ("B", "A", "IBSS")
    assert wireless_addresses(1, 1, "A", "B", ra="P2", ta="P1") == ("P2", "P1", "B", "A")
    assert wireless_addresses(0, 1, "R", "B", "P") == ("B", "P", "R")
    assert log2(1024) / log2(256) == 1.25

    # Slide calculation and Q12: classic Bluetooth and DOCSIS.
    assert Fraction(10**6, 1600) == 625
    assert 1600 // 2 * 80 == 64_000
    assert Fraction(5 * 1000, 1600) == Fraction(25, 8)
    assert 4 * Fraction(625, 100) == 25


def verify_switches():
    # The hub repeats B's signal locally even when the bridge filters its copy.
    ports = {1: 1, 2: 1}
    assert bridge_frames(ports, [(1, "A", "D"), (1, "B", "A")])[0][-1] == ()
    assert bridge_frames(ports, [(1, "B", "A")])[0] == [(2,)]

    # Q13: learn a moved source on receipt; never flood across VLANs.
    outputs, addresses = bridge_frames({1: 10, 2: 10, 3: 10, 4: 20}, (
        (1, "A", "B"), (2, "B", "A"), (3, "A", "B"), (2, "B", "A")
    ))
    assert outputs == [(2, 3), (1,), (2,), (3,)]
    assert addresses == {(10, "A"): 3, (10, "B"): 2}

    # Example 4.11: only repeaters/hubs unify collision domains.
    collision_segments = [{1, 2, 3}, {4}]
    broadcast_segments = [set.union(*collision_segments)]
    assert tuple(map(len, collision_segments)) == (3, 1)
    assert (len(collision_segments), len(broadcast_segments)) == (2, 1)

    # Example 4.12 and Q9: flooding, targeted forwarding, filtering, and learning.
    ports = {1: 1, 2: 1}
    outputs, addresses = bridge_frames(ports, (
        (1, "A", "C"), (2, "C", "A"), (1, "B", "A"), (2, "D", "B")
    ))
    assert outputs == [(2,), (1,), (), (1,)]
    assert addresses == {(1, "A"): 1, (1, "B"): 1, (1, "C"): 2, (1, "D"): 2}
    outputs, addresses = bridge_frames({1: 1, 2: 1, 3: 1}, (
        (1, "A", "B"), (2, "B", "A"), (3, "C", "broadcast")
    ))
    assert outputs == [(2, 3), (1,), (1, 2)]
    assert addresses == {(1, "A"): 1, (1, "B"): 2, (1, "C"): 3}

    # Example 4.13 and Q10: compare priority, cost, and equal-cost bridge IDs.
    bridges = {"A": (32769, 0x000A00111111),
               "B": (24577, 0x000A00333333),
               "C": (32769, 0x000A00222222)}
    ab = (("A", 1), ("B", 1), 19)
    bc = (("B", 2), ("C", 2), 19)
    ac = (("A", 2), ("C", 1), 19)
    root, costs, roots, designated, blocked = spanning_tree(bridges, [ab, bc, ac])
    assert root == "B" and costs == {"A": 19, "B": 0, "C": 19}
    assert roots == {"A": 1, "C": 2}
    assert designated == [("B", 1), ("B", 2), ("A", 2)] and blocked == {("C", 1)}
    root, costs, roots, designated, blocked = spanning_tree(bridges, [ab, ac])
    assert root == "B" and costs["C"] == 38 and roots["C"] == 1
    assert ("A", 2) in designated and not blocked
    assert 2 * 15 == 30

    slow_bc = (*bc[:2], 100)
    root, costs, roots, designated, blocked = spanning_tree(bridges, [ab, slow_bc, ac])
    assert root == "B" and costs == {"A": 19, "B": 0, "C": 38}
    assert roots == {"A": 1, "C": 1}
    assert designated == [("B", 1), ("B", 2), ("A", 2)] and blocked == {("C", 2)}

    # Example 4.14, Q11, and the 2019–2020 paper: path tags and VLAN lookup keys.
    assert two_switch_vlan_path(10, 10, {10, 20}) == [None, 10, None]
    assert two_switch_vlan_path(10, 20, {10, 20}) == []
    assert two_switch_vlan_path(20, 20, {10, 20}) == [None, 20, None]
    assert two_switch_vlan_path(20, 10, {10, 20}) == []
    assert frame_fields(1500, vlan_tag=True) == (0, 1522)
    assert vlan_tag(5, 0, 20) == (0x8100, 0xA014)
    vlan_ports = {port: (1 if port <= 3 else 2) for port in range(1, 7)}
    outputs, addresses = bridge_frames(vlan_ports, (
        (1, "A", "C"), (2, "B", "A"), (5, "C", "D"), (6, "D", "C")
    ))
    assert addresses == {(1, "A"): 1, (1, "B"): 2, (2, "C"): 5, (2, "D"): 6}
    assert outputs[0] == (2, 3) and 5 not in outputs[0]

    # Example 4.13b: split each four-byte tag back into its constituent fields.
    for flag, tag in enumerate((bytes.fromhex("81 00 60 0A"), bytes.fromhex("81 00 70 0A"))):
        tpid = int.from_bytes(tag[:2], "big")
        tci = int.from_bytes(tag[2:], "big")
        assert (tpid, tci) == vlan_tag(3, flag, 10)
        assert f"{tci:016b}" == f"011{flag}000000001010"


if __name__ == "__main__":
    verify_access_and_ethernet()
    verify_wireless()
    verify_switches()
    print("ch04: MAC calculations, timelines, and forwarding traces passed")
