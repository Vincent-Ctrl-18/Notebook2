"""独立复算物理层例题、自测和数值真题。"""

from fractions import Fraction
from itertools import combinations
from math import cos, isclose, log2, log10, pi, sin, sqrt


def channel_limits(bandwidth, states, snr_db):
    power_ratio = 10 ** (snr_db / 10)
    nyquist = 2 * bandwidth * log2(states)
    shannon = bandwidth * log2(1 + power_ratio)
    return power_ratio, nyquist, shannon, min(nyquist, shannon)


def async_rates(line_rate, payload_bits, parity_bits):
    frame_bits = 1 + payload_bits + parity_bits + 1
    chars = Fraction(line_rate, frame_bits)
    return chars, chars * payload_bits


def pcm_codes(samples):
    levels = tuple(Fraction(n, 2) for n in (1, 3, 5, 7))
    indexes = [min(range(len(levels)), key=lambda i: abs(levels[i] - value))
               for value in samples]
    quantized = tuple(levels[i] for i in indexes)
    errors = tuple(out - sample for out, sample in zip(quantized, samples))
    codes = tuple(f"{i:02b}" for i in indexes)
    return quantized, errors, codes


def differential_nrz(bits, trigger):
    """以低电平作为第一位之前的状态，并逐位记录输出。"""
    state = 0
    result = []
    for bit in bits:
        state ^= bit == trigger
        result.append("LH"[state])
    return "".join(result)


def manchester(bits, initial=None):
    if initial is None:
        return tuple("LH" if bit == "0" else "HL" for bit in bits)
    last = initial
    result = []
    for bit in bits:
        if bit == "0":
            last = 1 - last
        start = last
        last = 1 - start
        result.append("LH"[start] + "LH"[last])
    return tuple(result)


def ternary_marks(bits, mark):
    sign = -1
    output = []
    for bit in bits:
        if bit == mark:
            sign = -sign
            output.append(sign)
        else:
            output.append(0)
    return output


def zero_substitution(bits, kind, previous=-1):
    """按输入中的零段分组，标记正常脉冲和替换脉冲。"""
    limit = 8 if kind == "B8ZS" else 4
    output = []
    violations = []
    marks = 0
    index = 0
    while index < len(bits):
        if bits[index] == "1":
            previous = -previous
            output.append(previous)
            marks += 1
            index += 1
        elif bits[index:index + limit] == "0" * limit:
            if kind == "B8ZS":
                output.extend((0, 0, 0, previous, -previous, 0, -previous, previous))
            elif marks % 2:
                output.extend((0, 0, 0, previous))
                violations.append(previous)
            else:
                previous = -previous
                output.extend((previous, 0, 0, previous))
                violations.append(previous)
            marks = 0
            index += limit
        else:
            output.append(0)
            index += 1
    return output, violations


def sign_text(values):
    return "".join({-1: "-", 0: "0", 1: "+"}[value] for value in values)


def mlt3(bits, initial):
    cycle = (0, 1, 0, -1)
    position = initial
    output = []
    for bit in bits:
        position = (position + int(bit)) % len(cycle)
        output.append(cycle[position])
    return output


def quality(symbols, order, symbol_errors, bit_errors, signal, noise):
    bit_count = symbols * int(log2(order))
    ratio = signal / noise
    return (Fraction(symbol_errors, symbols), Fraction(bit_errors, bit_count),
            ratio, 10 * log10(ratio))


def fdm_width(channels, width, guard):
    return channels * width + (channels - 1) * guard


def normalized_dot(left, right):
    assert len(left) == len(right)
    return Fraction(sum(a * b for a, b in zip(left, right)), len(left))


def check_fourier():
    # 直接在原波形的 8192 个中点取样，数值积分第一谐波。
    bits = "01100010"
    samples_per_bit = 1024
    samples = len(bits) * samples_per_bit
    waves = [int(bit) for bit in bits for _ in range(samples_per_bit)]
    times = [(i + 0.5) / samples for i in range(samples)]
    sine = 2 / samples * sum(v * sin(2 * pi * t) for v, t in zip(waves, times))
    cosine = 2 / samples * sum(v * cos(2 * pi * t) for v, t in zip(waves, times))
    assert Fraction(sum(waves), samples) == Fraction(3, 8)
    assert isclose(sine, sqrt(2) / (2 * pi), abs_tol=1e-7)
    assert isclose(cosine, (1 - sqrt(2) / 2) / pi, abs_tol=1e-7)
    assert round(sine, 5) == 0.22508
    assert round(cosine, 5) == 0.09323

    first_interval = 2 / samples * sum(
        sin(2 * pi * t) for t in times if 1 / 8 < t < 3 / 8
    )
    assert isclose(first_interval, (cos(pi / 4) - cos(3 * pi / 4)) / pi, abs_tol=1e-7)

    # Each high-level subinterval spans one complete period of harmonic 8.
    for fn in (sin, cos):
        assert abs(sum(a * fn(16 * pi * t) for a, t in zip(waves, times)) / samples) < 1e-12


def check_decisions():
    # 穷举异常位置，沿每次检测的真实结果收缩候选。
    for size, groups, counts in ((8, 2, [4, 2, 1]), (27, 3, [9, 3, 1])):
        for abnormal in range(size):
            candidates = tuple(range(size))
            for remaining in counts:
                parts = [candidates[i:i + remaining]
                         for i in range(0, len(candidates), remaining)]
                assert len(parts) == groups
                candidates, = [part for part in parts if abnormal in part]
                assert len(candidates) == remaining
            assert candidates == (abnormal,)
        assert groups ** 2 < size <= groups ** 3
    assert log2(8) == 3
    assert round(log2(27), 3) == 4.755


def check_wired_codes():
    # 例题 2.8 的每一列都是按位重建。
    bits = "001101"
    marks = list(map(int, bits))
    assert marks == [0, 0, 1, 1, 0, 1]
    assert sign_text([2 * bit - 1 for bit in marks]) == "--++-+"
    assert tuple(("+0" if bit else "00") for bit in marks) == (
        "00", "00", "+0", "+0", "00", "+0"
    )
    assert tuple(("+" if bit else "-") + "0" for bit in marks) == (
        "-0", "-0", "+0", "+0", "-0", "+0"
    )
    assert differential_nrz(bits, "1") == "LLHLLH"
    assert differential_nrz(bits, "0") == "HLLLHH"
    assert manchester(bits) == ("LH", "LH", "HL", "HL", "LH", "HL")
    assert manchester(bits, 1) == ("LH", "LH", "HL", "LH", "LH", "HL")
    # The figures in the prose use independent inputs.
    assert manchester("1001") == ("HL", "LH", "LH", "HL")
    assert manchester("1001", 1) == ("HL", "HL", "HL", "LH")
    assert sign_text(mlt3("10101101", 0)) == "++00-00+"
    data_rate = 10_000_000
    half_bits = len("".join(manchester("1001")))
    assert Fraction(4, half_bits) == Fraction(1, 2)
    manchester_baud = Fraction(half_bits, 4) * data_rate
    assert manchester_baud == 20_000_000
    assert Fraction(1_000_000_000, data_rate) == 100
    assert Fraction(1_000_000_000) / manchester_baud == 50
    assert 1_000 * log2(4) == 2_000

    # 例题 2.9–2.10，含连续两组 HDB3 替换和 p.87 原波形。
    long_zero = "1" + "0" * 8 + "1" + "0" * 4
    assert sign_text(ternary_marks(long_zero, "1")) == "+00000000-0000"
    assert sign_text(ternary_marks(bits, "0")) == "+-00+0"
    b8zs, _ = zero_substitution(long_zero, "B8ZS")
    hdb3, violations = zero_substitution(long_zero, "HDB3")
    assert sign_text(b8zs) == "+000+-0-+-0000"
    assert sign_text(hdb3) == "+000+-00-+000+"
    assert violations == [1, -1, 1]
    assert Fraction(4, 5) == Fraction(80, 100)
    assert 100_000_000 * Fraction(5, 4) == 125_000_000
    assert Fraction(8, 10) == Fraction(80, 100)
    assert 1_000_000_000 * Fraction(10, 8) == 1_250_000_000
    assert sign_text(mlt3("01101101001101", 1)) == "+0--0++000-00+"


def check_multiplexing():
    assert fdm_width(3, 4000, 1000) == 14_000
    frame_time = Fraction(125, 10**6)
    frame_rate = 1 / frame_time
    e1_slots, e1_bits = 32, 8
    t1_slots, t1_speech, t1_slot_signal, t1_frame_sync = 24, 7, 1, 1
    assert frame_rate == 8000
    assert e1_slots * e1_bits == 256
    assert t1_slots * (t1_speech + t1_slot_signal) + t1_frame_sync == 193
    assert frame_rate * e1_slots * e1_bits == 2_048_000
    assert frame_rate * (t1_slots * (t1_speech + t1_slot_signal) + t1_frame_sync) == 1_544_000
    assert frame_time * 10**6 / e1_slots == Fraction("3.90625")
    assert frame_time * 10**6 / (e1_slots * e1_bits) == Fraction("0.48828125")
    assert frame_rate * (e1_slots - 2) * e1_bits == 1_920_000

    stm_levels = (1, 4, 16, 64, 256)
    stm1 = 9 * (9 + 261) * 8 * frame_rate
    assert stm1 == 155_520_000
    assert tuple(stm1 * level for level in stm_levels) == (
        155_520_000, 622_080_000, 2_488_320_000, 9_953_280_000, 39_813_120_000
    )
    assert tuple(51_840_000 * (3 * level) for level in stm_levels) == tuple(
        stm1 * level for level in stm_levels
    )
    assert len(range(1550, 1558)) * 2_500_000_000 == 20_000_000_000

    arriving = (("A1", "B1"), ("B2", "C1"), ("C2",), ("A2", "D1"))
    fixed = [tuple(next((item for item in batch if item[0] == user), None)
                   for user in "ABCD") for batch in arriving]
    assert fixed == [
        ("A1", "B1", None, None), (None, "B2", "C1", None),
        (None, None, "C2", None), ("A2", None, None, "D1"),
    ]
    statistical = [tuple(item for item in row if item is not None) for row in fixed]
    assert tuple(statistical) == arriving
    total = sum(map(len, fixed))
    useful = sum(map(len, statistical))
    assert (total, useful, Fraction(useful, total)) == (16, 7, Fraction(4375, 10000))

    assert divmod(useful, 2) == (3, 1)
    assert (useful + 1) // 2 == 4


def check_cdma():
    a = (-1, -1, -1, 1, 1, -1, 1, 1)
    b = (-1, -1, 1, -1, 1, 1, 1, -1)
    c = (-1, 1, -1, 1, 1, 1, -1, -1)
    d = (-1, 1, -1, -1, -1, -1, 1, -1)
    codes = (a, b, c, d)
    assert all(normalized_dot(left, right) == 0
               for left, right in combinations(codes, 2))
    assert all(normalized_dot(code, code) == 1 for code in codes)
    received = (-1, 1, -3, 1, -1, -3, 1, 1)
    assert [tuple(x * y for x, y in zip(code, received)) for code in codes] == [
        (1, -1, 3, 1, -1, 3, 1, 1),
        (1, -1, -3, -1, -1, -3, 1, -1),
        (1, 1, 3, 1, -1, -3, -1, -1),
        (1, 1, 3, -1, 1, 3, 1, -1),
    ]
    sent = tuple(normalized_dot(code, received) for code in codes)
    assert sent == (1, -1, 0, 1)
    assert tuple(sum(amplitude * chip for amplitude, chip in zip(sent, position))
                 for position in zip(*codes)) == received

    # A one-chip change preserves distinct codes but destroys orthogonality.
    short_a = (1, 1, 1, 1)
    for short_b, signal, cross in [((1, 1, -1, -1), (0, 0, 2, 2), 0),
                                   ((1, 1, -1, 1), (0, 0, 2, 0), Fraction(1, 2))]:
        assert normalized_dot(short_a, short_b) == cross
        assert tuple(x - y for x, y in zip(short_a, short_b)) == signal
        assert normalized_dot(short_a, signal) == 1 - cross
        assert normalized_dot(short_b, signal) == cross - 1


def check_examples():
    assert 300_000_000 / 15_000_000 == 20
    check_fourier()

    # Example 2.4a is an inverse question. Check both candidate widths.
    needed = [24_000 / (2 * log2(8)), 24_000 / log2(1 + 15)]
    assert needed == [4000, 6000]
    for width, limit in [(min(needed), 16_000), (max(needed), 24_000)]:
        assert isclose(channel_limits(width, 8, 10 * log10(15))[-1], limit)
    for marks, waveform in [(1, "-000-"), (2, "-+-00-"), (0, "-00-")]:
        pulses, violations = zero_substitution("1" * marks + "0000", "HDB3", previous=1)
        assert sign_text(pulses) == waveform and violations == [-1]

    assert 8000 * 8 == 16000 * 4 == 64000
    assert (2**8, 2**4) == (256, 16)
    assert 8000 < 2 * 6000 == 12000 < 16000

    # A disturbance shared by the two conductors cancels exactly.
    def delta(a, b):
        return (1 + a) - (-1 + b)

    assert delta(Fraction("0.3"), Fraction("0.3")) == 2
    assert delta(Fraction("0.3"), Fraction("0.1")) == Fraction("2.2")
    echo_us = Fraction(300, 300_000_000) * 10**6
    assert echo_us == 1 and echo_us / 10 == Fraction(1, 10)
    assert channel_limits(3000, 32, 30)[1] == 30_000
    assert round(channel_limits(3000, 32, 30)[3], 2) == 29901.68
    # Course slide p.91 orders QPSK by quadrant, not by time.
    qpsk = {(1, 1): "00", (-1, 1): "01", (-1, -1): "11", (1, -1): "10"}
    assert "".join(qpsk[pt] for pt in [(1, 1), (-1, 1), (-1, 1)]) == "000101"
    assert 4 * 4 == 2**4
    ratio, nyquist, shannon, joint = channel_limits(3000, 16, 30)
    assert (ratio, nyquist, round(shannon, 2), joint) == (1000, 24000, 29901.68, 24000)
    check_decisions()
    assert async_rates(9600, 8, 0) == (960, 7680)

    quantized, errors, codes = pcm_codes(tuple(map(Fraction, ("2.6", "4.3", "1.8", "3.4", "0.5", "3.8"))))
    assert quantized == (2.5, 3.5, 1.5, 3.5, 0.5, 3.5)
    assert errors == tuple(map(Fraction, ("-0.1", "-0.8", "-0.3", "0.1", "0", "-0.3")))
    assert codes == ("10", "11", "01", "11", "00", "11")
    assert "".join(codes) == "101101110011"
    assert 8000 * 8 == 64_000

    check_wired_codes()
    sequence = "00110110"
    groups = [sequence[i:i + 2] for i in range(0, len(sequence), 2)]
    amplitude_units = [int(group, 2) for group in groups]
    assert amplitude_units == [0, 3, 1, 2]
    assert [value + 1 for value in amplitude_units] == [1, 4, 2, 3]
    baud = 1 / Fraction(5, 10_000)
    assert (baud, baud * log2(4), baud * log2(16)) == (2000, 4000, 8000)
    assert 3400 - 300 == 3100
    assert quality(2000, 4, 3, 1 + 1 + 2, 50, 0.5) == (
        Fraction(15, 10000), Fraction(1, 1000), 100, 20
    )

    satellite_ms = Fraction(2 * 36_000, 300_000) * 1000
    assert (satellite_ms, 2 * satellite_ms) == (240, 480)
    check_multiplexing()
    check_cdma()


def check_self_tests():
    # Q4–Q7。
    baud = 1 / Fraction(125, 10**6)
    assert (baud, log2(8), baud * log2(8)) == (8000, 3, 24000)
    ratio, nyquist, shannon, joint = channel_limits(4000, 8, 20)
    assert (ratio, nyquist, round(shannon, 2), joint) == (100, 24000, 26632.85, 24000)
    assert async_rates(9600, 7, 1) == (960, 6720)

    quantized, errors, codes = pcm_codes(tuple(map(Fraction, ("0.1", "1.7", "2.3", "3.9"))))
    assert quantized == (0.5, 1.5, 2.5, 3.5)
    assert "".join(codes) == "00011011"
    assert errors[-1] == Fraction("-0.4")
    assert (2 * 3000) * log2(4) == 12000

    # Q8–Q10。
    bits = "01011"
    assert differential_nrz(bits, "1") == "LHHLH"
    assert differential_nrz(bits, "0") == "HHLLL"
    assert manchester(bits) == ("LH", "HL", "LH", "HL", "HL")
    assert manchester(bits, 0) == ("HL", "LH", "LH", "HL", "LH")
    b8zs, _ = zero_substitution("0" * 8, "B8ZS")
    assert sign_text(b8zs) == "000-+0+-"
    hdb3, violations = zero_substitution("000010000", "HDB3")
    assert sign_text(hdb3) == "+00+-000-"
    assert violations == [1, -1]
    assert Fraction(8, 10) == Fraction(80, 100)
    assert 80_000_000 * Fraction(10, 8) == 100_000_000
    assert sign_text(mlt3("1011011", 0)) == "++0--0+"

    # Q11–Q14。
    assert quality(1000, 4, 5, 6, 20, 0.2) == (
        Fraction(5, 1000), Fraction(3, 1000), 100, 20
    )
    assert fdm_width(5, 3000, 500) == 17000
    frames_per_second = Fraction(10**6, 125)
    assert frames_per_second * 2 * 8 == 128_000
    assert frames_per_second * 24 * 7 == 1_344_000

    s, t = (1, 1, -1, -1), (1, -1, 1, -1)
    received = (0, -2, 2, 0)
    assert normalized_dot(s, t) == 0
    assert (normalized_dot(s, received), normalized_dot(t, received)) == (-1, 1)
    assert tuple(b - a for a, b in zip(s, t)) == received
    assert len(s) * 2000 == 8000


def check_previous_exams():
    assert 2400 / log2(4) == 1200
    payload_rate = 25 * 2_000_000
    power_ratio = 10 ** (30 / 10)
    required_bandwidth = payload_rate / log2(1 + power_ratio)
    assert payload_rate == 50_000_000
    assert power_ratio == 1000
    assert round(required_bandwidth / 10**6, 4) == 5.0164
    assert 9600 / log2(8) == 3200


if __name__ == "__main__":
    check_examples()
    check_self_tests()
    check_previous_exams()
    print("物理层复算通过：例题，自测 Q4–Q14，3 道数值真题。")
