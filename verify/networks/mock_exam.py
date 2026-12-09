"""Recalculate exam answers and check that point rubrics add up to 100."""

from fractions import Fraction
from ipaddress import IPv4Address, IPv4Network
from math import log2
from pathlib import Path
import re

from ch03_data_link import link_utilization, polynomial_remainder
from ch04_mac import minimum_frame_bits, vlan_tag
from ch05_network_layer import bgp_path, fragments, ipv6_sizes, longest_prefix, nat_round_trip, next_hop, rip_update
from ch06_transport import exchange, normal_rounds, reno_recovery


def verify_grading():
    repository = Path(__file__).resolve().parents[2]
    page = repository / "docs/networks/mock-exam.md"
    markdown = page.read_text(encoding="utf-8")
    sections = re.split(r"^## [一二三四五六]、[^\r\n]+（(\d+) 分）\s*$", markdown, flags=re.M)
    assert [int(points) for points in sections[1::2]] == [20, 12, 15, 3, 27, 23]
    question_counts = []
    question_ids = []
    for section_points, section in zip(sections[1::2], sections[2::2]):
        questions = re.split(r"^### (\d+)\. [^\r\n]+（(\d+) 分）\s*$", section, flags=re.M)
        current_ids = [int(number) for number in questions[1::3]]
        assert current_ids
        question_counts.append(len(current_ids))
        question_ids.extend(current_ids)
        assert sum(map(int, questions[2::3])) == int(section_points)
        for number, points, question in zip(current_ids, questions[2::3], questions[3::3]):
            fold = '\n??? success "解答与评分"\n'
            assert question.count(fold) == 1, f"Q{number} must have one answer fold"
            solution = question.split(fold)[1]
            parts = re.findall(r"^    - (\d+) 分 · .+", solution, flags=re.M)
            assert sum(map(int, parts)) == int(points), f"Q{number} rubric total"
    assert question_counts == [10, 6, 5, 1, 3, 2]
    assert question_ids == list(range(1, 28))
    assert sum(map(int, sections[1::2])) == 100


def verify_short_questions():
    # Q2: joint constraint with linear S/N.
    bandwidth, states, snr = 3000, 4, 31
    nyquist = 2 * bandwidth * log2(states)
    shannon = bandwidth * log2(1 + snr)
    assert (nyquist, shannon, min(nyquist, shannon)) == (12_000, 15_000, 12_000)

    # Q5–Q7: subnet membership, IPv6 header, and remaining TCP flight allowance.
    forwarding = {"172.18.4.0/24": 1, "172.18.4.32/27": 2, "172.18.4.0/26": 3, "0.0.0.0/0": 4}
    address = IPv4Address("172.18.4.44")
    assert sum(address in IPv4Network(network) for network in forwarding) == 4
    assert longest_prefix(forwarding, address) == 2
    assert ipv6_sizes(0, 0) == (0, 40)
    assert min(6000, 5000) - 2000 == 3000

    # Q11, Q13: different dimensions of time, and GBN's reserved sequence slot.
    length, rate = 1200, 1_000_000
    assert 2 * Fraction(length, 2 * rate) == Fraction(length, rate)
    assert Fraction(600, 200_000_000) == Fraction(3, 1_000_000)
    modulus = 1 << 3
    assert modulus == 8 and modulus - 1 == 7
    frame_bits, link_rate = 1000, 1_000_000
    frame_time = Fraction(frame_bits, link_rate)
    propagation = Fraction(3, 1000)
    cycle, utilization = link_utilization(
        frame_bits, link_rate, propagation, ack_bits=frame_bits, window=modulus - 1,
    )
    assert cycle / frame_time == 8 and utilization == Fraction(7, 8)
    cycle, utilization = link_utilization(frame_bits, link_rate, propagation, window=modulus - 1)
    assert cycle / frame_time == 7 and utilization == 1

    # Q15 and Q17–Q20: priority, tag structure, gateway, and TCP handshake.
    candidates = [("preferred", 110, (1, 2, 3), 4), ("shorter", 100, (3,), 2)]
    assert bgp_path(candidates, own_as=8) == "preferred"
    tpid, tag_data = vlan_tag(7, 1, (1 << 12) - 2)
    assert tpid == 0x8100 and tag_data == 0xFFFE
    assert (tpid.bit_length() + tag_data.bit_length()) // 8 == 4
    assert (tag_data & 0xFFF).bit_length() == 12
    assert next_hop("192.168.4.20/24", "203.0.113.9", "192.168.4.1") == "192.168.4.1"
    handshake, _ = exchange(1000, 4000, [("A", 0, "SYN"), ("B", 0, "SYN"), ("A", 0, "ACK")])
    assert handshake == [(1000, None), (4000, 1001), (1001, 4001)]

    # Q22: padded division and the receiver's check on both words.
    message, polynomial = "101101", "1101"
    suffix = polynomial_remainder(message + "0" * 3, polynomial)
    word = message + suffix
    assert suffix == "010" and word == "101101010"
    assert polynomial_remainder(word, polynomial) == "000"
    assert polynomial_remainder(word[:-1] + "1", polynomial) == "001"


def verify_open_questions():
    # Q24: different RIP update cases, including hold on ties.
    old = {"N1": (2, "X"), "N2": (5, "Y"), "N4": (6, "Y")}
    offers = {"N1": 6, "N2": 2, "N3": 15, "N4": 5}
    assert rip_update(old, "X", offers) == {"N1": (7, "X"), "N2": (3, "X"), "N4": (6, "Y")}

    # Q25: Ethernet collision round trip in SI units.
    propagation = Fraction(600, 2 * 10**8)
    assert propagation * 10**6 == 3
    assert minimum_frame_bits(100 * 10**6, propagation) == 600
    assert 600 // 8 == 75

    # Q26: choose block sizes from address demand, then verify forwarding.
    campus = IPv4Network("10.60.0.0/24")
    cursor = int(campus.network_address)
    blocks = []
    for demand in (100, 45, 20):
        host_bits = (demand + 1).bit_length()
        block = IPv4Network((cursor, 32 - host_bits))
        assert block.subnet_of(campus)
        assert block.num_addresses // 2 - 2 < demand <= block.num_addresses - 2
        blocks.append(block)
        cursor += block.num_addresses
    assert list(map(str, blocks)) == ["10.60.0.0/25", "10.60.0.128/26", "10.60.0.192/27"]
    assert [tuple(str(address) for address in (block[1], block[-2])) for block in blocks] == [
        ("10.60.0.1", "10.60.0.126"), ("10.60.0.129", "10.60.0.190"), ("10.60.0.193", "10.60.0.222")
    ]
    remaining = IPv4Network((cursor, 27))
    assert str(remaining) == "10.60.0.224/27"
    assert remaining.broadcast_address == campus.broadcast_address
    routes = {str(campus): "aggregate", str(blocks[-1]): "C", "0.0.0.0/0": "upstream"}
    address = IPv4Address("10.60.0.200")
    assert all(address in IPv4Network(prefix) for prefix in routes)
    assert longest_prefix(routes, address) == "C"
    gateway = "10.60.0.129"
    service = "203.0.113.80"
    assert next_hop("10.60.0.132/26", service, gateway) == gateway
    flow = nat_round_trip("10.60.0.132:44000", service + ":443", "198.51.100.8:62000")
    assert flow == (
        ("10.60.0.132:44000", "203.0.113.80:443"),
        ("198.51.100.8:62000", "203.0.113.80:443"),
        ("203.0.113.80:443", "198.51.100.8:62000"),
        ("203.0.113.80:443", "10.60.0.132:44000"),
    )

    # Q27: both independently sized IP fragments and end-to-end Reno windows.
    assert fragments(1900 - 20, 700) == [(680, 700, 0, 1), (680, 700, 85, 1), (520, 540, 170, 0)]
    mss_kib = 2
    windows = normal_rounds(1, 8, 6)
    assert 8 * mss_kib == 16
    assert [window * mss_kib for window in windows] == [2, 4, 8, 16, 18, 20, 22]
    new_threshold_mss = Fraction(windows[-1], 2)
    assert new_threshold_mss == Fraction(11, 2) and new_threshold_mss * mss_kib == 11
    recovery = reno_recovery(windows[-1], 0)
    assert [window * mss_kib for window in recovery] == [17, 11]


if __name__ == "__main__":
    verify_grading()
    verify_short_questions()
    verify_open_questions()
    print("Network mock exam: 27 folded answers, 100 points, numerical checks passed")
