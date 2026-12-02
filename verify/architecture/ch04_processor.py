"""Recompute state updates and CPU time in the processor chapter."""



def signed(value, width):
    """Interpret a width-bit integer as two's complement."""
    sign = 1 << (width - 1)
    return value - (1 << width) if value & sign else value


def immediate(word, layout):
    """Decode the split immediate fields of the supported RV64I formats."""
    if layout == "I":
        return signed(word >> 20, 12)
    if layout == "S":
        return signed(((word >> 25) << 5) | ((word >> 7) & 31), 12)
    if layout == "B":
        bits = (
            ((word >> 31) << 12)
            | (((word >> 7) & 1) << 11)
            | (((word >> 25) & 63) << 5)
            | (((word >> 8) & 15) << 1)
        )
        return signed(bits, 13)
    if layout == "J":
        bits = (
            ((word >> 31) << 20)
            | (((word >> 12) & 255) << 12)
            | (((word >> 20) & 1) << 11)
            | (((word >> 21) & 1023) << 1)
        )
        return signed(bits, 21)
    raise ValueError(layout)


def execute(word, pc, registers, memory):
    """Run one instruction of the chapter's aligned RV64I teaching subset."""
    opcode = word & 127
    rd = (word >> 7) & 31
    funct3 = (word >> 12) & 7
    rs1 = (word >> 15) & 31
    rs2 = (word >> 20) & 31
    funct7 = word >> 25
    left, right = registers[rs1], registers[rs2]
    mask = (1 << 64) - 1
    next_pc = (pc + 4) & mask
    result = None
    if opcode == 0x33 and funct3 == 0 and funct7 in (0, 0x20):
        result = left - right if funct7 else left + right
    elif opcode == 0x13 and funct3 == 0:
        result = left + immediate(word, "I")
    elif opcode in (0x03, 0x23) and funct3 == 3:
        address = (left + immediate(word, "I" if opcode == 0x03 else "S")) & mask
        if address % 8:
            raise ValueError("unaligned data address for this model")
        if opcode == 0x03:
            result = memory[address]
        else:
            memory[address] = right
    elif opcode == 0x63 and funct3 == 0:
        if left == right:
            next_pc = (pc + immediate(word, "B")) & mask
    elif opcode == 0x6F:
        result = next_pc
        next_pc = (pc + immediate(word, "J")) & mask
    elif opcode == 0x67 and funct3 == 0:
        result = next_pc
        next_pc = (left + immediate(word, "I")) & (mask - 1)
    else:
        raise ValueError(f"unsupported word 0x{word:08x}")

    if next_pc % 4:
        raise ValueError("unaligned instruction address without C extension")
    if result is not None and rd:
        registers[rd] = result & mask
    return next_pc


def assemble_example():
    """Assemble the literal program in example 4.4b before decoding it."""
    def addi(rd, rs1, imm):
        return ((imm & 0xFFF) << 20) | (rs1 << 15) | (rd << 7) | 0x13

    def beq(rs1, rs2, offset):
        halfwords = offset // 2
        return (
            ((halfwords & (1 << 11)) << 20)
            | ((halfwords & (1 << 10)) >> 3)
            | ((halfwords & 0x3F0) << 21)
            | ((halfwords & 0xF) << 8)
            | (rs2 << 20) | (rs1 << 15) | 0x63
        )

    words = [
        addi(5, 0, 512), addi(6, 0, 7), addi(7, 0, 9),
        (7 << 20) | (6 << 15) | (9 << 7) | 0x33,
        (9 << 20) | (5 << 15) | (3 << 12) | (8 << 7) | 0x23,
        (8 << 20) | (5 << 15) | (3 << 12) | (10 << 7) | 0x03,
        beq(9, 10, 8), addi(10, 0, 0),
        (6 << 21) | (1 << 7) | 0x6F,
        addi(11, 10, 1), beq(0, 0, 12),
        addi(10, 10, 2),
        (1 << 15) | 0x67,
    ]
    return dict(enumerate(words, start=0x100 // 4))


def check_datapath():
    registers, memory = [0] * 32, {0x208: 0}
    program = assemble_example()
    pc = 0x100
    snapshots = []
    while pc in range(0x100, 0x134, 4) and len(snapshots) < 13:
        instruction_pc = pc
        pc = execute(program[pc // 4], pc, registers, memory)
        snapshots.append(
            (instruction_pc, pc, registers[1], registers[9], registers[10], registers[11], memory[0x208])
        )
    assert snapshots == [
        (0x100, 0x104, 0, 0, 0, 0, 0),
        (0x104, 0x108, 0, 0, 0, 0, 0),
        (0x108, 0x10C, 0, 0, 0, 0, 0),
        (0x10C, 0x110, 0, 16, 0, 0, 0),
        (0x110, 0x114, 0, 16, 0, 0, 16),
        (0x114, 0x118, 0, 16, 16, 0, 16),
        (0x118, 0x120, 0, 16, 16, 0, 16),
        (0x120, 0x12C, 0x124, 16, 16, 0, 16),
        (0x12C, 0x130, 0x124, 16, 18, 0, 16),
        (0x130, 0x124, 0x124, 16, 18, 0, 16),
        (0x124, 0x128, 0x124, 16, 18, 19, 16),
        (0x128, 0x134, 0x124, 16, 18, 19, 16),
    ]
    assert registers[0] == 0
    registers[5], registers[6] = 28, 11
    execute(0x406283B3, 0, registers, memory)
    execute(0xFFB38413, 4, registers, memory)
    assert (registers[7], registers[8]) == (17, 12)
    registers[4], registers[5] = 9, 14
    assert registers[4] + registers[5] == 23
    execute(0x00520033, 0, registers, memory)
    execute(0x00700513, 4, registers, memory)
    assert (registers[0], registers[10]) == (0, 7)
    assert immediate(0xFE92BC23, "S") == -8
    assert immediate(0xFE418AE3, "B") == -12
    assert immediate(0x018000EF, "J") == 24
    registers[3] = registers[4] = 8
    assert execute(0xFE418AE3, 0x120, registers, memory) == 0x114
    assert execute(0x018000EF, 0x200, registers, memory) == 0x218
    assert registers[1] == 0x204
    registers[5] = 0x179
    assert execute(0xFFC282E7, 0x130, registers, memory) == 0x174
    assert registers[5] == 0x134
    assert execute(0x014000EF, 0x40, registers, memory) == 0x54
    assert registers[1] == 0x44
    assert immediate(0xFE003E23, "S") == -4


def check_path_delays():
    # Stage arrival = latest required input followed by the local delay.
    pc = 25
    inst = pc + 180
    register_read = inst + 90
    imm = control = inst + 55
    ld_right = max(imm, control) + 20
    add_right = max(register_read, control) + 20
    ld_addr = max(register_read, ld_right, control) + 130
    add_result = max(register_read, add_right, control) + 130
    load_data = max(ld_addr, control) + 210
    ld_end = max(load_data, control) + 25 + 20
    add_end = max(add_result, control) + 25 + 20
    target, sequential = max(pc, imm) + 55, pc + 35
    compare = register_read + 40
    branch_select = max(compare, control) + 10
    branch_end = max(target, sequential, branch_select) + 20 + 15
    assert (ld_right, add_right, ld_addr, add_result) == (280, 315, 425, 445)
    assert (target, sequential, compare, branch_select) == (315, 60, 335, 345)
    assert (ld_end, add_end, branch_end) == (680, 490, 380)
    assert max(ld_end, add_end, branch_end) == 680
    assert max(210, 260, 280) + 70 + 15 == 365


def check_sequential_state():
    mask = 0xF

    def mux(a, b, select):
        a_path, b_path = a & (mask * (1 - select)), b & (mask * select)
        return a_path, b_path, a_path | b_path

    assert mux(0b1010, 0b0110, 0) == (10, 0, 10)
    assert mux(0b1010, 0b0110, 1) == (0, 6, 6)
    assert mux(0b1100, 0b0011, 0)[1:] == (0, 12)
    assert (3 - 1).bit_length() == 2
    launch_min, launch_max = 12, 25
    logic_min, logic_max = 9, 90
    setup, hold, period = 15, 24, 140
    assert launch_max + logic_max + setup == 130
    assert launch_min + logic_min - hold == -3
    fixed_delay = hold - launch_min - logic_min
    assert (
        period - (launch_max + logic_max + fixed_delay + setup),
        launch_min + logic_min + fixed_delay - hold,
    ) == (7, 0)

    # Track the one memory port and values carried in the temporary registers.
    ports = []
    pc, register, base = 0x100, 3, 0x200
    memory = {0x208: 21}
    for layout in ("LD", "SD"):
        schedule = ("IF", "ID", "EX", "MEM", "WB") if layout == "LD" else ("IF", "ID", "EX", "MEM")
        for stage in schedule:
            action = None
            if stage == "IF":
                action = ("fetch", pc)
                pc += 4
            elif stage == "ID":
                offset, store_data = (8 if layout == "LD" else 16), register
            elif stage == "EX":
                alu_out = base + offset
            elif stage == "MEM" and layout == "LD":
                action = ("read", alu_out)
                mdr = memory[alu_out]
            elif stage == "MEM":
                action = ("write", alu_out)
                memory[alu_out] = store_data
            elif stage == "WB":
                register = mdr
            ports.append(action)
    assert [(i + 1, port) for i, port in enumerate(ports) if port] == [
        (1, ("fetch", 0x100)), (4, ("read", 0x208)),
        (6, ("fetch", 0x104)), (9, ("write", 0x210)),
    ]
    assert pc == 0x108 and register == memory[0x210] == 21


def main():
    check_datapath()
    check_path_delays()
    check_sequential_state()
    value = 7
    rows = []
    for enabled in [True, False, True]:
        proposed = (value + 1) & 0xF
        value = proposed if enabled else value
        rows.append((proposed, value))
    assert rows == [(8, 8), (9, 8), (9, 9)]
    assert (8 + 13, 0x100 + 4) == (21, 0x104)
    memory = {0x210: 42, 0x218: 0}
    base = 0x200
    x9 = memory[base + 16]
    memory[base + 24] = x9
    assert (base + 16, base + 24, x9, memory[0x218]) == (0x210, 0x218, 42, 42)
    assert [0x120 - 12 if 9 == right else 0x120 + 4 for right in (9, 8)] == [0x114, 0x124]
    delays = (180, 110, 170, 220, 70)
    mix = ((20, 5), (60, 4), (20, 3))
    assert 100 * sum(delays) == 75000
    assert sum(count * cycles for count, cycles in mix) * 240 == 96000
    assert [11, 25][1] == 25
    assert (4 + 5, 0 & (4 + 5), 0x20 + 4) == (9, 0, 0x24)
    assert 0x240 - 8 == 0x238 and 0x80 + 20 == 0x94
    assert max((350, 500)) == 500 and 4 * 250 == 1000


if __name__ == "__main__":
    main()
