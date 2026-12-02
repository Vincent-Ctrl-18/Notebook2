"""Recompute the hardware arithmetic and processor timelines in the textbook readings."""

from fractions import Fraction
from struct import pack, unpack


def multiply_shift_left(a, b, width):
    result = 0
    products = []
    for _ in range(width):
        if b & 1:
            result += a
        products.append(result)
        a <<= 1
        b >>= 1
    return result, products


def multiply_shared_register(a, b, width):
    register = b
    middle = []
    for _ in range(width):
        if register & 1:
            register += a << width
        middle.append(register)
        register >>= 1
    return register, middle


def divide_shared_register(dividend, divisor, width):
    quotient_register = dividend
    remainder = 0
    trace = []
    mask = (1 << width) - 1
    for _ in range(width):
        upper_bit = quotient_register >> (width - 1)
        candidate = 2 * remainder + upper_bit
        trial = candidate - divisor
        remainder = trial if trial >= 0 else candidate
        quotient_register = ((quotient_register << 1) & mask) | int(trial >= 0)
        trace.append((upper_bit, candidate, trial, remainder, quotient_register))
    return (quotient_register, remainder), trace


def round_to_step(value, step):
    return round(value / step) * step


def binary32(value):
    return unpack(">f", pack(">f", value))[0]


def verify_arithmetic():
    result, sums = multiply_shift_left(11, 13, 4)
    assert sums == [11, 11, 55, 143]
    assert result == 143
    result, before_shift = multiply_shared_register(11, 13, 4)
    assert before_shift == [0xBD, 0x5E, 0xDF, 0x11F]
    assert [value >> 1 for value in before_shift] == [0x5E, 0x2F, 0x6F, 0x8F]
    assert result == 143
    for a in range(16):
        for b in range(16):
            assert multiply_shift_left(a, b, 4)[0] == a * b
            assert multiply_shared_register(a, b, 4)[0] == a * b

    operands = (0b0110, 0b0101, 0b0011)
    a, b, c = operands
    bit_sum = a ^ b ^ c
    bit_carry = ((a & b) | (b & c) | (a & c)) << 1
    assert (bit_sum, bit_carry) == (0b0000, 0b1110)
    assert bit_sum + bit_carry == sum(operands)

    result, trail = divide_shared_register(14, 3, 4)
    assert result == (4, 2)
    assert trail == [
        (1, 1, -2, 1, 0b1100),
        (1, 3, 0, 0, 0b1001),
        (1, 1, -2, 1, 0b0010),
        (0, 2, -1, 2, 0b0100),
    ]
    for dividend in range(16):
        for divisor in range(1, 16):
            assert divide_shared_register(dividend, divisor, 4)[0] == divmod(dividend, divisor)
    assert 2 * (-2 + 3) + 1 - 3 == 2 * (-2) + 1 + 3 == 0
    quotient = int(Fraction(-14, 3))
    assert (quotient, -14 - quotient * 3) == (-4, -2)

    aligned = (Fraction(13, 8), Fraction(9, 8) / 4)
    exact_sum = (aligned[0] - aligned[1]) * 8
    assert exact_sum == Fraction(43, 4)
    assert round_to_step(exact_sum, 1) == 11

    exact_product = -(Fraction(14, 8) * 4) * (Fraction(12, 8) / 2)
    assert exact_product == Fraction(-21, 4)
    rounded_product = round_to_step(exact_product, Fraction(1, 2))
    assert rounded_product == -5
    assert rounded_product + 5 == 0
    assert exact_product + 5 == Fraction(-1, 4)
    assert 8 * 10 % 32 == 16

    rows = (10, 20, 30, 40)
    rows = tuple(value + a_value * 2 for value, a_value in zip(rows, (1, 2, 3, 4)))
    assert rows == (12, 24, 36, 48)
    rows = tuple(value + a_value * 3 for value, a_value in zip(rows, (4, 0, 1, 2)))
    assert rows == (24, 24, 39, 54)
    large = binary32(2**25)
    assert binary32(binary32(large + 1) - large) == 0
    assert binary32(binary32(large - large) + 1) == 1


def start_accumulators(chains, clocks, latency):
    ready_at = [0] * chains
    instructions = []
    for clock in range(clocks):
        for index, ready in enumerate(ready_at):
            if ready <= clock:
                instructions.append((clock, index))
                ready_at[index] = clock + latency
                break
    return instructions


def verify_processor():
    old_pc = 0x100
    current_pc = old_pc + 4
    x6 = 0x200
    address = x6 + 16
    memory = {0x210: 37}
    assert (current_pc, address, memory[address]) == (0x104, 0x210, 37)
    next_pc = current_pc + 4
    assert current_pc + 12 == 0x110
    assert next_pc + 12 == 0x114

    counts = (100, 60, 120, 20)
    cycles = sum(count * cost for count, cost in zip(counts, (5, 4, 4, 3)))
    assert cycles == 1280
    assert Fraction(cycles, sum(counts)) == Fraction(64, 15)
    assert Fraction(cycles * 220, 1000) == Fraction("281.6")
    assert Fraction(sum(counts) * 900, 1000) == 270
    assert round(Fraction(270_000, cycles), 2) == Fraction("210.94")

    operations_per_packet = (2, 1, 2)
    assert Fraction(sum(operations_per_packet), len(operations_per_packet)) == Fraction(5, 3)
    load_packet, consumer_packet = 1, 3
    load_mem_end = load_packet + 3
    consumer_ex_start = consumer_packet + 2
    assert (load_mem_end, consumer_ex_start) == (4, 5)
    assert load_mem_end < consumer_ex_start

    ready_at = (8, 9, 5, 6)
    commit_times = []
    for ready in ready_at:
        earliest = commit_times[-1] + 1 if commit_times else 0
        commit_times.append(max(ready, earliest))
    assert commit_times == [8, 9, 10, 11]

    assert start_accumulators(1, 8, 4) == [(0, 0), (4, 0)]
    assert start_accumulators(4, 8, 4) == [(clock, clock % 4) for clock in range(8)]


def verify_arithmetic_exercises():
    # Examples 3.1 and 3.2: multiply and divide one bit at a time.
    result, partials = multiply_shift_left(0b1001, 0b0110, 4)
    assert partials == [0, 18, 54, 54]
    assert result == 0b00110110
    result, trail = divide_shared_register(0b1101, 0b0011, 4)
    assert result == divmod(13, 3) == (4, 1)
    assert trail == [
        (1, 1, -2, 1, 0b1010),
        (1, 3, 0, 0, 0b0101),
        (0, 0, -3, 0, 0b1010),
        (1, 1, -2, 1, 0b0100),
    ]
    assert [row[4] & 1 for row in trail] == [0, 1, 0, 0]

    # Q1: carry-save addition.
    a, b, c = 0b1100, 0b1010, 0b0011
    sum_bits = a ^ b ^ c
    shifted_carry = ((a & b) | (b & c) | (a & c)) << 1
    assert (sum_bits, shifted_carry, sum_bits + shifted_carry) == (0b00101, 0b10100, 0b11001)

    # Q2: toy 4-bit significand, both products lie in [1, 2) before subtraction.
    operand, subtrahend = Fraction(5, 4), Fraction(3, 2)
    exact_product = operand * operand
    rounded_product = round_to_step(exact_product, Fraction(1, 8))
    assert (exact_product, rounded_product) == (Fraction(25, 16), Fraction(3, 2))
    assert (rounded_product - subtrahend, exact_product - subtrahend) == (0, Fraction(1, 16))

    # Q3–Q5: lanes and integer division toward zero.
    lane_sums = [a + b for a, b in [(250, 10), (20, 15)]]
    assert [value & 255 for value in lane_sums] == [4, 35]
    assert [min(value, 255) for value in lane_sums] == [255, 35]
    assert [left + col * 3 for left, col in zip((2, 0, 5, 9), (1, 4, 2, 0))] == [5, 12, 11, 9]
    quotient = int(Fraction(-13, 3))
    assert (quotient, -13 - quotient * 3) == (-4, -1)


def verify_processor_exercises():
    # Example 4.1: instruction-mix timing.
    loads, arithmetic = 10, 6
    multiple_cycles = loads * 5 + arithmetic * 4
    single_cycles = loads + arithmetic
    assert (multiple_cycles, single_cycles) == (74, 16)
    multiple_time, single_time = multiple_cycles * 90, single_cycles * 410
    assert (multiple_time, single_time, multiple_time - single_time) == (6660, 6560, 100)

    # Example 4.2: commit only from the head of the ROB.
    ready_at = [6, 8, 4, 5]
    committed = []
    for cycle in range(4, 11):
        if ready_at[0] <= cycle:
            committed.append(cycle)
            ready_at.pop(0)
    assert not ready_at and committed == [6, 8, 9, 10]

    # Q2–Q4: the consumer packet, simultaneous registers, and the accumulator schedule.
    load_mem_end = 1 + 3
    earliest_consumer = next(packet for packet in range(2, 5) if packet + 2 > load_mem_end)
    assert (load_mem_end, earliest_consumer) == (4, 3)
    registers = {"a": 4, "b": 9}
    pending = {"a": registers["b"], "b": registers["a"]}
    registers.update(pending)
    assert registers == {"a": 9, "b": 4}
    assert start_accumulators(3, 6, 3) == [(0, 0), (1, 1), (2, 2), (3, 0), (4, 1), (5, 2)]


if __name__ == "__main__":
    verify_arithmetic()
    verify_processor()
    verify_arithmetic_exercises()
    verify_processor_exercises()
    print("textbook ch03–04: arithmetic samples and processor timing verified")
