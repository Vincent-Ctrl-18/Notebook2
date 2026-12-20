"""Independent calculations for chapter 3 examples and exam exercises."""

from fractions import Fraction
from functools import reduce
from itertools import combinations, product
from operator import xor


def parse_counted_frames(stream):
    lengths = []
    offset = 0
    while offset < len(stream):
        length = stream[offset]
        if not 1 <= length <= len(stream) - offset:
            raise ValueError("invalid count")
        lengths.append(length)
        offset += length
    return lengths


def escape_bytes(payload, escaped, mask=0):
    result = []
    for byte in payload:
        if byte in escaped:
            result.extend((0x7D, byte ^ mask))
        else:
            result.append(byte)
    return tuple(result)


def unescape_bytes(payload, mask=0):
    values = iter(payload)
    return tuple(next(values) ^ mask if byte == 0x7D else byte for byte in values)


def stuff_bits(payload):
    result = []
    insertions = []
    consecutive = 0
    for position, bit in enumerate(payload, 1):
        result.append(bit)
        consecutive = consecutive + 1 if bit == "1" else 0
        if consecutive == 5:
            result.append("0")
            insertions.append(position)
            consecutive = 0
    return "".join(result), insertions


def unstuff_bits(payload):
    result = []
    consecutive = 0
    bits = iter(payload)
    for bit in bits:
        result.append(bit)
        consecutive = consecutive + 1 if bit == "1" else 0
        if consecutive == 5:
            if next(bits, None) != "0":
                raise ValueError("expected a stuffed zero")
            consecutive = 0
    return "".join(result)


def ones_complement_sum(values):
    total = sum(values)
    while total > 0xFFFF:
        total = (total & 0xFFFF) + (total >> 16)
    return total


def polynomial_remainder(bits, generator):
    working = list(map(int, bits))
    divisor = list(map(int, generator))
    for offset in range(len(working) - len(divisor) + 1):
        if working[offset]:
            for index, coefficient in enumerate(divisor):
                working[offset + index] ^= coefficient
    return "".join(map(str, working[-(len(divisor) - 1):]))


def hamming_group(word, weight):
    return tuple(bit for position, bit in enumerate(word, 1) if position & weight)


def syndrome(word):
    return reduce(
        xor, (position for position, bit in enumerate(word, 1) if bit == "1"), 0
    )


def encode_hamming_15_11(data):
    bits = iter(data)
    weights = (1, 2, 4, 8)
    word = ["0" if pos in weights else next(bits) for pos in range(1, 16)]
    for weight in weights:
        word[weight - 1] = str(hamming_group(word, weight).count("1") % 2)
    return "".join(word)


def flip_bit(word, position):
    offset = position - 1
    return word[:offset] + str(int(word[offset]) ^ 1) + word[offset + 1:]


def gf16_multiply(left, right):
    result = 0
    while right:
        if right & 1:
            result ^= left
        left <<= 1
        if left & 0b10000:
            left ^= 0b10011  # x^4 + x + 1
        right >>= 1
    return result


def gf16_evaluate(coefficients, x):
    value = 0
    for coefficient in coefficients:  # Highest power first.
        value = gf16_multiply(value, x) ^ coefficient
    return value


def rs_generator(roots):
    generator = [1]
    for root in roots:
        expanded = [0] * (len(generator) + 1)
        for index, coefficient in enumerate(generator):
            expanded[index] ^= coefficient
            expanded[index + 1] ^= gf16_multiply(coefficient, root)
        generator = expanded
    return generator


def rs_encode(message, generator):
    parity_count = len(generator) - 1
    working = [*message] + [0] * parity_count
    long_division = []
    for index in range(len(message)):
        leading = working[index]
        for shift, coefficient in enumerate(generator):
            working[index + shift] ^= gf16_multiply(leading, coefficient)
        long_division.append((leading, working[index:index + len(generator)]))
    return [*message, *working[-parity_count:]], long_division


def solve_gf16(matrix, targets):
    return [
        (first, second)
        for first, second in product(range(16), repeat=2)
        if all(
            gf16_multiply(row[0], first) ^ gf16_multiply(row[1], second) == target
            for row, target in zip(matrix, targets)
        )
    ]


def link_utilization(frame_bits, rate, prop_delay, ack_bits=0, processing=0, window=1):
    send_time = Fraction(frame_bits, rate)
    cycle = send_time + 2 * prop_delay + Fraction(ack_bits, rate) + 2 * processing
    return cycle, min(1, window * send_time / cycle)


def cyclic_window(start, length, modulus):
    return [(start + index) % modulus for index in range(length)]


def receive_frames(order, width, expected=0, modulus=8):
    buffered = set()
    delivered = []
    steps = []
    for seq in order:
        if seq in cyclic_window(expected, width, modulus):
            buffered.add(seq)
        while expected in buffered:
            buffered.remove(expected)
            delivered.append(expected)
            expected = (expected + 1) % modulus
        steps.append((expected, tuple(sorted(buffered)), tuple(delivered)))
    return steps


def gbn_exchange(events, modulus=8):
    """Track outstanding frames and both directions' next-expected ACK values."""
    pending = []
    confirmed = []
    next_send = expected = 0
    for direction, sequence, ack in events:
        if direction == "send":
            assert (sequence, ack) == (next_send, expected)
            pending.append((sequence, ack))
            assert len(pending) < modulus
            next_send = (next_send + 1) % modulus
        else:
            if sequence == expected:
                expected = (expected + 1) % modulus
            if pending:
                count = (ack - pending[0][0]) % modulus
                if count <= len(pending):
                    confirmed.extend(pending[:count])
                    del pending[:count]
    return confirmed, pending, next_send, expected


def check_framing_and_detection():
    # Examples 3.1–3.3 and Q2–Q5.
    frames = [5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 8, 1, 2, 3, 4, 5, 6, 7, 6, 1, 2, 3, 4, 5]
    assert parse_counted_frames(frames) == [5, 5, 8, 6]
    damaged = [*frames[:5], 8, *frames[6:]]
    assert parse_counted_frames(damaged[:13]) == [5, 8]
    assert damaged[13] == 3 and frames[10] == 8

    offset, trace = 0, []
    while offset < len(damaged):
        length = damaged[offset]
        trace.append((offset + 1, length))
        offset += length
    assert trace == [(1, 5), (6, 8), (14, 3), (17, 6), (23, 4)]
    assert len(damaged) == 24 < offset
    assert sum(a != b for a, b in zip("01", "00")) == 1
    assert sum(a != b for a, b in zip("01", "11")) == 1
    for matrix, row_errors, col_errors in [
        (((0, 1), (0, 0)), [1], [2]),
        (((1, 1), (0, 0)), [], [1, 2]),
        (((1, 1), (1, 1)), [], []),
    ]:
        assert [i for i, row in enumerate(matrix, 1) if sum(row) % 2] == row_errors
        assert [i for i, col in enumerate(zip(*matrix), 1) if sum(col) % 2] == col_errors

    flag, esc = 0x7E, 0x7D
    generic = (0x41, esc, flag, 0x42)
    encoded = (0x41, esc, esc, esc, flag, 0x42)
    assert escape_bytes(generic, {esc, flag}) == encoded
    assert unescape_bytes(encoded) == generic
    lesson_bits = "011111011111100011100010"
    assert stuff_bits(lesson_bits) == ("01111100111110100011100010", [6, 12])
    assert unstuff_bits("01111100111110100011100010") == lesson_bits
    assert stuff_bits("11111011111") == ("1111100111110", [5, 11])
    assert unstuff_bits("1111100111110") == "11111011111"

    assert "1011010".count("1") == 4
    assert "10110100".count("1") % 2 == 0
    assert "10110101".count("1") % 2 == 1
    codewords = ("0000000000", "0000011111", "1111100000", "1111111111")
    distances = [sum(a != b for a, b in zip(first, second)) for first, second in combinations(codewords, 2)]
    assert distances == [5, 5, 10, 10, 5, 5]
    truncated = "0000000111"
    assert [sum(a != b for a, b in zip(word, truncated)) for word in codewords] == [3, 2, 8, 7]

    lesson_words = [0xE666, 0xD555]
    assert sum(lesson_words) == 0x1BBBB
    assert ones_complement_sum(lesson_words) == 0xBBBC
    assert ones_complement_sum(lesson_words) ^ 0xFFFF == 0x4443
    assert ones_complement_sum([*lesson_words, 0x4443]) == 0xFFFF
    assert ones_complement_sum([0xFFFF, 1]) ^ 0xFFFF == 0xFFFE
    assert ones_complement_sum([0xFFFF, 1, 0xFFFE]) == 0xFFFF

    assert polynomial_remainder("101000110100000", "110101") == "01110"
    assert polynomial_remainder("101000110101110", "110101") == "00000"
    assert polynomial_remainder("110101000", "1011") == "111"
    assert polynomial_remainder("110101111", "1011") == "000"
    assert polynomial_remainder("110101110", "1011") == "001"
    assert polynomial_remainder("101100110000", "10011") == "0100"
    assert polynomial_remainder("101100110100", "10011") == "0000"

    assert [e for e, b in enumerate("110101"[::-1]) if b == "1"] == [0, 2, 4, 5]
    assert int("101000110100000", 2) ^ int("01110", 2) == int("101000110101110", 2)


def check_hamming_and_rs():
    # Examples 3.4–3.5 and Q6–Q7.
    word = encode_hamming_15_11("01011001101")
    assert word == "100110101001101"
    assert word[::-1] == "101100101011001"
    checks = [hamming_group(word, w).count("1") for w in (1, 2, 4, 8)]
    assert checks == [6, 2, 6, 4]
    received = flip_bit(word, 7)
    assert received == "100110001001101"
    assert [hamming_group(received, w).count("1") for w in (1, 2, 4, 8)] == [5, 1, 5, 4]
    for pos in range(1, 16):
        received = flip_bit(word, pos)
        assert syndrome(received) == pos
        assert flip_bit(received, syndrome(received)) == word
    assert syndrome("101100111010001"[::-1]) == 12
    assert min(r for r in range(8) if 8 + r + 1 <= 2**r) == 4

    double_error = flip_bit(flip_bit(word, 3), 5)
    assert [hamming_group(double_error, w).count("1") % 2 for w in (1, 2, 4, 8)] == [0, 1, 1, 0]
    assert syndrome(double_error) == syndrome(flip_bit(word, 6)) == 6
    mistaken = flip_bit(double_error, 6)
    assert syndrome(mistaken) == 0 and sum(i != j for i, j in zip(word, mistaken)) == 3

    assert [{(n - 1) // 4 + 1 for n in bits} for bits in [(1, 2, 3), (1, 5, 9)]] == [{1}, {1, 2, 3}]
    assert 13 ^ 2 == 15 and 13 ^ 3 == 14
    assert [rs_generator([1, 2, 4, 8][:i]) for i in range(1, 4)] == [
        [1, 1], [1, 3, 2], [1, 7, 14, 8]
    ]
    assert [gf16_multiply(13, c) for c in [1, 15, 3, 1, 12]] == [13, 7, 4, 13, 3]
    assert [gf16_multiply(5, c) for c in (9, 10, 2)] == [11, 4, 10]
    assert 11 ^ 1 == 10 and 4 ^ 9 == 13
    assert [gf16_multiply(14, c) for c in (13, 10, 2, 4)] == [10, 6, 15, 13]
    assert gf16_multiply(10, 2) == 7 and 10 ^ 7 == 13 and 2 ^ 4 == 6
    assert [15 - exponent for exponent in (2, 9)] == [13, 6]

    roots = [1, 2, 4, 8]
    message = list(range(1, 12))
    generator = rs_generator(roots)
    assert generator == [1, 15, 3, 1, 12]
    word, division = rs_encode(message, generator)
    assert [lead for lead, _ in division] == [1, 13, 7, 10, 1, 0, 12, 0, 2, 11, 1]
    assert division[:2] == [(1, [0, 13, 0, 5, 9]), (13, [0, 7, 1, 4, 5])]
    assert word[-4:] == [3, 3, 12, 12]
    assert [gf16_evaluate(word, root) for root in roots] == [0, 0, 0, 0]
    received = [1, 2, 3, 4, 5, 0, 7, 8, 9, 10, 11, 3, 7, 12, 12]
    syndromes = [gf16_evaluate(received, root) for root in roots]
    assert syndromes == [2, 10, 9, 1]
    s0, s1, s2, s3 = syndromes
    assert solve_gf16(((s1, s0), (s2, s1)), (s2, s3)) == [(14, 14)]
    locations = [(a, b) for a, b in combinations(range(1, 16), 2) if a ^ b == 14 and gf16_multiply(a, b) == 14]
    assert locations == [(4, 10)]
    powers_of_two = [1]
    for _ in range(14):
        powers_of_two.append(gf16_multiply(powers_of_two[-1], 2))
    assert powers_of_two[:10] == [1, 2, 4, 8, 3, 6, 12, 11, 5, 10]
    assert [powers_of_two.index(value) for value in locations[0]] == [2, 9]
    assert solve_gf16(((1, 1), (4, 10)), (s0, s1)) == [(4, 6)]
    for exponent, error in ((2, 4), (9, 6)):
        received[14 - exponent] ^= error
    assert received == word
    assert received[:11] == message
    parity_symbols = 544 - 514
    assert parity_symbols == 30 and parity_symbols // 2 == 15
    assert (514 * 10, 544 * 10) == (5140, 5440)


def check_protocols():
    # Examples 3.6–3.9, Q8–Q14, and timing / framing exam questions.
    first, duplicate, next_good = receive_frames([0, 0, 1], 1, modulus=2)
    assert (first[0], duplicate[0], next_good[0]) == (1, 1, 0)
    assert next_good[2] == (0, 1)
    assert link_utilization(1000, 1_000_000, Fraction(27, 100)) == (Fraction(541, 1000), Fraction(1, 541))
    assert link_utilization(1000, 1_000_000, Fraction(1, 500), ack_bits=100, processing=Fraction(1, 10000)) == (Fraction(53, 10000), Fraction(10, 53))

    # Example 3.7a. Compute each ACK time from its frame, then limit the next send
    # by both the end of the previous send and the ACK releasing a window slot.
    frame_time = Fraction(1, 1000)
    one_way = Fraction(2, 1000)
    ack_time = Fraction(200, 1_000_000)
    assert ack_time <= frame_time
    for ack_bits, minimum_window, utilizations in (
        (200, 6, (Fraction(5, 26), Fraction(25, 26), 1)),
        (0, 5, (Fraction(1, 5), 1, 1)),
    ):
        for window, expected in zip((1, 5, 6), utilizations):
            cycle, utilization = link_utilization(
                1000, 1_000_000, one_way, ack_bits=ack_bits, window=window
            )
            assert utilization == expected
            assert (minimum_window - 1) * frame_time < cycle <= minimum_window * frame_time
            send_starts = [Fraction(0)]
            for index in range(1, 3 * window + 1):
                next_start = send_starts[-1] + frame_time
                if index >= window:
                    data_received = send_starts[index - window] + frame_time + one_way
                    ack_received = data_received + Fraction(ack_bits, 1_000_000) + one_way
                    next_start = max(next_start, ack_received)
                send_starts.append(next_start)
            assert 3 * window * frame_time / send_starts[-1] == expected

    order = [0, 1, 3, 4, 5, 6, 2]
    go_back, selective = receive_frames(order, 1), receive_frames(order, 5, modulus=16)
    assert go_back[2] == (2, (), (0, 1))
    assert go_back[-1] == (3, (), (0, 1, 2))
    assert selective[-2] == (2, (3, 4, 5, 6), (0, 1))
    assert selective[-1] == (7, (), tuple(range(7)))
    short_order = [0, 1, 3, 4, 2]
    assert receive_frames(short_order, 1)[-1][2] == (0, 1, 2)
    assert receive_frames(short_order, 4)[-1][2] == (0, 1, 2, 3, 4)
    assert receive_frames([*range(8), 0], 1)[-1][2] == (*range(8), 0)
    assert receive_frames([*range(7), 0], 1)[-1][2] == tuple(range(7))
    assert set(cyclic_window(0, 5, 8)) & set(cyclic_window(5, 5, 8)) == {0, 1}
    assert not set(cyclic_window(0, 4, 8)) & set(cyclic_window(4, 4, 8))
    assert cyclic_window(6, 4, 8) == [6, 7, 0, 1]
    assert cyclic_window(6, (1 - 6) % 8, 8) == [6, 7, 0]
    assert receive_frames([3, 5, 4, 5, 6], 1, expected=3)[-1][2] == (3, 4, 5, 6)

    assert [cyclic_window(base, 4, 8) for base in (6, 0, 1)] == [
        [6, 7, 0, 1], [0, 1, 2, 3], [1, 2, 3, 4],
    ]
    assert [(ack - base) % 8 for base, ack in [(6, 0), (0, 0), (0, 1)]] == [2, 0, 1]
    for missing in (2, 3, 4):
        arrivals = [i for i in range(7) if i != missing]
        slow = receive_frames([*arrivals, *range(missing, 7)], 1, modulus=16)
        fast = receive_frames([*arrivals, missing], 5, modulus=16)
        assert slow[5][1] == () and fast[5][1] == tuple(range(missing + 1, 7))
        assert slow[6][0] == missing + 1 and fast[6][0] == 7
        assert len(slow) - len(fast) == 6 - missing
        assert slow[-1][2] == fast[-1][2] == tuple(range(7))

    # Two holes: releasing the prefix stops at the second missing frame.
    assert receive_frames([3, 5, 6, 2, 4], 5, expected=2, modulus=16) == [
        (2, (3,), ()), (2, (3, 5), ()), (2, (3, 5, 6), ()),
        (4, (5, 6), (2, 3)), (7, (), (2, 3, 4, 5, 6)),
    ]

    ppp = (0x7E, 0x7D, 0x03, 0x11, 0x13, 0x91, 0x93)
    escaped_ppp = (0x7D, 0x5E, 0x7D, 0x5D, 0x7D, 0x23, 0x7D, 0x31, 0x7D, 0x33, 0x7D, 0xB1, 0x7D, 0xB3)
    assert escape_bytes(ppp, set(ppp), 0x20) == escaped_ppp
    assert unescape_bytes(escaped_ppp, 0x20) == ppp
    assert unescape_bytes((0x7D, 0x5E, 0x7D, 0x5D, 0x7D, 0x23), 0x20) == (0x7E, 0x7D, 0x03)
    assert stuff_bits("01001111110001010") == ("010011111010001010", [9])
    assert unstuff_bits("010011111010001010") == "01001111110001010"
    assert sum((4, 4, 8, 16, 16)) // 8 == 6

    assert (1500 - 6, 1500 - 6 - 2) == (1494, 1492)

    assert 4_000 * 2 * Fraction(20, 1000) == 160
    assert link_utilization(160, 4_000, Fraction(20, 1000))[1] == Fraction(1, 2)
    assert stuff_bits("0101111100111111") == ("010111110001111101", [8, 15])
    assert unstuff_bits("01011111001111101") == "010111110111111"
    assert link_utilization(1000, 1_000_000, Fraction(1, 4), window=7)[1] == Fraction(7, 501)

    scene_a = [
        ("send", 0, 0), ("send", 1, 0), ("send", 2, 0), ("send", 3, 0),
        ("receive", 0, 1), ("send", 4, 1), ("receive", 1, 3), ("receive", 3, 3),
    ]
    confirmed, pending, next_send, expected = gbn_exchange(scene_a)
    assert confirmed == [(0, 0), (1, 0), (2, 0)]
    assert pending == [(3, 0), (4, 1)]
    assert [(seq, expected) for seq in cyclic_window(next_send, 7 - len(pending), 8)] == [
        (5, 2), (6, 2), (7, 2), (0, 2), (1, 2)
    ]
    scene_b = [
        ("send", 0, 0), ("send", 1, 0), ("send", 2, 0),
        ("receive", 0, 1), ("receive", 1, 2), ("send", 3, 2),
        ("send", 4, 2), ("receive", 2, 2),
    ]
    _, pending, _, expected = gbn_exchange(scene_b)
    assert [(seq, expected) for seq, _ in pending] == [(2, 3), (3, 3), (4, 3)]
    assert link_utilization(8_000, 100_000_000, Fraction(48, 100_000), ack_bits=8_000, window=7) == (
        Fraction(112, 100_000), Fraction(1, 2)
    )


if __name__ == "__main__":
    check_framing_and_detection()
    check_hamming_and_rs()
    check_protocols()
    print("NET-03 verified: framing, CRC, checksum, Hamming, RS, ARQ, and exam calculations")
