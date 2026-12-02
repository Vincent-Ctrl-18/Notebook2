"""Verify hand traces of loops, nested calls, constants, and relocation."""
from itertools import accumulate


def sum_trace(values, base):
    addresses = [base + 8 * i for i in range(len(values) + 1)]
    return addresses, list(accumulate(values)), sum(values)


def frame_layout(sp, frame_size, slots):
    new_sp = sp - frame_size
    return new_sp, tuple(new_sp + offset for offset in slots)


def split_signed_imm(value):
    low = (value + 2048) % 4096 - 2048
    high = (value - low) // 4096
    return high, low


def jal_addresses(src, dest):
    return dest - src, src + 4


def main():
    # 2.7–2.8: compare branch conditions and track the next unread address.
    assert [min(*values) for values in [(9, 4), (-2, 8)]] == [4, -2]
    assert sum_trace([7, -3, 12], 0x1000) == ([0x1000, 0x1008, 0x1010, 0x1018], [7, 4, 16], 16)

    # 2.9: reconstruct the spill addresses and restore, including nested JAL.
    sp = 0x8000
    old_ra, bias = 0x900, 5
    new_sp, (bias_slot, ra_slot) = frame_layout(sp, 16, [0, 8])
    memory = {bias_slot: bias, ra_slot: old_ra}
    outer_pcs = [0x200 + offset for offset in range(0, 36, 4)]
    assert outer_pcs[-1] == 0x220
    assert (new_sp, bias_slot, ra_slot) == (0x7FF0, 0x7FF0, 0x7FF8)
    assert jal_addresses(outer_pcs[3], 0x400)[1] == 0x210
    assert (16 + memory[bias_slot], memory[ra_slot], new_sp + 16) == (21, 0x900, 0x8000)

    # 2.10–2.12: triangular sum from frames, signed split, link offset.
    assert [sp - 16 * i for i in range(1, 4)] == [0x7FF0, 0x7FE0, 0x7FD0]
    assert list(accumulate(range(1, 4))) == [1, 3, 6]
    hi, lo = split_signed_imm(0x12345ABC)
    assert (hi, lo) == (0x12346, -1348) and (hi << 12) + lo == 0x12345ABC
    assert jal_addresses(0x1000 + 0x10, 0x1200) == (496, 0x1014)

    # Q1–Q3, Q5–Q7, Q9.
    assert sum_trace([], 0x1000) == ([0x1000], [], 0)
    assert sum_trace([9, -5], 0x2000) == ([0x2000, 0x2008, 0x2010], [9, 4], 4)
    assert frame_layout(0x4000, 16, [8]) == (0x3FF0, (0x3FF8,))
    assert sp - 4 * 16 == 0x7FC0
    assert split_signed_imm(0x1FFF) == (0x2, -1)
    assert jal_addresses(0x200C, 0x1FF0) == (-28, 0x2010)
    coin_updates = [7 + 1 for _ in range(2)]
    assert coin_updates[-1] == 8 < 7 + 2
    print("architecture ch02b: loop state, calling frames, split immediates and relocations verified")


if __name__ == "__main__":
    main()
