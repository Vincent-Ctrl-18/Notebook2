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


def branch_type(rs1, rs2, displacement, funct3=0):
    bits = displacement % 8192
    packed = f"{bits:013b}"
    fields = packed[0] + packed[2:8] + f"{rs2:05b}{rs1:05b}{funct3:03b}" + packed[8:12] + packed[1] + "1100011"
    return int(fields, 2)


def u_type(opcode, rd, high20):
    return ((high20 & 0xFFFFF) << 12) | (rd << 7) | opcode


def decode_branch(word):
    bits = ((word >> 31) << 12) | ((word >> 7 & 1) << 11)
    bits |= ((word >> 25 & 63) << 5) | ((word >> 8 & 15) << 1)
    return signed(bits, 13)


def jump_type(rd, displacement):
    bits = displacement & ((1 << 21) - 1)
    bits_by_field = f"{bits:021b}"
    fields = (
        bits_by_field[0] + bits_by_field[10:20] + bits_by_field[9]
        + bits_by_field[1:9] + f"{rd:05b}1101111"
    )
    return int(fields, 2)


def addw(first, second):
    return signed(first + second, 32) & WORD_MASK


def verify_loop(words):
    start_pc = 0x200
    instructions = b"".join(word.to_bytes(4, "little") for word in words)
    data = b"".join(value.to_bytes(8, "little", signed=True) for value in (7, -3, 12))
    registers = [0] * 32
    registers[5:7] = [0x1000, len(data) // 8]
    pc = start_pc
    steps, reads, states = 0, [], []
    while pc < start_pc + len(instructions):
        assert pc >= start_pc and pc % 4 == 0 and steps < 15
        position = pc - start_pc
        word = int.from_bytes(instructions[position:position + 4], "little")
        opcode = word & 127
        rd, rs1, rs2 = ((word >> shift) & 31 for shift in (7, 15, 20))
        immediate = signed(word >> 20, 12)
        next_pc = pc + 4
        if opcode == 0x03:
            assert word >> 12 & 7 == 3
            address = registers[rs1] + immediate
            offset = address - 0x1000
            assert 0 <= offset <= len(data) - 8
            registers[rd] = int.from_bytes(data[offset:offset + 8], "little", signed=True)
            reads.append(address)
        elif opcode == 0x33:
            assert word >> 12 & 7 == word >> 25 == 0
            registers[rd] = (registers[rs1] + registers[rs2]) & WORD_MASK
        elif opcode == 0x13:
            assert word >> 12 & 7 == 0
            registers[rd] = (registers[rs1] + immediate) & WORD_MASK
        else:
            assert opcode == 0x63 and word >> 12 & 7 == 1
            if registers[rs1] != registers[rs2]:
                next_pc = pc + decode_branch(word)
            states.append((registers[5], registers[6], registers[7], next_pc))
        pc = next_pc
        steps += 1
    assert steps == 15 and pc == 0x214
    assert states == [(0x1008, 2, 7, 0x200), (0x1010, 1, 4, 0x200), (0x1018, 0, 16, 0x214)]
    assert reads == [0x1000, 0x1008, 0x1010]
    assert instructions[16:20].hex(" ").upper() == "E3 18 03 FE"


def verify_extended_examples():
    # 2.7: round to a 4096-byte multiple and reassemble the constant.
    wanted = 0x12345CDE
    low = signed(wanted & 0xFFF, 12)
    high = (wanted - low) // 4096
    assert (low, high) == (-802, 0x12346)
    lui = u_type(0x37, 12, high)
    addi = i_type(0x13, 12, 0, 12, low)
    assert (lui, addi) == (0x12346637, 0xCDE60613)
    assert signed(lui & 0xFFFFF000, 32) + signed(addi >> 20, 12) == wanted
    assert ((high - 1) << 12) + low == 0x12344CDE

    # 2.8: the bases for the jump displacement and the return PC differ.
    pc, destination = 0x44000, 0x49C34
    displacement = destination - pc
    high = (displacement + 2048) // 4096
    low = displacement - high * 4096
    assert (displacement, high, low) == (0x5C34, 6, -972)
    auipc, jalr = u_type(0x17, 5, high), i_type(0x67, 1, 0, 5, low)
    assert (auipc, jalr) == (0x00006297, 0xC34280E7)
    intermediate = pc + signed(auipc & 0xFFFFF000, 32)
    assert intermediate == 0x4A000
    assert ((intermediate + signed(jalr >> 20, 12)) & ~1, pc + 8) == (destination, 0x44008)

    # 2.9–2.10: the very same input bit pattern can undergo different filling.
    a, b = 0x7FFFFFFF, 1
    assert a + b == 0x0000000080000000
    assert addw(a, b) == 0xFFFFFFFF80000000
    loaded = (a + b).to_bytes(4, "little")
    assert int.from_bytes(loaded, "little") == 0x0000000080000000
    assert int.from_bytes(loaded, "little", signed=True) & WORD_MASK == 0xFFFFFFFF80000000
    n = 1 << 63
    srai = i_type(0x13, 9, 5, 5, 0b010000 * 64 + 40)
    srli = i_type(0x13, 9, 5, 5, 40)
    assert (srai, srli) == (0x4282D493, 0x0282D493)
    assert ((srai >> 20) & 63, srai >> 26) == (40, 0b010000)
    assert n >> 40 == 0x0000000000800000
    assert (signed(n, 64) >> 40) & WORD_MASK == 0xFFFFFFFFFF800000
    assert n >> (68 % 64) == 0x0800000000000000
    assert (signed(n, 64) >> (68 % 64)) & WORD_MASK == 0xF800000000000000

    # 2.11–2.12: separately encode, decode, and execute the backward branch.
    backwards = branch_type(6, 0, 0x104 - 0x114, funct3=1)
    assert backwards == 0xFE0318E3 and decode_branch(backwards) == -16
    assert (0x114 + 4, 0x114 + decode_branch(backwards)) == (0x118, 0x104)
    assert jump_type(1, 0x228 - 0x200) == 0x028000EF
    assert (0x200 + 4, jump_type(1, -20)) == (0x204, 0xFEDFF0EF)
    words = [
        i_type(0x03, 8, 3, 5, 0),
        r_type(0x33, 7, 0, 7, 8, 0),
        i_type(0x13, 5, 0, 5, 8),
        i_type(0x13, 6, 0, 6, -1),
        backwards,
    ]
    assert words == [0x0002B403, 0x008383B3, 0x00828293, 0xFFF30313, 0xFE0318E3]
    verify_loop(words)

    # 2.13: model the actual store through a little-endian byte array.
    memory = bytearray.fromhex("78 56 34 12 AA BB CC DD")
    register_bytes = (0xCAFE0201).to_bytes(8, "little")
    memory[2:4] = register_bytes[:2]
    assert memory.hex(" ").upper() == "78 56 01 02 AA BB CC DD"
    assert int.from_bytes(memory[:4], "little") == 0x0000000002015678
    assert int.from_bytes(memory[4:], "little", signed=True) & WORD_MASK == 0xFFFFFFFFDDCCBBAA
    assert int.from_bytes(memory, "little") == 0xDDCCBBAA02015678
    assert i_type(0x13, 0, 0, 0, 0) == 0x00000013

    # Q10–Q15.
    assert (lui & 127, lui >> 7 & 31, lui >> 12) == (0x37, 12, 0x12346)
    assert signed(lui & 0xFFFFF000, 32) == 0x12346000
    assert (0x1000 + signed(0xFFFFF000, 32), 0x1000 + 4) == (0, 0x1004)
    b_format_max = decode_branch(branch_type(0, 0, 4094))
    assert b_format_max == 4094 and b_format_max % 4 == 2
    assert max(offset for offset in range(b_format_max + 1) if offset % 4 == 0) == 4092
    assert decode_branch(branch_type(0, 0, -4096)) == -4096
    assert addw(0xABCD0000FFFFFFFF, 2) == 1
    lui_value = signed(0x80000000, 32) & WORD_MASK
    assert lui_value == 0xFFFFFFFF80000000
    assert (lui_value - 2048, addw(lui_value, -2048)) == (0xFFFFFFFF7FFFF800, 0x000000007FFFF800)
    indirect_target = 0x1003 & ~1
    assert indirect_target == 0x1002 and indirect_target % 4 == 2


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

    # 2.5: comparing signed values through a subtraction sign can overflow.
    a, b = 1 << 63, 1
    assert signed(a, XLEN) < b < a
    assert (a - b) & WORD_MASK == 0x7FFFFFFFFFFFFFFF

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
    verify_extended_examples()
    print("architecture ch02: RV64I encoding, byte loads, branch and bit manipulations verified")


if __name__ == "__main__":
    main()
