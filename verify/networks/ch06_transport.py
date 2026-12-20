"""Recalculate Chapter 6 numeric exercises against the written traces."""

from fractions import Fraction
from ipaddress import IPv4Address
from struct import pack


def allocate_fairly(paths, capacities):
    """Return each progressive-filling round and its rate allocation."""
    rates = dict.fromkeys(paths, Fraction(0))
    active = set(paths)
    rounds = []
    while active:
        increments = {}
        for link, capacity in capacities.items():
            users = {flow for flow, path in paths.items() if link in path}
            unfixed = users & active
            if unfixed:
                remaining = capacity - sum(rates[flow] for flow in users)
                increments[link] = remaining / len(unfixed)
        step = min(increments.values())
        for flow in active:
            rates[flow] += step
        rounds.append(tuple(rates.values()))
        saturated = {link for link, increment in increments.items() if step == increment}
        active -= {flow for flow, path in paths.items() if saturated.intersection(path)}
    return rounds


def word_sums(words):
    """Yield each prefix's Internet checksum sum, before complementing."""
    accumulator = 0
    mask = (1 << 16) - 1
    for word in words:
        accumulator += word
        while accumulator > mask:
            accumulator = (accumulator & mask) + (accumulator >> 16)
        yield accumulator


def udp_words(source_ip, dest_ip, source_port, dest_port, data, checksum=0):
    length = len(data) + 8
    pseudo_header = IPv4Address(source_ip).packed + IPv4Address(dest_ip).packed
    pseudo_header += pack("!BBH", 0, 17, length)
    udp_header = pack("!HHHH", source_port, dest_port, length, checksum)
    check_data = pseudo_header + udp_header + data + b"\x00" * (len(data) % 2)
    return [int.from_bytes(check_data[i:i + 2], "big") for i in range(0, len(check_data), 2)]


def exchange(initial_a, initial_b, instructions, connection_open=False):
    """Return each segment's (seq, ack) in a loss-free two-peer exchange."""
    next_seq = {"A": initial_a, "B": initial_b}
    heard_peer = {"A": connection_open, "B": connection_open}
    trace = []
    for sender, payload_size, control in instructions:
        recipient = "B" if sender == "A" else "A"
        ack = next_seq[recipient] if heard_peer[sender] else None
        trace.append((next_seq[sender], ack))
        next_seq[sender] += payload_size + (control in {"SYN", "FIN"})
        heard_peer[recipient] = True
    return trace, next_seq


def cumulative_acks(next_byte, arrivals, segment_size):
    buffered = set()
    acks = []
    for start in arrivals:
        buffered.update(range(start, start + segment_size))
        while next_byte in buffered:
            buffered.remove(next_byte)
            next_byte += 1
        acks.append(next_byte)
    return acks


def update_rtt(estimate, deviation, sample):
    estimate += Fraction(sample - estimate, 8)
    deviation += (abs(sample - estimate) - deviation) / 4
    return estimate, deviation, estimate + 4 * deviation


def track_receive_window(events):
    """Model stream offsets; retransmits never consume new sequence numbers."""
    expected = 1
    advertised = 400
    next_unsent = 1
    result = [(expected, expected + advertised - 1, advertised)]
    for action, count, window in events:
        if action == "new":
            assert next_unsent + count <= expected + advertised
            next_unsent += count
        elif action == "ack":
            expected = count
            advertised = window
        else:
            assert action == "retransmit"
            assert expected <= count < next_unsent
        right = expected + advertised
        result.append((expected, right - 1 if advertised else None, right - next_unsent))
    return result


def normal_rounds(cwnd, threshold, count):
    trace = [cwnd]
    for _ in range(count):
        if cwnd < threshold:
            cwnd = min(cwnd * 2, threshold)
        else:
            cwnd += 1
        trace.append(cwnd)
    return trace


def reno_recovery(window, subsequent_rounds):
    threshold = Fraction(window, 2)
    return [threshold + 3, *normal_rounds(threshold, threshold, subsequent_rounds)]


def verify_figures_and_streams():
    # Kurose & Ross figure 3.5: different projections of the same connections.
    flows = [("C", 7532, "B", 80), ("C", 26145, "B", 80), ("A", 26145, "B", 80)]
    assert len({flow[2:] for flow in flows}) == 1
    assert len({flow[0] for flow in flows}) == len({flow[1] for flow in flows}) == 2
    assert len(set(flows)) == 3

    data = b"cat\ngo\n"
    assert len(data) == 7 and 500 + len(data) - 1 == 506
    assert (data[:5], data[5:]) == (b"cat\ng", b"o\n")
    partial = b""
    words = []
    for piece in (b"ca", b"t\ng", b"o\n"):
        partial += piece
        while b"\n" in partial:
            word, partial = partial.split(b"\n", 1)
            words.append(word)
    assert words == [b"cat", b"go"] and not partial

    assert 180 + 4 * 24 == 276 > 244
    estimate, dev, timer = update_rtt(Fraction(180), Fraction(24), 244)
    assert (estimate, dev, timer) == (188, 32, 316)
    assert update_rtt(estimate, dev, 188) == (188, 24, 284)

    # The delivery boundary belongs to the entire MPTCP stream, or to each
    # independent QUIC stream. Overlapping retransmissions are delivered once.
    def deliver(events):
        received, expected = {}, {}
        for stream, start, last in events:
            pending = received.setdefault(stream, set())
            first = expected.setdefault(stream, 0)
            pending.update(i for i in range(start, last + 1) if i >= first)
            while expected[stream] in pending:
                pending.remove(expected[stream])
                expected[stream] += 1
            yield expected[stream] - first, len(pending)

    blocks = [(5, 10), (1, 2), (11, 16), (3, 4)]
    arrivals = [("connection", begin - 1, end - 1) for begin, end in blocks]
    assert list(deliver(arrivals)) == [(0, 6), (2, 6), (0, 12), (14, 0)]
    packets = {20: ("A", 0, 3), 21: ("B", 0, 3), 22: ("A", 4, 7)}
    packets[23] = packets[20]
    arrivals = [packets[number] for number in [21, 22, 23, 20]]
    assert list(deliver(arrivals)) == [(4, 0), (0, 4), (8, 0), (0, 0)]


def main():
    verify_figures_and_streams()
    # Ex 6.2: exact demultiplexing keys for the two simultaneous connections.
    endpoints = [("192.0.2.10", 51000), ("192.0.2.11", 51000)]
    connections = {(*end, "192.0.2.80", 80) for end in endpoints}
    assert len(connections) == 2
    assert 2 ** 16 - 1 == 65535

    # Ex 6.3: find both bottlenecks from the paths and capacities, not from a fixed order.
    paths = {"A": {"12", "23"}, "B": {"45", "52", "23"},
             "C": {"45", "56"}, "D": {"45", "56"}}
    capacities = dict.fromkeys({"12", "23", "45", "52", "56"}, 1)
    one_third = Fraction(1, 3)
    assert allocate_fairly(paths, capacities) == [
        (one_third,) * 4, (2 * one_third, one_third, one_third, one_third)
    ]

    # Ex 6.4: build the real pseudo-header from addresses and the ASCII payload.
    assert 0xE666 + 0xD555 == 0x1BBBB
    assert list(word_sums([0xE666, 0xD555])) == [0xE666, 0xBBBC]
    assert 0xBBBC ^ 0xFFFF == 0x4443
    assert list(word_sums([0xE666, 0xD555, 0x4443]))[-1] == 0xFFFF
    zero_complement = list(word_sums([0xBA98, 0x4567]))[-1] ^ 0xFFFF
    assert zero_complement == 0
    assert (zero_complement or 0xFFFF) == 0xFFFF
    udp_example = ("153.18.8.105", "171.2.14.10", 1087, 13, b"TESTING")
    words = udp_words(*udp_example)
    assert len(udp_example[-1]) + 8 == 15
    assert words == [0x9912, 0x0869, 0xAB02, 0x0E0A, 0x0011, 0x000F, 0x043F,
                     0x000D, 0x000F, 0x0000, 0x5445, 0x5354, 0x494E, 0x4700]
    assert list(word_sums(words)) == [
        0x9912, 0xA17B, 0x4C7E, 0x5A88, 0x5A99, 0x5AA8, 0x5EE7,
        0x5EF4, 0x5F03, 0x5F03, 0xB348, 0x069D, 0x4FEB, 0x96EB,
    ]
    assert 0x96EB ^ 0xFFFF == 0x6914
    assert list(word_sums(udp_words(*udp_example, checksum=0x6914)))[-1] == 0xFFFF

    # Ex 6.5–6.6: byte numbering, duplicate ACK count and the gap-filling ACK.
    echo = [("A", 1, ""), ("B", 1, ""), ("A", 0, "")]
    assert exchange(42, 79, echo, True) == ([(42, 79), (79, 43), (43, 80)], {"A": 43, "B": 80})
    acks = cumulative_acks(100, [110, 120, 130, 100], 10)
    assert acks == [100, 100, 100, 140]
    assert acks[:3].count(100) == 3
    assert cumulative_acks(92, [92, 92], 8) == [100, 100]
    first_data = set(range(92, 92 + 8))
    next_data = set(range(100, 100 + 20))
    assert set(range(92, 120)) == first_data | next_data

    # Ex 6.7: Karn leaves E/D unchanged on retransmission and doubles the running timer.
    estimate, deviation = (Fraction(100), Fraction(10))
    assert estimate + 4 * deviation == 140
    estimate, deviation, timeout = update_rtt(estimate, deviation, 140)
    assert (estimate, deviation, timeout) == (105, Fraction(65, 4), 170)
    assert 2 * timeout == 340
    estimate, deviation, timeout = update_rtt(estimate, deviation, 105)
    assert (estimate, deviation, timeout) == (105, Fraction(195, 16), Fraction(615, 4))

    # Ex 6.8: every advertised range and next-data allowance in lecture p.133.
    window_events = [("new", 100, None), ("new", 100, None), ("new", 100, None),
                     ("ack", 201, 300), ("new", 100, None), ("new", 100, None),
                     ("retransmit", 201, None), ("ack", 501, 100), ("new", 100, None),
                     ("ack", 601, 0)]
    assert track_receive_window(window_events) == [
        (1, 400, 400), (1, 400, 300), (1, 400, 200), (1, 400, 100),
        (201, 500, 200), (201, 500, 100), (201, 500, 0), (201, 500, 0),
        (501, 600, 100), (501, 600, 0), (601, None, 0),
    ]
    assert cumulative_acks(201, [301, 401, 201, 501], 100) == [201, 201, 501, 601]

    # A pure ACK leaves the sender's sequence number free for its echo data.
    separated, following = exchange(42, 79, [
        ("A", 1, ""), ("B", 0, ""), ("B", 1, ""), ("A", 0, "")
    ], connection_open=True)
    assert separated == [(42, 79), (79, 43), (79, 43), (43, 80)]
    assert following == {"A": 43, "B": 80}
    reordered = cumulative_acks(100, [110, 120, 100, 130], 10)
    assert reordered == [100, 100, 130, 140] and reordered.count(100) == 2

    # Example 6.9a. One read at the receiver, no new data on the path.
    rcvd, sent, buffer = 200, 300, 400
    announcements = [(rcvd + 1, buffer - (rcvd - read)) for read in (100, 200)]
    assert announcements == [(201, 300), (201, 400)]
    for cwnd, expected in [(2, [100, 100]), (5, [200, 300])]:
        assert [min(width, cwnd * 100) - (sent - (ack - 1)) for ack, width in announcements] == expected

    # The interactive example starts its display at 1001, not sequence offset 1.
    demo_events = [("new", 200, None), ("ack", 101, 500), ("new", 300, None),
                   ("ack", 501, 100), ("new", 100, None), ("ack", 601, 0)]
    demo_states = track_receive_window(demo_events)
    assert [demo_states[index] for index in (1, 2, 4, 6)] == [
        (1, 400, 200), (101, 600, 400), (501, 600, 100), (601, None, 0),
    ]

    # Ex 6.9: each side has its own sequence space.
    handshake = [("A", 0, "SYN"), ("B", 0, "SYN"), ("A", 0, "")]
    transfer = [("A", 40, ""), ("B", 10, ""), ("A", 0, "")]
    release = [("A", 0, "FIN"), ("B", 0, ""), ("B", 0, "FIN"), ("A", 0, "")]
    assert exchange(500, 900, handshake + transfer + release) == (
        [(500, None), (900, 501), (501, 901), (501, 901), (901, 541),
         (541, 911), (541, 911), (911, 542), (911, 542), (542, 912)],
        {"A": 542, "B": 912},
    )
    combined_release = [("A", 0, "FIN"), ("B", 0, "FIN"), ("A", 0, "")]
    assert exchange(541, 911, combined_release, True) == (
        [(541, 911), (911, 542), (542, 912)], {"A": 542, "B": 912}
    )

    # Ex 6.10–6.12: window states, fair-share trajectory and the BDP units.
    assert normal_rounds(1, 4, 3) == [1, 2, 4, 5]
    assert reno_recovery(5, 2) == [Fraction(11, 2), Fraction(5, 2), Fraction(7, 2), Fraction(9, 2)]

    # Ex 6.10a: which combinations of protocol and signal fit this trace?
    before, observed = 8, [1, 2, 4, 5]
    event_traces = {}
    for version in ("Tahoe", "Reno"):
        for signal in ("timeout", "dupacks"):
            if version == "Reno" and signal == "dupacks":
                trace = reno_recovery(before, 2)
                assert trace == [7, 4, 5, 6]
            else:
                trace = normal_rounds(1, Fraction(before, 2), 3)
            event_traces[version, signal] = trace
    matches = {case for case, trace in event_traces.items() if trace == observed}
    assert matches == {("Tahoe", "timeout"), ("Tahoe", "dupacks"), ("Reno", "timeout")}
    # Reading the cwnd axis: round in MSS only if required by the exercise.
    kibibyte = 1024
    mss_bytes = 2 * kibibyte
    window_bytes = 5 * mss_bytes
    threshold_bytes = Fraction(window_bytes, 2)
    threshold_mss = threshold_bytes / mss_bytes
    assert window_bytes == 10 * kibibyte and threshold_bytes == 5 * kibibyte
    assert threshold_mss == Fraction(5, 2)
    assert threshold_bytes // mss_bytes == 2
    assert normal_rounds(threshold_mss, threshold_mss, 1)[-1] * mss_bytes == 7 * kibibyte
    rates = (6, 2)
    aimd = [rates, tuple(rate / 2 for rate in rates)]
    while sum(aimd[-1]) < sum(rates):
        aimd.append(tuple(rate + 1 for rate in aimd[-1]))
    assert aimd == [(6, 2), (3, 1), (4, 2), (5, 3)]
    assert aimd[0][0] - aimd[0][1] == 2 * (aimd[-1][0] - aimd[-1][1])
    assert Fraction(3, 4) * 16 / Fraction(100, 1000) == 120
    assert Fraction(11, 9 + 11) == Fraction(11, 20)
    bdp_mbit = 50 * Fraction(40, 1000)
    assert bdp_mbit == 2 and bdp_mbit / 8 == Fraction(1, 4)
    assert Fraction(1, 2) / 50 * 1000 == 10

    # Q4–Q6: sharing and Internet checksum/length.
    assert allocate_fairly({"F": {"X"}, "G": {"X", "Y"}, "H": {"Y"}}, {"X": 10, "Y": 6}) == [
        (3, 3, 3), (7, 3, 3)
    ]
    self_words = [0xFFF0, 0x0025, 0x0100]
    assert 0xFFF0 + 0x0025 == 0x10015
    assert list(word_sums(self_words)) == [0xFFF0, 0x0016, 0x0116]
    assert 0x0116 ^ 0xFFFF == 0xFEE9
    assert list(word_sums(self_words + [0xFEE9]))[-1] == 0xFFFF
    datagram = udp_words("192.0.2.1", "192.0.2.2", 4000, 53, b"a" * 21)
    assert datagram[5] == datagram[8] == 29
    assert len(datagram) * 2 - 29 == 12 + 1
    assert datagram[-1] == 0x6100

    # Q7–Q9: byte streams, duplicate ACK transition and timer update.
    assert exchange(2000, 700, [("A", 80, ""), ("B", 0, "")], True) == (
        [(2000, 700), (700, 2080)], {"A": 2080, "B": 700}
    )
    assert 8 * 32 // 8 == 32
    assert 1000 << 3 == 8000
    assert cumulative_acks(400, [420, 440, 460, 400], 20) == [400, 400, 400, 480]
    assert update_rtt(Fraction(80), Fraction(8), 120) == (85, Fraction(59, 4), 144)
    assert 2 * update_rtt(Fraction(80), Fraction(8), 120)[-1] == 288

    # Q10–Q14: flow-control geometry, connection teardown and congestion windows.
    rwnd = 1000 - (800 - 400)
    flight = 1100 - 800
    assert (rwnd, flight, rwnd - flight) == (600, 300, 300)
    assert 1100 + (rwnd - flight) == 1400
    assert min(Fraction(2400, 2), 800) == 800
    q12 = handshake + [("A", 25, ""), ("B", 0, "")] + release
    assert exchange(250, 810, q12)[0] == [
        (250, None), (810, 251), (251, 811), (251, 811), (811, 276),
        (276, 811), (811, 277), (811, 277), (277, 812),
    ]
    assert normal_rounds(1, 32 // 2, 5) == [1, 2, 4, 8, 16, 17]
    assert reno_recovery(18, 1) == [12, 9, 10]

    # Dated exams: 2017–2018 I.11/II.6 and 2023–2024 I.15/I.16/III.8.
    assert exchange(2046, 1913, [("B", 100, ""), ("A", 0, "")], True)[0][-1] == (2046, 2013)
    assert normal_rounds(1, 16 // 2, 4) == [1, 2, 4, 8, 9]
    assert reno_recovery(34, 4) == [20, 17, 18, 19, 20, 21]
    assert exchange(10000, 10001, handshake)[0][1] == (10001, 10001)
    assert update_rtt(Fraction(96), Fraction(0), 104)[0] == 97

    print("NET-06 verified: fair sharing, UDP checksum, TCP sequence/window/RTT, BDP and past exams")


if __name__ == "__main__":
    main()
