"""Check disk-seek paths, transfer latency and parity recovery."""

from fractions import Fraction
from functools import reduce
from itertools import pairwise
from pathlib import Path
import re
from operator import xor


def average_rotation_ms(rpm):
    return Fraction(60000, 2 * rpm)


def sstf(start, requests):
    position = start
    remaining = list(requests)
    path = [position]
    while remaining:
        position = min(remaining, key=lambda x: (abs(x - position), x))
        remaining.remove(position)
        path.append(position)
    return path


def scan_up(start, requests, low, high, *, round_trip=False, look=False):
    upper = sorted(x for x in requests if x >= start)
    lower = sorted(x for x in requests if x < start)
    path = [start, *upper]
    if not lower:
        return path
    if not look and path[-1] != high:
        path.append(high)
    if round_trip and not look and lower[0] != low:
        path.append(low)
    path.extend(lower if round_trip else reversed(lower))
    return path


def moves(path):
    return [abs(x - y) for x, y in pairwise(path)]


def parity(*blocks):
    return reduce(xor, blocks)


# Worked examples 11.1–11.3.
transfer_ms = Fraction(64 * 1000, 128 * 1024)
assert round(float(average_rotation_ms(7200)), 3) == 4.167
assert round(float(transfer_ms), 3) == 0.488
assert round(float(4 + average_rotation_ms(7200) + transfer_ms), 3) == 8.655

requests = [98, 183, 37, 122, 14]
fcfs = [53, *requests]
nearest = sstf(53, requests)
scan = scan_up(53, requests, 0, 199)
cscan = scan_up(53, requests, 0, 199, round_trip=True)
look = scan_up(53, requests, 0, 199, look=True)
clook = scan_up(53, requests, 0, 199, round_trip=True, look=True)
assert moves(fcfs) == [45, 85, 146, 85, 108]
assert moves(nearest) == [16, 23, 84, 24, 61]
# The static SVG and the browser's stepper read these same ordered markers.
chapter = Path(__file__).resolve().parents[2] / "docs/os/ch11-mass-storage.md"
panels = dict(re.findall(r'<section class="disk-board" data-head-route="([^"]+)".*?>(.*?)</section>',
                         chapter.read_text(encoding="utf-8"), re.S))
for name, route in (("SCAN", scan), ("C-SCAN", cscan)):
    stops = re.findall(r'<g data-track="(\d+)" data-action="([^"]+)">', panels[name])
    assert [int(track) for track, _ in stops] == route
    assert [int(track) for track, action in stops if action == "service"] == [i for i in route if i in requests]
    assert sum(action == "wrap" for _, action in stops) == int(name == "C-SCAN")
assert moves(scan) == [45, 24, 61, 16, 162, 23]
assert moves(cscan) == [45, 24, 61, 16, 199, 14, 23]
assert [sum(moves(path)) for path in (fcfs, nearest, scan, cscan, look, clook)] == [
    469, 208, 331, 382, 299, 322
]
assert parity(0b1010, 0b0011, 0b0101) == 0b1100
assert parity(0b1100, 0b1010) == 0b0110
assert parity(0b1100, 0b1010, 0b0101) == 0b0011

# Slide p.18 C-SCAN erratum: after wrapping to 0, the next leg to 18 is 18.
slide_requests = [55, 58, 39, 18, 90, 160, 150, 38, 184]
slide_path = scan_up(100, slide_requests, 0, 199, round_trip=True)
assert slide_path[4:7] == [199, 0, 18]
assert moves(slide_path)[4:6] == [199, 18]
assert sum(moves(slide_path)) == 388
assert round(sum(moves(slide_path)) / len(slide_requests), 1) == 43.1

# Quantitative self-tests 1, 3–4 and 6–7.
assert 2 + average_rotation_ms(6000) == 7
requests = [10, 70, 90]
assert sstf(50, requests) == [50, 70, 90, 10]
assert sum(moves(sstf(50, requests))) == 120
assert sum(moves(scan_up(50, requests, 0, 99))) == 138
assert sum(moves(scan_up(50, requests, 0, 99, look=True))) == 120
assert [(4 - parity_disks) * 2 for parity_disks in (0, 1, 2)] == [8, 6, 4]
assert parity(0b1110, 0b0110, 0b0011) == 0b1011

# Added SSD writes, parity update, and rotating parity layout.
assert Fraction((1 + 2) * 4, 4) == 3
old_blocks = [0b1010, 0b0011, 0b0101]
old_parity = parity(*old_blocks)
new_block = 0b0111
assert (old_parity, old_parity ^ old_blocks[1]) == (0b1100, 0b1111)
assert parity(old_parity, old_blocks[1], new_block) == parity(0b1010, new_block, 0b0101) == 0b1000
stripes = [
    {0: 1, 1: 3, 2: 5, 3: parity(1, 3, 5)},
    {0: 2, 1: 4, 2: parity(2, 4, 7), 3: 7},
]
assert [parity(*(value for disk, value in stripe.items() if disk != 1)) for stripe in stripes] == [3, 4]
assert Fraction(16 + 48, 16) == 4
assert sum(moves(scan_up(50, [10, 70, 90], 0, 99, round_trip=True))) == 158
assert parity(0b1110, 0b0010, 0b0110) == 0b1010

print("ch11 | seek traces, RAID capacity and XOR recovery")
