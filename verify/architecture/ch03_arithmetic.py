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


def main():
    # 3.1–3.2: full adder state, then check the mathematical signed results.
    result, trace = full_add(7, 3, 4)
    assert result == 0b1010 and trace == [(0, 1), (1, 1), (0, 1), (1, 0)]
    wrapped, trace = full_add(0b1111, 1, 4)
    assert wrapped == 0 and trace[-1][-1] == 1
    assert full_add(5, (-7) % 16, 4)[0] == (-2) % 16 == 0b1110
    assert (-(-8)) % 16 == 0b1000

    # 3.3–3.4: accumulate selected columns and reconstruct quotient digits.
    terms = [13 * (1 << i) for i in range(4) if 11 >> i & 1]
    assert terms == [13, 26, 104] and sum(terms) == 143 == 0b10001111
    assert sum(terms) % 16 == 0b1111
    assert long_divide(13, 3, 4) == ((4, 1), [(0, 1), (1, 0), (0, 0), (0, 1)])
    q = int(Fraction(-13, 3))
    assert (q, -13 - 3 * q) == (-4, -1)

    # 3.5–3.6: numerical binary32 check and exact toy ties-to-even rounding.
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
    print("architecture ch03: integer traces, binary32 layout and rounding verified")


if __name__ == "__main__":
    main()
