"""Recompute byte addresses, allocation traces and a simplified TLB model."""

from fractions import Fraction


def relocate(base, limit, offset):
    return base + offset if 0 <= offset < limit else None


def allocate(holes, requests, *, best=False):
    holes = holes.copy()
    selected = []
    for size in requests:
        eligible = [
            (address, length)
            for address, length in holes.items()
            if length >= size
        ]
        if not eligible:
            selected.append(None)
            continue
        ranking = (lambda hole: (hole[1], hole[0])) if best else (lambda hole: hole[0])
        address, length = min(eligible, key=ranking)
        del holes[address]
        if length > size:
            holes[address + size] = length - size
        selected.append(address)
    return selected, holes


def translate(address, page_size, mapping):
    page, offset = divmod(address, page_size)
    return page, offset, mapping[page] * page_size + offset


# Worked examples 9.1–9.4.
assert [relocate(8000, 600, x) for x in (0, 599, 600)] == [8000, 8599, None]
initial = {0: 50, 100: 100, 300: 75}
assert allocate(initial, [70, 60, 60]) == ([100, 300, None], {0: 50, 170: 30, 360: 15})
assert allocate(initial, [70, 60, 60], best=True) == (
    [300, 100, None], {0: 50, 160: 40, 370: 5}
)
assert sum(allocate(initial, [70, 60])[1].values()) == 95
assert translate(2500, 1024, {2: 8}) == (2, 452, 8644)

tlb, ram, hit_rate = 10, 100, Fraction(9, 10)
hit, miss = tlb + ram, tlb + 2 * ram
assert (hit, miss, hit_rate * hit + (1 - hit_rate) * miss) == (110, 210, 120)

# Quantitative self-tests 1–5, 7–8.
assert [relocate(10000, 384, x) for x in (383, 384)] == [10383, None]
assert allocate({0: 60, 100: 90, 300: 80}, [70]) == ([100], {0: 60, 170: 20, 300: 80})
assert allocate({0: 60, 100: 90, 300: 80}, [70], best=True) == (
    [300], {0: 60, 100: 90, 370: 10}
)
assert allocate({0: 2, 10: 2, 20: 2}, [5])[0] == [None]
assert translate(2000, 1024, {1: 12}) == (1, 976, 13264)
page_count = -(-2050 // 1024)
assert (page_count, page_count * 1024 - 2050) == (3, 1022)
assert (2**32 // 4096) * 4 == 4 * 1024**2

# The two-level page table walk in section 9.4.
virtual_page, offset = divmod(0x00C0507B, 4096)
first_index, second_index = divmod(virtual_page, 1024)
directory = {3: {5: 9}}
assert (first_index, second_index, offset) == (3, 5, 123)
assert directory[first_index][second_index] * 4096 + offset == 36987 == 0x907B
assert [relocate(4500, 120, x) for x in (119, 120)] == [4619, None]

# Worked examples 9.5–9.6 and added self-tests.
def buddy_offset(start, size):
    return start ^ size


def sparse_page_table_bytes(addresses, *, directory_span=2**22, page_bytes=4096):
    tables = {address // directory_span for address in addresses}
    return (1 + len(tables)) * page_bytes


def split_for(tc_free, request):
    required = 2 ** (request - 1).bit_length()
    start, size = min(
        ((start, size) for start, size in tc_free if size >= required),
        key=lambda block: (block[1], block[0]),
    )
    tc_free.remove((start, size))
    while size != required:
        size //= 2
        tc_free.add((start + size, size))
    return start, size


def merge_free(tc_free, block):
    start, size = block
    other = buddy_offset(start, size)
    while (other, size) in tc_free:
        tc_free.remove((other, size))
        start, size = min(start, other), size * 2
        other = buddy_offset(start, size)
    tc_free.add((start, size))


free_buddies = {(0, 64)}
a = split_for(free_buddies, 10)
assert a == (0, 16) and free_buddies == {(16, 16), (32, 32)}
b = split_for(free_buddies, 14)
assert b == (16, 16) and free_buddies == {(32, 32)}
assert sum(block[1] - request for block, request in [(a, 10), (b, 14)]) == 8
merge_free(free_buddies, a)
assert free_buddies == {(0, 16), (32, 32)}
merge_free(free_buddies, b)
assert free_buddies == {(0, 64)}
sparse_addresses = [0x00001000, 0x00002000, 0x00400000, 0x00800000]
assert [address // 2**22 for address in sparse_addresses] == [0, 0, 1, 2]
assert sparse_page_table_bytes(sparse_addresses) == 16 * 1024
good, bad = 5 + 80, 5 + 3 * 80
assert (good, bad, (19 * good + bad) / 20) == (85, 245, 93)
assert 128 + buddy_offset(24, 8) == 144
assert [address // 2**22 for address in [0x007FFFFF, 0x00800000]] == [1, 2]
assert [8 * page_size for page_size in (4 * 1024, 2 * 1024**2)] == [32768, 16 * 1024**2]

print("ch09 | address translation, dynamic allocation, TLB and page-table size")
