"""Recompute the numerical examples and answers from the introduction."""

from fractions import Fraction
from math import comb


def store_and_forward(bit_lengths, link_rates):
    """Return each packet's last-bit arrival times at successive hops."""
    busy_until = [Fraction(0) for _ in link_rates]
    arrivals = []
    for bit_length in bit_lengths:
        ready_at = Fraction(0)
        for index, rate in enumerate(link_rates):
            start_at = max(ready_at, busy_until[index])
            ready_at = start_at + Fraction(bit_length, rate)
            busy_until[index] = ready_at
        arrivals.append(tuple(busy_until))
    return arrivals


def encapsulated_lengths(payload, overheads):
    lengths = [payload]
    for overhead in overheads:
        lengths.append(lengths[-1] + overhead)
    return lengths


def one_hop_delays(frame_bits, rate, distance, speed, processing=0, queueing=0):
    transmission = Fraction(frame_bits, rate)
    propagation = Fraction(distance, speed)
    total = processing + queueing + transmission + propagation
    return transmission, propagation, total


def receiver_rates(sent, received, frame_bits, payload_bits, seconds):
    throughput = Fraction(received * frame_bits, seconds)
    goodput = Fraction(received * payload_bits, seconds)
    loss_rate = Fraction(sent - received, sent)
    return throughput, goodput, loss_rate


def verify():
    # Example 1.1. Every unordered pair needs a separate line.
    assert comb(5, 2) == 10
    assert comb(6, 2) == 15

    # Example 1.2. The table gives the finish time at every hop.
    link_rates = [12_000] * 3
    assert store_and_forward([12_000], link_rates) == [(1, 2, 3)]
    timeline = store_and_forward([3_000] * 4, link_rates)
    expected_quarter_seconds = [(1, 2, 3), (2, 3, 4), (3, 4, 5), (4, 5, 6)]
    assert [tuple(t * 4 for t in packet) for packet in timeline] == expected_quarter_seconds

    # Example 1.2a. A separate header occupies each link once per packet.
    for n, expected in ((4, (3120, 780, 1560)), (10, (1320, 330, 1320)), (40, (420, 105, 1470))):
        bits = 12_000 // n + 120
        trace = store_and_forward([bits] * n, link_rates)
        assert (bits, trace[0][-1] * 1000, trace[-1][-1] * 1000) == expected
        assert trace[-1][-1] == Fraction((n + 2) * bits, 12_000)
    assert (40 * 120, 10 * 120) == (4800, 1200)

    split = encapsulated_lengths(300, [20, 20, 18])[-1]
    assert (split, 2 * split, 2 * split - 658) == (358, 716, 58)
    for size, required, achieved in [(1000, 1000, 8_000_000), (250, 4000, 4_000_000)]:
        packets = Fraction(8_000_000, size * 8)
        assert (packets, min(packets, 2000) * size * 8) == (required, achieved)

    # The middle link is half as fast. Compare arrival and link-ready times.
    slow = store_and_forward([3_000] * 4, [12_000, 6_000, 12_000])
    assert [tuple(4 * t for t in row) for row in slow] == [
        (1, 3, 4), (2, 5, 6), (3, 7, 8), (4, 9, 10),
    ]
    assert [row[1] - Fraction(1, 2) - row[0] for row in slow] == [
        Fraction(i, 4) for i in range(4)
    ]
    assert 60 + 4 == 64 and 60 + 8 == 68 and 64 + 8 == 72
    # Each pair of hosts shares its access switch in one group of four.
    paths = [0 if (i - 1) // 2 == 0 else 1 if (i - 1) // 4 == 0 else 2 for i in (2, 3, 5)]
    assert paths == [0, 1, 2]

    # Examples 1.3 and 1.4. Course slide p.58 and encapsulation.
    forwarding_table = {"0100": 3, "0101": 2, "0111": 2, "1001": 1}
    assert forwarding_table["0111"] == 2
    lengths = encapsulated_lengths(600, [20, 20, 18])
    assert lengths == [600, 620, 640, 658]
    assert lengths[-1] * 8 == 5264

    # Section 1.6 uses the slowest link as its sustained throughput bound.
    assert min(8_000_000, 2_000_000) == 2_000_000

    # Example 1.5. The two given device delays are in milliseconds.
    transmission, propagation, total = one_hop_delays(
        12_000, 6_000_000, 240_000, 200_000_000,
        processing=Fraction(3, 10_000), queueing=Fraction(5, 10_000)
    )
    assert transmission * 1000 == 2
    assert propagation * 1000 == Fraction(12, 10)
    assert total * 1000 == 4
    # Time zero in the link figure is the instant transmission starts.
    for rate, km, expected in [(6, 240, (1.2, 2, 3.2)), (12, 240, (1.2, 1, 2.2)),
                               (6, 120, (.6, 2, 2.6)), (12, 120, (.6, 1, 1.6))]:
        send, travel, finish = one_hop_delays(12_000, rate * 1_000_000, km * 1000, 200_000_000)
        assert tuple(float(t * 1000) for t in (travel, send, finish)) == expected

    # Example 1.6. Course slide p.99 uses one-way propagation.
    in_flight_bits = Fraction(20, 1000) * 10_000_000
    assert in_flight_bits == 200_000
    assert in_flight_bits / 8 == 25_000

    # Example 1.7. Receiver throughput includes the frames' overhead.
    assert receiver_rates(1000, 960, 1000, 800, 1) == (
        960_000, 768_000, Fraction(4, 100)
    )
    assert 1000 * 1000 == 1_000_000

    # Exercises Q9–Q12.
    lengths = encapsulated_lengths(260, [20, 20, 18])
    assert lengths == [260, 280, 300, 318]
    assert lengths[-1] * 8 == 2544
    delays = one_hop_delays(1000 * 8, 4_000_000, 200_000, 200_000_000)
    assert tuple(delay * 1000 for delay in delays) == (2, 1, 3)
    assert 25_000_000 * Fraction(8, 1000) == 200_000
    assert receiver_rates(200, 190, 1200, 1000, 2) == (
        114_000, 95_000, Fraction(5, 100)
    )

    # Example 1.8. A packet that arrives on its deadline is usable.
    sent = [0, 20, 40]
    for delays, arrivals, late in [
        ([30, 30, 30], [30, 50, 70], []), ([10, 50, 30], [10, 70, 70], [2])
    ]:
        assert sum(delays) / len(delays) == 30
        assert [t + d for t, d in zip(sent, delays)] == arrivals
        assert [i + 1 for i, (s, a) in enumerate(zip(sent, arrivals)) if a > s + 40] == late
        assert all(a <= s + 50 for s, a in zip(sent, arrivals))

    # Q14 and Q15.
    assert (500 + 6, 500 + 12) == (506, 512)
    queue = Fraction(9_000, 6_000_000)
    tx = Fraction(3_000, 6_000_000)
    assert (queue * 1000, tx * 1000, (queue + tx) * 1000 + 1) == (1.5, .5, 3)

    # 2017–2018 Computer Science final, I.4.
    rates = [10_000_000] * 2
    assert store_and_forward([8_000_000], rates)[-1][-1] * 1000 == 1600
    packet_count, remainder = divmod(8_000_000, 10_000)
    assert (packet_count, remainder) == (800, 0)
    assert store_and_forward([10_000] * packet_count, rates)[-1][-1] * 1000 == 801


if __name__ == "__main__":
    verify()
    print("NET-01 examples, exercises, link diagram and exam computations passed.")
