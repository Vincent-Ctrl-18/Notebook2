"""Recompute the paper exercises from chapter 8 using local data only."""

from collections import defaultdict
from math import comb, gcd


def feistel_states(block, keys):
    left, right = block
    states = [block]
    for key in keys:
        left, right = right, left ^ ((right + key) % 16)
        states.append((left, right))
    return states


def feistel_recover(block, keys):
    left, right = block
    for key in reversed(keys):
        left, right = right ^ ((left + key) % 16), left
    return left, right


def aes_product(left, right):
    result = 0
    while right:
        if right & 1:
            result ^= left
        left <<= 1
        if left & 0x100:
            left ^= 0x11B  # x^8 + x^4 + x^3 + x + 1
        right >>= 1
    return result


def aes_substitute(byte):
    inverse = 0 if byte == 0 else next(
        candidate for candidate in range(1, 256) if aes_product(candidate, byte) == 1
    )
    result = inverse ^ 0x63
    for shift in range(1, 5):
        result ^= ((inverse << shift) | (inverse >> (8 - shift))) & 0xFF
    return result


def aes_mix(column):
    matrix = (
        (2, 3, 1, 1),
        (1, 2, 3, 1),
        (1, 1, 2, 3),
        (3, 1, 1, 2),
    )
    result = []
    for row in matrix:
        combined = 0
        for factor, value in zip(row, column):
            combined ^= aes_product(factor, value)
        result.append(combined)
    return tuple(result)


def modular_power_trace(base, exponent, modulus):
    factor = base % modulus
    product = 1
    steps = []
    power = 1
    while power <= exponent:
        if exponent & power:
            product = product * factor % modulus
            steps.append((power, factor, product))
        factor = factor * factor % modulus
        power <<= 1
    return steps


def elliptic_add(first, second, a, p):
    # None represents the identity at infinity.
    if first is None:
        return second
    if second is None:
        return first
    x1, y1 = first
    x2, y2 = second
    if x1 == x2 and (y1 + y2) % p == 0:
        return None
    if first == second:
        slope = (3 * x1**2 + a) * pow(2 * y1, -1, p) % p
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (slope**2 - x1 - x2) % p
    return x3, (slope * (x1 - x3) - y1) % p


def elliptic_doublings(point, count, a, p):
    steps = [point]
    for _ in range(count - 1):
        steps.append(elliptic_add(steps[-1], steps[-1], a, p))
    return steps


def elliptic_multiply(scalar, point, a, p):
    accumulated = None
    doublings = elliptic_doublings(point, scalar.bit_length(), a, p)
    for index, double in enumerate(doublings):
        if scalar & (1 << index):
            accumulated = elliptic_add(accumulated, double, a, p)
    return accumulated


def bb84_sift(sender_bases, receiver_bases, values, disclosed):
    matched = [
        index for index, bases in enumerate(zip(sender_bases, receiver_bases), 1)
        if bases[0] == bases[1]
    ]
    remaining = "".join(values[index - 1] for index in matched if index not in disclosed)
    return matched, remaining


def check_symmetric_examples():
    # Examples 8.2–8.3 and Q3–Q4.
    assert feistel_states((6, 9), (3, 10)) == [(6, 9), (9, 10), (10, 13)]
    assert feistel_recover((10, 13), (3, 10)) == (6, 9)
    assert feistel_states((5, 3), (2, 7)) == [(5, 3), (3, 0), (0, 4)]
    assert feistel_recover((0, 4), (2, 7)) == (5, 3)

    # Trace the first round backward, then follow four AES rows by position.
    value = (9 + 3) % 16
    assert [format(n, "04b") for n in (9, value, 6 ^ value, (6 ^ value) ^ value)] == [
        "1001", "1100", "1010", "0110"
    ]
    rows = [list(range(i, 16, 4)) for i in range(4)]
    shifted = [row[i:] + row[:i] for i, row in enumerate(rows)]
    assert shifted == [[0, 4, 8, 12], [5, 9, 13, 1], [10, 14, 2, 6], [15, 3, 7, 11]]
    assert [row[0] for row in shifted] == [0x00, 0x05, 0x0A, 0x0F]

    assert aes_substitute(0x53) == 0xED
    row = (0x10, 0x20, 0x30, 0x40)
    assert row[2:] + row[:2] == (0x30, 0x40, 0x10, 0x20)
    assert aes_mix((0xD4, 0xBF, 0x5D, 0x30)) == (0x04, 0x66, 0x81, 0xE5)
    assert (aes_product(2, 0xD4), aes_product(3, 0xBF)) == (0xB3, 0xDA)
    assert 0xED ^ 0xA6 == 0x4B
    assert (8 * 6, 8 * 4, 8 * 6 + 4) == (48, 32, 52)
    assert comb(1000, 2) == 499_500


def check_rsa_and_dh_examples():
    # RSA examples 8.4 and Q5.
    p, q, e = 17, 11, 7
    n, phi = p * q, (p - 1) * (q - 1)
    private_exponent = pow(e, -1, phi)
    assert (n, phi, private_exponent) == (187, 160, 23)
    assert gcd(88, n) == 11
    assert modular_power_trace(88, e, n) == [
        (1, 88, 88), (2, 77, 44), (4, 132, 11)
    ]
    assert modular_power_trace(11, private_exponent, n) == [
        (1, 11, 11), (2, 121, 22), (4, 55, 88), (16, 154, 88)
    ]
    v_p, v_q = pow(11, private_exponent, p), pow(11, private_exponent, q)
    x_p, x_q = q * pow(q, -1, p), p * pow(p, -1, q)
    assert (v_p, v_q, x_p, x_q, (v_p * x_p + v_q * x_q) % n) == (3, 0, 154, 34, 88)
    for message in range(n):
        assert pow(pow(message, e, n), private_exponent, n) == message

    q5_modulus, q5_phi = 5 * 11, (5 - 1) * (11 - 1)
    q5_private = pow(3, -1, q5_phi)
    q5_ciphertext = pow(7, 3, q5_modulus)
    assert (q5_modulus, q5_phi, q5_private, q5_ciphertext) == (55, 40, 27, 13)
    assert pow(q5_ciphertext, q5_private, q5_modulus) == 7

    # D-H example 8.7 and Q7.
    assert [step[2] for step in modular_power_trace(3, 97, 353)] == [3, 67, 40]
    assert [step[2] for step in modular_power_trace(3, 233, 353)] == [3, 268, 102, 161, 248]
    assert [step[2] for step in modular_power_trace(248, 97, 353)] == [248, 343, 160]
    assert [step[2] for step in modular_power_trace(40, 233, 353)] == [40, 133, 161, 12, 160]
    assert (pow(5, 6, 23), pow(5, 15, 23)) == (8, 19)
    assert pow(19, 6, 23) == pow(8, 15, 23) == 2


def check_elliptic_curve_examples():
    # Examples 8.5–8.6 and Q6.
    roots = defaultdict(list)
    for y in range(11):
        roots[y**2 % 11].append(y)
    right_side = [(x**3 + x + 6) % 11 for x in range(11)]
    assert right_side == [6, 8, 5, 3, 8, 4, 8, 4, 9, 7, 4]
    finite_points = [(x, y) for x, remainder in enumerate(right_side) for y in roots[remainder]]
    assert finite_points == [
        (2, 4), (2, 7), (3, 5), (3, 6), (5, 2), (5, 9),
        (7, 2), (7, 9), (8, 3), (8, 8), (10, 2), (10, 9),
    ]
    assert len(finite_points) + 1 == 13
    assert (-4) % 11 == pow(8, -1, 11) == 7
    assert elliptic_add((2, 4), (2, 7), 1, 11) is None
    numerator, denominator = (3 * 2**2 + 1) % 11, 2 * 4
    slope = numerator * pow(denominator, -1, 11) % 11
    x3 = (slope**2 - 2 * 2) % 11
    y_crossing = (4 + slope * (x3 - 2)) % 11
    assert (numerator, denominator, slope, x3, y_crossing, -y_crossing % 11) == (2, 8, 3, 5, 2, 9)

    assert elliptic_add((2, 4), (2, 4), 1, 11) == (5, 9)
    assert elliptic_add((2, 4), (5, 9), 1, 11) == (8, 8)
    assert elliptic_add((8, 8), (8, 3), 1, 11) is None
    assert elliptic_multiply(13, (2, 4), 1, 11) is None

    generator, recipient_key, message = (0, 376), (201, 5), (562, 201)
    assert elliptic_doublings(generator, 9, -1, 751) == [
        (0, 376), (1, 376), (2, 373), (121, 39), (197, 107), (628, 149),
        (26, 439), (720, 181), (155, 558),
    ]
    assert elliptic_doublings(recipient_key, 9, -1, 751) == [
        (201, 5), (212, 501), (452, 473), (617, 602), (393, 41), (403, 218),
        (501, 596), (47, 416), (708, 521),
    ]
    first = elliptic_multiply(386, generator, -1, 751)
    mask = elliptic_multiply(386, recipient_key, -1, 751)
    second = elliptic_add(message, mask, -1, 751)
    assert first == (676, 558)
    assert mask == (239, 377)
    assert second == (385, 328)
    assert elliptic_add(second, (mask[0], -mask[1] % 751), -1, 751) == message
    assert (558**2 - (676**3 - 676 + 188)) % 751 == 0
    assert (558**2 - (677**3 - 677 + 188)) % 751 != 0

    # Independently check the recipient-side identity with a known private scalar.
    public = elliptic_multiply(5, generator, -1, 751)
    assert elliptic_multiply(5, first, -1, 751) == elliptic_multiply(386, public, -1, 751)


def check_quantum_key_sifting():
    # Example 8.12 and Q15. X represents the diagonal basis.
    assert bb84_sift("+X+X++X++", "++XX+XXX+", "011011100", {1, 4}) == (
        [1, 4, 5, 7, 9], "110"
    )
    assert bb84_sift("+X+X+", "+++XX", "10101", {3}) == ([1, 3, 4], "10")


def check_alarm_examples():
    actual = {"乙", "戊"}
    for alarms, correct, false, missed in [
        ({"甲", "乙", "丙"}, {"乙"}, {"甲", "丙"}, {"戊"}),
        ({"乙", "丁", "戊"}, {"乙", "戊"}, {"丁"}, set()),
    ]:
        assert len(alarms) == 3
        assert alarms & actual == correct
        assert alarms - actual == false
        assert actual - alarms == missed


if __name__ == "__main__":
    check_symmetric_examples()
    check_rsa_and_dh_examples()
    check_elliptic_curve_examples()
    check_quantum_key_sifting()
    check_alarm_examples()
    print("NET-08 verified: Feistel, AES operations, RSA, ECC, D-H, BB84 sifting and IDS labels")
