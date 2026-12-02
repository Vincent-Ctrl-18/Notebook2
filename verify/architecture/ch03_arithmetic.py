"""Check finite-width integer arithmetic and both real and toy binary floats."""
from fractions import Fraction
import math
import struct


def full_add(a, b, width):
    carry = 0
    trace = []
    for bit in range(width):
        x, y = (a >> bit) & 1, (b >> bit) & 1
        out = x ^ y ^ carry
        carry = (x & y) | ((x | y) & carry)
        trace.append((out, carry))
    return sum(out << bit for bit, (out, _) in enumerate(trace)), trace


def long_divide(dividend, divisor, width):
    remainder = 0
    quotient = 0
    trace = []
    for bit in range(width - 1, -1, -1):
        digit, remainder = divmod(2 * remainder + (dividend >> bit & 1), divisor)
        quotient = 2 * quotient + digit
        trace.append((digit, remainder))
    return (quotient, remainder), trace


def binary32_bits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def binary32_value(word):
    return struct.unpack(">f", struct.pack(">I", word))[0]


def round4_around_one(value):
    # Representable neighbors in [1, 2] are k/8; round Fraction is ties-to-even.
    assert 1 <= value <= 2
    return Fraction(round(value * 8), 8)


def signed(bits, width):
    return bits - (1 << width) if bits & (1 << (width - 1)) else bits


def narrow_multiplier(multiplicand, multiplier, width):
    high, low = 0, multiplier
    trace = []
    for _ in range(width):
        digit = low & 1
        combined = ((high + digit * multiplicand) << width) + low
        shifted = combined >> 1
        high, low = divmod(shifted, 1 << width)
        trace.append((digit, combined, shifted))
    return shifted, trace


def restoring_divider(dividend, divisor, width):
    remainder, quotient = 0, dividend
    mask = (1 << width) - 1
    trace = []
    for _ in range(width):
        shifted = (remainder << 1) | (quotient >> (width - 1))
        trial = shifted - divisor
        digit = int(trial >= 0)
        remainder = trial if digit else shifted
        quotient = ((quotient << 1) & mask) | digit
        trace.append((shifted, trial, remainder, digit, quotient))
    return (quotient, remainder), trace


def round4(value):
    """Round to four significant bits with an unrestricted exponent."""
    if not value:
        return Fraction(0)
    sign = -1 if value < 0 else 1
    value = abs(value)
    scale = Fraction(1)
    while value < scale:
        scale /= 2
    while value >= 2 * scale:
        scale *= 2
    step = scale / 8
    return sign * round(value / step) * step


def rv_signed_divrem(dividend, divisor, width):
    if divisor == 0:
        return -1, dividend
    if dividend == -(1 << (width - 1)) and divisor == -1:
        return dividend, 0
    quotient = int(Fraction(dividend, divisor))
    return quotient, dividend - divisor * quotient


def check_expansion():
    # 3.3–3.4: carry generation, and the same subtraction interpreted twice.
    a, b = 0b1011, 0b0110
    generate = [(a & b) >> bit & 1 for bit in range(4)]
    propagate = [(a ^ b) >> bit & 1 for bit in range(4)]
    assert generate == [0, 1, 0, 0] and propagate == [1, 0, 1, 1]
    assert 16 * int(propagate[3] and propagate[2] and generate[1]) + 1 == a + b
    assert full_add(a, b, 4) == (1, [(1, 0), (0, 1), (0, 1), (0, 1)])
    assert signed(a, 4) + signed(b, 4) == 1
    a, b = 0b1110, 0b0111
    result, trace = full_add(a, (-b) % 16, 4)
    assert (result, trace[-1][1]) == (7, 1) and a > b
    assert signed(a, 4) - signed(b, 4) == -9 and signed(a, 4) < signed(b, 4)

    # 3.6–3.7: both halves of the accumulator, then both interpretations.
    assert narrow_multiplier(13, 15, 4) == (
        195, [(1, 0xDF, 0x6F), (1, 0x13F, 0x9F), (1, 0x16F, 0xB7), (1, 0x187, 0xC3)]
    )
    for lhs in range(16):
        for rhs in range(16):
            assert narrow_multiplier(lhs, rhs, 4)[0] == lhs * rhs
    signed_product = signed(0b1101, 4) * signed(0b0101, 4)
    unsigned_product = 0b1101 * 0b0101
    assert (signed_product % 256, unsigned_product) == (0xF1, 0x41)
    assert (signed_product % 16, unsigned_product % 16) == (1, 1)

    # 3.9: trace restoring the remainder and sign rules of RV64 M.
    assert restoring_divider(14, 5, 4) == (
        (2, 4),
        [(1, -4, 1, 0, 0b1100), (3, -2, 3, 0, 0b1000), (7, 2, 2, 1, 1), (4, -1, 4, 0, 2)],
    )
    for dividend in range(16):
        for divisor in range(1, 16):
            assert restoring_divider(dividend, divisor, 4)[0] == divmod(dividend, divisor)
    assert [
        rv_signed_divrem(a, b, 64) for a, b in [(14, 4), (-14, 4), (14, -4), (-14, -4)]
    ] == [(3, 2), (-3, -2), (-3, 2), (3, -2)]
    assert rv_signed_divrem(17, 0, 64) == (-1, 17)
    assert signed(((1 << 32) - 1) // 1, 32) == -1

    # 3.11: binary32 gradual underflow, zero sign and NaN.
    max_subnormal = binary32_value(0x007FFFFF)
    min_normal = binary32_value(0x00800000)
    assert min_normal == 2.0**-126 and min_normal - max_subnormal == 2.0**-149
    assert max_subnormal == (2**23 - 1) * 2.0**-149
    assert binary32_bits(max_subnormal + binary32_value(1)) == 0x00800000
    neg_zero = binary32_value(0x80000000)
    assert neg_zero == 0 and math.copysign(1.0, neg_zero) == -1
    assert math.isnan(binary32_value(0x7FC00000))
    assert binary32_bits(2.0**-150) == 0

    # 3.13–3.14: exact fractions, then rounding once at the result's scale.
    cancellation = Fraction(1) - Fraction(7, 8)
    assert cancellation == Fraction(1, 8) == round4(cancellation)
    assert round4(1 + Fraction(3, 64)) == round4(1 + Fraction(1, 16)) == 1
    assert round4(1 + Fraction(9, 128)) == Fraction(9, 8)
    product = Fraction(11, 8) * Fraction(5, 8)
    assert product == Fraction(55, 64) and round4(product) == Fraction(7, 8)
    fused_product = Fraction(9, 8) ** 2
    assert fused_product == Fraction(81, 64)
    assert round4(round4(fused_product) - Fraction(5, 4)) == 0
    assert round4(fused_product - Fraction(5, 4)) == Fraction(1, 64)

    # Q12–Q15.
    assert signed(0b1101, 4) * 6 % 256 == 0xEE and 13 * 6 == 0x4E
    assert 0xEE % 16 == 0x4E % 16 == 14
    assert round4(Fraction(31, 16)) == 2
    assert binary32_bits(3 * 2.0**-150) == 0x00000002
    assert int(Fraction(-(2**63), -1)) == 2**63
    assert rv_signed_divrem(-(2**63), -1, 64) == (-(2**63), 0)


def main():
    # 3.1–3.2: full adder state, then check the mathematical signed results.
    result, trace = full_add(7, 3, 4)
    assert result == 0b1010 and trace == [(0, 1), (1, 1), (0, 1), (1, 0)]
    wrapped, trace = full_add(0b1111, 1, 4)
    assert wrapped == 0 and trace[-1][-1] == 1
    assert full_add(5, (-7) % 16, 4)[0] == (-2) % 16 == 0b1110
    assert (-(-8)) % 16 == 0b1000

    # 3.5, 3.8: accumulate selected columns and reconstruct quotient digits.
    terms = [13 * (1 << i) for i in range(4) if 11 >> i & 1]
    assert terms == [13, 26, 104] and sum(terms) == 143 == 0b10001111
    assert sum(terms) % 16 == 0b1111
    assert long_divide(13, 3, 4) == ((4, 1), [(0, 1), (1, 0), (0, 0), (0, 1)])
    q = int(Fraction(-13, 3))
    assert (q, -13 - 3 * q) == (-4, -1)

    # 3.10, 3.12: numerical binary32 check and exact toy ties-to-even rounding.
    word = binary32_bits(-6.75)
    assert word == 0xC0D80000
    assert (word >> 31, word >> 23 & 255, word & ((1 << 23) - 1)) == (1, 129, 0b1011 << 19)
    assert binary32_value(word) == -6.75
    result = Fraction(5, 4) + Fraction(3, 16)
    assert result == Fraction(23, 16)
    assert round4_around_one(result) == Fraction(3, 2)

    grid = Fraction(1, 10) * 2**27
    assert grid == Fraction(67108864, 5) and round(grid) == 13421773
    assert binary32_bits(0.1) == 0x3DCCCCCD
    assert Fraction(binary32_value(0x3DCCCCCD)) == Fraction(round(grid), 2**27) > Fraction(1, 10)

    # Q1–Q11.
    assert full_add(7, 1, 4)[0] == 0b1000 and 7 + 1 > 7
    assert full_add(8, 15, 4)[0] == 0b0111 and -8 - 1 < -8
    assert divmod(9 * 6, 16) == (0b0011, 0b0110) and 9 * 6 == 0b00110110
    assert long_divide(14, 3, 4) == ((4, 2), [(0, 1), (1, 0), (0, 1), (0, 2)])
    q = int(Fraction(-14, 4))
    assert (q, -14 - 4 * q) == (-3, -2)
    assert binary32_value(0x3FC00000) == 1.5
    assert binary32_value(1) == 2.0**-149
    assert math.isinf(binary32_value(0x7F800000)) and binary32_value(0x7F800000) > 0
    assert math.isnan(binary32_value(0x7F800001))
    assert round4_around_one(Fraction(17, 16)) == 1
    big = 2**24
    rounded = binary32_value(binary32_bits(big + 1))
    assert rounded == big and rounded - big == 0 and (big - big) + 1 == 1
    assert binary32_value(0x3F800001) - binary32_value(0x3F800000) == 2.0**-23

    # 3.6: compare whole-word carry, independent lanes, and unsigned saturation.
    pixels, adjustments = bytes((0, 250)), bytes((0, 10))
    packed = int.from_bytes(pixels, "big") + int.from_bytes(adjustments, "big")
    lane_sums = [pixel + adjustment for pixel, adjustment in zip(pixels, adjustments)]
    assert packed.to_bytes(2, "big") == bytes((1, 4))
    assert bytes(value & 255 for value in lane_sums) == bytes((0, 4))
    assert bytes(min(value, 255) for value in lane_sums) == bytes((0, 255))

    check_expansion()
    print("architecture ch03: integer traces, binary32 layout and rounding verified")


if __name__ == "__main__":
    main()
