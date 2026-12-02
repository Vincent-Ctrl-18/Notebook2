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


def unsigned(value, width):
    return value % (1 << width)


def structure_layout(fields):
    size = 0
    offsets = []
    for length, alignment in fields:
        size = (size + alignment - 1) // alignment * alignment
        offsets.append(size)
        size += length
    alignment = max(field[1] for field in fields)
    return offsets, (size + alignment - 1) // alignment * alignment


def trace_tri(n, sp, ra):
    def tri(value, pointer, link):
        if value == 0:
            return 0
        pointer -= 16
        stack[pointer] = value
        stack[pointer + 8] = link
        entries.append((pointer, value, link))
        next_value = tri(value - 1, pointer, 0x314 + 4)
        result = stack.pop(pointer) + next_value
        returns.append((pointer + 16, stack.pop(pointer + 8), result))
        return result

    stack = {}
    entries = []
    returns = []
    assert tri(n, sp, ra) == sum(range(n + 1))
    assert not stack
    return entries, returns


def check_expansion():
    assert unsigned(-4, 32) == 4294967292
    readings = [-4, 7, 0, -1, 10]
    memory = {0x1200 + index * 4: value for index, value in enumerate(readings)}
    addresses = list(memory)
    running = list(accumulate(max(0, memory[address]) for address in addresses))
    assert addresses == [0x1200, 0x1204, 0x1208, 0x120C, 0x1210]
    assert running == [0, 7, 7, 7, 17] and addresses[-1] + 4 == 0x1214

    fields = [(1, 1), (4, 4), (2, 2)]
    offsets, stride = structure_layout(fields)
    assert offsets == [0, 4, 8] and stride == 12
    assert 0x2000 + stride + offsets[1] == 0x2010
    assert (0xA1B2C3D4).to_bytes(4, "little") == bytes.fromhex("D4 C3 B2 A1")

    memory = "A中".encode("utf-8") + bytes(1)
    assert memory == bytes.fromhex("41 E4 B8 AD 00")
    terminator = memory.index(0)
    assert terminator == 4 and 0x3000 + terminator == 0x3004
    assert len(memory[:terminator].decode("utf-8")) == 2

    calls, returns = trace_tri(3, 0x8000, 0x0900)
    assert calls == [(0x7FF0, 3, 0x0900), (0x7FE0, 2, 0x0318), (0x7FD0, 1, 0x0318)]
    assert returns == [(0x7FE0, 0x0318, 1), (0x7FF0, 0x0318, 3), (0x8000, 0x0900, 6)]
    outgoing = 0x8000 - 16
    argument = {outgoing: 9}
    inner = outgoing - 16
    assert (outgoing, inner, outgoing - inner) == (0x7FF0, 0x7FE0, 16)
    assert sum(range(1, 9)) + argument[inner + 16] == 45
    assert ((24 + 15) // 16) * 16 == 32

    pc, destination = 0x10018, 0x13F98
    assert destination - pc == 0x3F80
    high, low = split_signed_imm(destination - pc)
    assert (high, low) == (4, -128)
    assert pc + (high << 12) == 0x14018 and pc + (high << 12) + low == destination
    wrong_high, wrong_low = split_signed_imm(destination - (pc + 4))
    assert pc + (wrong_high << 12) + wrong_low == destination - 4

    # Treat every intervening write as invalidating the reservation in this scenario.
    counter, generation = 7, 0
    snapshots = {owner: (counter, generation) for owner in "AB"}
    states = []
    for owner in "ABB":
        if owner not in snapshots:
            snapshots[owner] = counter, generation
        observed, reserved_generation = snapshots.pop(owner)
        candidate = observed + 1
        succeeds = reserved_generation == generation
        if succeeds:
            counter = candidate
            generation += 1
        states.append((candidate, succeeds, counter))
    assert states == [(8, True, 8), (8, False, 8), (9, True, 9)]

    target = 0x4300 + 0x28
    assert jal_addresses(0x4000 + 0x14, target) == (788, 0x4018)
    assert target.to_bytes(8, byteorder="little") == bytes.fromhex("28 43 00 00 00 00 00 00")

    # Additional self-checks with different inputs.
    assert 0x5400 + 4 * 6 == 0x5418
    assert 0xA000 - 32 == 0x9FE0 and 0x9FE0 + 32 == 0xA000
    assert 0x2500 + (-2048) == 0x1D00 and split_signed_imm(0x1D00 - 0x2500) == (0, -2048)
    assert (0x8000 + 80, 0x8000 + 128, 128 - 80) == (0x8050, 0x8080, 48)
    assert jal_addresses(0x2400, 0x2360)[0] == -160


def main():
    # Compare branch conditions and track the next unread address.
    assert [min(*values) for values in [(9, 4), (-2, 8)]] == [4, -2]
    assert sum_trace([7, -3, 12], 0x1000) == ([0x1000, 0x1008, 0x1010, 0x1018], [7, 4, 16], 16)

    # Reconstruct the spill addresses and restore, including nested JAL.
    sp = 0x8000
    old_ra, bias = 0x900, 5
    new_sp, (bias_slot, ra_slot) = frame_layout(sp, 16, [0, 8])
    memory = {bias_slot: bias, ra_slot: old_ra}
    outer_pcs = [0x200 + offset for offset in range(0, 36, 4)]
    assert outer_pcs[-1] == 0x220
    assert (new_sp, bias_slot, ra_slot) == (0x7FF0, 0x7FF0, 0x7FF8)
    assert jal_addresses(outer_pcs[3], 0x400)[1] == 0x210
    assert (16 + memory[bias_slot], memory[ra_slot], new_sp + 16) == (21, 0x900, 0x8000)

    # Triangular sum from frames, signed split, link offset.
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
    check_expansion()
    print("architecture ch02b: loop state, calling frames, split immediates and relocations verified")


if __name__ == "__main__":
    main()
