"""Verify the worked RV64I address, encoding, extension, and branch calculations."""
XLEN = 64
WORD_MASK = (1 << XLEN) - 1


def signed(bits, width):
    return int.from_bytes(
        (bits & ((1 << width) - 1)).to_bytes(width // 8, "little"),
        "little",
        signed=True,
    ) if width % 8 == 0 else (bits ^ (1 << (width - 1))) - (1 << (width - 1))


def r_type(opcode, rd, funct3, rs1, rs2, funct7):
    return (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode


def i_type(opcode, rd, funct3, rs1, immediate):
    return ((immediate & 0xFFF) << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode


def s_type(opcode, funct3, rs1, rs2, immediate):
    high, low = divmod(immediate % 4096, 32)
    return (high << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (low << 7) | opcode


def branch_type(rs1, rs2, displacement):
    bits = displacement % 8192
    packed = f"{bits:013b}"
    fields = packed[0] + packed[2:8] + f"{rs2:05b}{rs1:05b}000" + packed[8:12] + packed[1] + "1100011"
    return int(fields, 2)


def main():
    # 2.1: real byte addressing and little-endian signed reconstruction.
    base = 0x1000
    payload = b"".join(n.to_bytes(8, "little", signed=True) for n in (7, -3, 12))
    addresses = [base + 8 * i for i in range(3)]
    assert addresses == [0x1000, 0x1008, 0x1010]
    first, second = (int.from_bytes(payload[i:i + 8], "little", signed=True) for i in (0, 8))
    assert (first, second, first + second) == (7, -3, 4)
    assert (first + second).to_bytes(8, "little") == b"\x04" + b"\x00" * 7

    # 2.2: same payload with two loading interpretations.
    byte = b"\xEF"
    assert int.from_bytes(byte, "little") == 239
    lb = int.from_bytes(byte, "little", signed=True)
    assert lb == -17 and lb & WORD_MASK == 0xFFFFFFFFFFFFFFEF
    assert (0x12345678).to_bytes(4, "little").hex() == "78563412"

    # 2.3–2.4: pack the fields, then extract their values independently.
    sub = r_type(0x33, 9, 0, 20, 21, 0x20)
    assert sub == 0x415A04B3 and (sub >> 15) & 31 == 20
    assert r_type(0x33, 9, 0, 20, 21, 0) == 0x015A04B3
    assert i_type(0x13, 6, 0, 5, -24) == 0xFE828313
    store = s_type(0x23, 3, 5, 7, -16)
    assert store == 0xFE72B823
    store_imm = (((store >> 25) & 0x7F) << 5) | ((store >> 7) & 31)
    assert store_imm == 0xFF0 and signed(store_imm, 12) == -16

    load = 0x0282B303
    assert tuple((load >> shift) & mask for shift, mask in [(7, 31), (15, 31), (20, 4095), (12, 7), (0, 127)]) == (6, 5, 40, 3, 3)
    composed_little_endian = sum(byte * 256**offset for offset, byte in enumerate((0x78, 0x56, 0x34, 0x12)))
    assert composed_little_endian == 0x12345678
    jump = 0xFEDFF0EF
    imm = ((jump >> 31) << 20) | ((jump >> 12 & 255) << 12) | ((jump >> 20 & 1) << 11) | ((jump >> 21 & 1023) << 1)
    assert imm == 0x1FFFEC and signed(imm, 21) == -20
    assert (jump >> 7 & 31, jump & 127) == (1, 0x6F)

    # 2.5–2.6: bits and branch displacement.
    status = 0xB76C
    assert (status % 256, status // 256 % 16, status // 32768 % 2) == (108, 7, 1)
    pc, target = 0x100, 0x10C
    assert branch_type(8, 0, target - pc) == 0x00040663
    assert [pc + (target - pc if condition else 4) for condition in (True, False)] == [0x10C, 0x104]

    # Q1–Q9.
    assert 0x3000 + 3 * (64 // 8) == 0x3018
    word = 0x80000000
    assert signed(word, 32) & WORD_MASK == 0xFFFFFFFF80000000
    assert word & WORD_MASK == 0x0000000080000000
    assert signed(0b10000000, 8) == -128 and 0b10000000 == 128
    assert (0x407F0001).to_bytes(4, "little").hex(" ") == "01 00 7f 40"
    assert i_type(0x13, 5, 0, 5, -1) == 0xFFF28293
    assert (0x1234).to_bytes(2, "little")[0] == 0x34
    assert WORD_MASK >> 1 == 0x7FFFFFFFFFFFFFFF
    assert (signed(WORD_MASK, XLEN) >> 1) & WORD_MASK == WORD_MASK
    assert signed(WORD_MASK, XLEN) < 1 < WORD_MASK
    assert (0x200 - 0x214, 0x214 + 4) == (-20, 0x218)
    print("architecture ch02: RV64I encoding, byte loads, branch and bit manipulations verified")


if __name__ == "__main__":
    main()
