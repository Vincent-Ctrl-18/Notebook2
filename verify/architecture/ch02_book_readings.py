"""Recheck the numeric examples and execute the printed sorting assembly."""

from collections import defaultdict
from pathlib import Path
import re


DOCS = Path(__file__).resolve().parents[2] / "docs" / "architecture"
MASK64 = (1 << 64) - 1


def read_sort_program():
    """Read the two specific code blocks included on the teaching page."""
    source = (DOCS / "book02-c-system.md").read_text(encoding="utf-8")
    labels = {}
    instructions = []
    for block in re.findall(r"~~~asm\n(.*?)\n~~~", source, re.S):
        if "sort32:" not in block and "swap_left:" not in block:
            continue
        for line in block.splitlines():
            line = line.split("#", 1)[0].strip()
            if line.endswith(":"):
                labels[line[:-1]] = len(instructions)
            elif line:
                instructions.append(line.split(None, 1))
    return labels, instructions


def run_sort(values):
    """Execute the documented aligned-address subset on the array and stack."""
    labels, instructions = read_sort_program()
    saved_registers = {"s0": 71, "s1": 72, "s2": 73, "s3": 74}
    registers = defaultdict(int, saved_registers)
    base, stack_top = 0x2000, 0x4000
    registers.update(a0=base, a1=len(values), sp=stack_top, ra=len(instructions))
    memory = {base + 4 * i: value for i, value in enumerate(values)}
    swaps = []
    pc = labels["sort32"]

    def snapshot():
        return tuple(memory[base + 4 * i] for i in range(len(values)))

    for _ in range(3000):
        if pc == len(instructions):
            break
        opcode, operands = instructions[pc]
        operands = [operand.strip() for operand in operands.split(",")]
        target = operands[0]
        current, pc = pc, pc + 1
        if opcode == "add":
            registers[target] = registers[operands[1]] + registers[operands[2]]
        elif opcode == "addi":
            registers[target] = registers[operands[1]] + int(operands[2])
        elif opcode == "slli":
            registers[target] = registers[operands[1]] << int(operands[2])
        elif opcode in {"beq", "bge", "bgeu"}:
            left, right = registers[target], registers[operands[1]]
            if opcode == "bgeu":
                left &= MASK64
                right &= MASK64
            if (left == right if opcode == "beq" else left >= right):
                pc = labels[operands[2]]
        elif opcode == "jal":
            if target != "zero":
                registers[target] = pc
                assert registers["sp"] % 16 == 0
            pc = labels[operands[1]]
        else:
            offset, register = re.fullmatch(r"(-?\d+)\((\w+)\)", operands[1]).groups()
            if opcode == "jalr":
                assert (target, offset, register) == ("zero", "0", "ra")
                if current < labels["sort32"]:
                    swaps.append((registers["s2"], registers["s3"], snapshot()))
                pc = registers["ra"]
                continue
            address = int(offset) + registers[register]
            if opcode in {"lw", "sw"}:
                assert address % 4 == 0 and base <= address < base + 4 * len(values)
            else:
                assert address % 8 == 0 and registers["sp"] <= address < stack_top
            if opcode in {"lw", "ld"}:
                registers[target] = memory[address]
            else:
                assert opcode in {"sw", "sd"}
                memory[address] = registers[target]
    else:
        raise AssertionError("the printed assembly did not return")

    assert registers["sp"] == stack_top
    assert all(registers[key] == value for key, value in saved_registers.items())
    assert registers["ra"] == len(instructions)
    return snapshot(), swaps


def verify_assembly_and_addresses():
    final, swaps = run_sort([7, -2, 4, -2])
    assert final == (-2, -2, 4, 7)
    assert swaps == [
        (1, 1, (-2, 7, 4, -2)),
        (2, 2, (-2, 4, 7, -2)),
        (3, 3, (-2, 4, -2, 7)),
        (3, 2, (-2, -2, 4, 7)),
    ]
    for values in ([], [4], [4, -1, 9, -2, 0], [3, 3], [2**31 - 1, -(2**31)]):
        assert run_sort(values)[0] == tuple(sorted(values))

    pc, target = 0x10000, 0x18ABC
    distance = target - pc
    upper, low_bits = divmod(distance + 2048, 4096)
    signed_low = low_bits - 2048
    assert (distance, upper, signed_low) == (0x8ABC, 9, -1348)
    assert (pc + upper * 4096 + signed_low) & ~1 == target
    assert pc + 8 == 0x10008

    indices = [0x4000 + 4 * i for i in range(3)]
    pointers = list(range(0x4000, 0x400C, 4))
    assert indices == pointers == [0x4000, 0x4004, 0x4008]
    assert (0x2000 + 2 * 4 - 4, 0x2000 + 2 * 4) == (0x2004, 0x2008)
    assert list(range(0x5000, 0x5000 + 3 * 8, 8)) == [0x5000, 0x5008, 0x5010]


def verify_atomic_and_java_traces():
    count = 10
    observations = {"甲": count, "乙": count}
    for old in observations.values():
        count = old + 1
    assert count == 11

    # A succeeds and invalidates B's reservation for this trace.
    count, reservations = 10, {"甲", "乙"}
    assert "甲" in reservations
    count = count + 1
    reservations.clear()
    assert count == 11 and "乙" not in reservations
    reservations.add("乙")
    new_value = (count + 1) & ((1 << 32) - 1)
    assert "乙" in reservations and new_value == 12

    stack = []
    array = [7, -2, 4]
    stack.append(array)
    stack.append(1)
    assert stack == [array, 1]
    index, reference = stack.pop(), stack.pop()
    stack.append(reference[index])
    assert stack == [-2]
    stack.append(1)
    right, left = stack.pop(), stack.pop()
    stack.append(left + right)
    assert stack.pop() == -1 and not stack


def verify_isa_examples():
    assert -2 < 3 and ((-2) & ((1 << 32) - 1)) > 3
    assert 6 + 5 + 5 + 5 + 5 + 6 == 7 + 5 + 5 + 3 + 5 + 7 == 32
    assert 0x1000 + (3 << 2) == 0x100C
    assert (0x2000 - 16, 0x2000 - 16 + 8) == (0x1FF0, 0x1FF8)
    word = 0xFFFFFFFF
    a64 = word
    rv64 = (word - (1 << 32)) & MASK64
    assert (a64, rv64) == (0x00000000FFFFFFFF, 0xFFFFFFFFFFFFFFFF)

    opcode, modrm, sib, disp = bytes.fromhex("8B 44 B7 0C")
    mode, dest, source = modrm >> 6, (modrm >> 3) & 7, modrm & 7
    scale, index, base = 1 << (sib >> 6), (sib >> 3) & 7, sib & 7
    assert (opcode, mode, dest, source) == (0x8B, 1, 0, 4)
    assert (scale, index, base) == (4, 6, 7)
    assert 0x1000 + 3 * scale + disp == 0x1018
    assert 5 * 4 == 20 and 3 * 2 + 2 * 4 == 14

    a, b = [[1, 2], [3, 4]], [[5, 6], [7, 8]]
    partials = []
    for row in a:
        for column in zip(*b):
            values = [left * right for left, right in zip(row, column)]
            partials.append((values[0], sum(values)))
    assert partials == [(5, 19), (6, 22), (15, 43), (18, 50)]


def verify_c_system_exercises():
    # Examples 2.1 and 2.2: two updates and an external call.
    count = 20
    reads = [count, count]
    for read in reads:
        count = read + 1
    assert count == 21

    count, reservations = 20, {"A", "B"}
    assert "A" in reservations
    count = reads[0] + 1
    reservations.clear()
    assert count == 21 and "B" not in reservations
    reads[1] = count
    reservations.add("B")
    assert "B" in reservations
    count = reads[1] + 1
    assert count == 22

    instruction_pc, target = 0x20000, 0x25ABC
    offset = target - instruction_pc
    upper, remainder = divmod(offset + 2048, 4096)
    signed_low = remainder - 2048
    assert (offset, upper, signed_low) == (0x5ABC, 6, -1348)
    assert (instruction_pc + 4096 * upper + signed_low) & ~1 == target
    assert instruction_pc + 2 * 4 == 0x20008

    # Q3–Q5: sorting, pointer iteration, and JVM stack.
    final, swaps = run_sort([4, 1, 3])
    assert final == (1, 3, 4)
    assert swaps == [(1, 1, (1, 4, 3)), (2, 2, (1, 3, 4))]

    pointer, reads = 0x3000, []
    for _ in range(3):
        reads.append(pointer)
        pointer += 4
    assert (reads, pointer) == ([0x3000, 0x3004, 0x3008], 0x300C)

    stack = [[9, 5, 7], 2]
    index, reference = stack.pop(), stack.pop()
    stack.append(reference[index])
    assert stack == [7]
    stack.append(3)
    right, left = stack.pop(), stack.pop()
    stack.append(left + right)
    assert stack == [10]


def verify_isa_comparison_exercises():
    # Examples 2.1 and 2.2: x86 operand and row-major matrix addresses.
    opcode, modrm, sib, displacement = bytes.fromhex("8B 44 B7 FC")
    assert (opcode, modrm >> 6, (modrm >> 3) & 7, modrm & 7) == (0x8B, 1, 0, 4)
    scale, index, base = 1 << (sib >> 6), (sib >> 3) & 7, sib & 7
    assert (scale, index, base) == (4, 6, 7)
    signed_displacement = int.from_bytes(bytes([displacement]), "little", signed=True)
    assert signed_displacement == -4
    assert 0x2000 + 5 * scale + signed_displacement == 0x2010

    left = [0x1000 + 8 * (1 * 2 + k) for k in range(2)]
    right_columns = [[0x2000 + 8 * (2 * k + j) for k in range(2)] for j in range(2)]
    assert left == [0x1010, 0x1018]
    assert right_columns == [[0x2000, 0x2010], [0x2008, 0x2018]]

    # Q1–Q3 and Q5: comparison, addressing, extension, and CAS.
    negative_pattern = bytes.fromhex("FF FF FF FD")
    signed = int.from_bytes(negative_pattern, "big", signed=True)
    unsigned = int.from_bytes(negative_pattern, "big")
    assert (signed, unsigned) == (-3, 4294967293)
    assert (int(signed < 2), int(unsigned < 2)) == (1, 0)
    assert 0x5000 + (7 << 2) == 0x501C

    word = bytes.fromhex("80 00 00 01")
    zero_extended = int.from_bytes(word, "big")
    sign_extended = int.from_bytes(word, "big", signed=True) & MASK64
    assert (zero_extended, sign_extended) == (0x0000000080000001, 0xFFFFFFFF80000001)

    value = 8
    initial_expected, replacement = 9, 10
    value = replacement if value == initial_expected else value
    assert value == 8
    retry_expected = value
    value = retry_expected + 1 if value == retry_expected else value
    assert value == 9


def verify_string_bytes():
    assert b"120" == bytes.fromhex("31 32 30")
    assert (120).to_bytes(1, "little") == bytes.fromhex("78")
    text = "A中"
    source = text.encode("utf-8") + b"\0"
    destination = bytearray([255] * len(source))
    for offset, byte in enumerate(source):
        destination[offset] = byte
        if byte == 0:
            break
    assert destination == bytes.fromhex("41 E4 B8 AD 00")
    assert (len(text), source.index(0), len(source)) == (2, 4, 5)


if __name__ == "__main__":
    verify_assembly_and_addresses()
    verify_atomic_and_java_traces()
    verify_isa_examples()
    verify_string_bytes()
    verify_c_system_exercises()
    verify_isa_comparison_exercises()
    print("第 2 章教材专题｜排序汇编、地址、原子轨迹、字节码、指令字段和矩阵推演通过")
