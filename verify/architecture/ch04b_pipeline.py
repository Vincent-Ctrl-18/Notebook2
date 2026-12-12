"""Check path timing, a true load-use bubble, and branch penalties."""
from fractions import Fraction
from pathlib import Path
import re


def stage_times(input_instructions):
    """Schedule EX after ID, with value availability at the start of EX."""
    ready = {}
    next_fetch = 1
    traces = []
    for reads, writes, is_load in input_instructions:
        decode = next_fetch + 1
        execution = max(decode + 1, *(ready.get(src, 0) for src in reads), 0)
        next_fetch += 1 + execution - (decode + 1)
        if writes:
            ready[writes] = execution + (2 if is_load else 1)
        traces.append((decode - 1, decode, execution, execution + 1, execution + 2))
    return traces


def check_reading_chart(traces):
    chapter = Path(__file__).resolve().parents[2] / "docs/architecture/ch04b-pipeline.md"
    source = chapter.read_text(encoding="utf-8")
    table = re.search(r"data-pipeline-study[^\n]+\n\n((?:[ ]+\|[^\n]+\n)+)", source)[1]
    rows = [[cell.strip() for cell in line.split("|")[2:-1]]
            for line in table.splitlines()[2:]]
    stages = ("IF", "ID", "EX", "MEM", "WB")
    assert len(rows) == 4 and all(len(row) == 8 for row in rows)
    for row, trace in zip(rows, traces):
        assert all(row[cycle - 1].startswith(stage) for stage, cycle in zip(stages, trace))
    stall = traces[1][1] + 1
    assert rows[1][stall - 1] == "保持 ID"
    assert rows[2][stall - 2] == "IF 未锁存" and rows[2][stall - 1] == "IF 重试"
    assert rows[3][stall - 1] == "空出 EX" and sum(bool(cell) for cell in rows[3]) == 1


def check_pipeline_board():
    chapter = Path(__file__).resolve().parents[2] / "docs/architecture/ch04b-pipeline.md"
    source = chapter.read_text(encoding="utf-8")
    names = ("LD x5", "LD x8", "ADD", "BEQ", "SD")
    traces = stage_times([
        ([6], 5, True), ([6], 8, True), ([5, 8], 7, False),
        ([7, 10], None, False), ([6, 7], None, False),
    ])
    _, _, address, load, writeback = traces[1]
    assert writeback == traces[2][2]  # x8 can go from MEM/WB straight to ADD's EX.
    paths = {
        address: ("EX ", "0x208", "EX/MEM ", "地址"),
        load: ("MEM ", "9", "MEM/WB ", "9"),
        writeback: ("MEM/WB ", "9", "EX ", "9"),
    }
    assert re.findall(r'data-select-cycle="(\d+)"', source) == [str(c) for c in paths]
    for cycle, attrs, row in re.findall(r'<tr data-pipeline-cycle="(\d+)"([^>]*)>(.*?)</tr>', source, re.S):
        current = int(cycle)
        origin, value, destination, latched = paths[current]
        labels = dict(re.findall(r'data-(source|target)="([^"]+)"', attrs))
        assert labels["source"].startswith(origin) and value in labels["source"]
        assert labels["target"].startswith(destination) and latched in labels["target"]
        assert ("data-forward" in attrs) == (current == writeback)
        slots = [""] * 5
        for name, trace in zip(names, traces):
            if current in trace:
                slots[trace.index(current)] = name
        if current == 4:
            slots[0] = "BEQ"  # fetched speculatively, then not latched
        if current == 5:
            slots[1:3] = ["ADD", "气泡"]
        figure_slots = re.findall(r'<td(?: data-instruction="([^"]+)")?[^>]*>', row)
        assert figure_slots == slots, (current, figure_slots, slots)
    assert re.findall(r'data-pipeline-cycle="(\d+)"', source) == ["4", "5", "6"]


def check_pipeline_registers():
    # At the end of successive cycles, shift each instruction's own record one slot.
    code = [
        ("add", 9, (7, 9), 0),
        ("ld", 10, (0x200,), 8),
        ("sd", None, (0x200, 99), 16),
    ]
    latches = [None] * 4
    memory = {0x208: 21, 0x210: 0}
    register_writes = {}
    snapshot = {}
    for cycle in range(1, 8):
        fetched, decoded, executed, accessed = latches
        if accessed:
            rd, value = accessed
            register_writes[cycle] = (rd, value)
        next_accessed = None
        if executed:
            opcode, rd, result, store_data = executed
            if opcode == "ld":
                next_accessed = (rd, memory[result])
            elif opcode == "sd":
                memory[result] = store_data
            else:
                next_accessed = (rd, result)
        next_executed = None
        if decoded:
            opcode, rd, args, offset = decoded
            result = sum(args) if opcode == "add" else args[0] + offset
            next_executed = (opcode, rd, result, args[-1] if opcode == "sd" else None)
        next_fetched = (0x100 + (cycle - 1) * 4, code[cycle - 1]) if cycle <= len(code) else None
        next_decoded = fetched[1] if fetched else None
        latches = [next_fetched, next_decoded, next_executed, next_accessed]
        snapshot[cycle] = (latches, memory[0x210])
    assert snapshot[3][0] == [
        (0x108, code[2]), code[1], ("add", 9, 16, None), None,
    ]
    assert snapshot[4][0] == [None, code[2], ("ld", 10, 0x208, None), (9, 16)]
    assert register_writes == {5: (9, 16), 6: (10, 21)}
    assert (snapshot[5][1], snapshot[6][1]) == (0, 99)


def fetch_with_shared_port(memory_accesses):
    """Schedule independent instructions when MEM takes priority over IF."""
    fetch = 1
    occupied = set()
    inferred_schedule = []
    for data_access in memory_accesses:
        while fetch in occupied:
            fetch += 1
        inferred_schedule.append(tuple(range(fetch, fetch + 5)))
        if data_access:
            occupied.add(fetch + 3)
        fetch += 1
    return inferred_schedule


def check_stage_timing():
    def timing(stages):
        period = max(stages) + 20
        return period, len(stages) * period, (len(stages) + 9) * period

    assert timing((80, 120, 210, 130, 90)) == (230, 1150, 3220)
    assert timing((80, 120, 110, 100, 130, 90)) == (150, 900, 2250)
    assert fetch_with_shared_port([True, False, False, False]) == [
        (1, 2, 3, 4, 5), (2, 3, 4, 5, 6), (3, 4, 5, 6, 7), (5, 6, 7, 8, 9),
    ]
    assert fetch_with_shared_port([False, True, False, False])[-1][0] == 4
    assert fetch_with_shared_port([False, True, False, False, False])[-1][0] == 6

    # An address is required in EX. A store's data may be consumed in MEM.
    load_trace = stage_times([([6], 5, True)])[0]
    value_ready = load_trace[3] + 1
    for store_uses_base, expected in [(False, (4, 5, 0x200, 0x300)), (True, (5, 6, 0x300, 0x200))]:
        initial_registers = {6: 0x280, 9: 0x200}
        initial_memory = {0x280: 0x300}
        first_store_ex = load_trace[2] + 1
        data_stage_offset = 0 if store_uses_base else 1
        store_ex = max(first_store_ex, value_ready - data_stage_offset)
        initial_registers[5] = initial_memory[initial_registers[6]]
        addr_reg, data_reg = (5, 9) if store_uses_base else (9, 5)
        address, data = initial_registers[addr_reg], initial_registers[data_reg]
        assert (store_ex, store_ex + 1, address, data) == expected
    onward = [([6], 5, True), ([5, 0], None, False)]
    assert stage_times(onward)[1][2] == 5
    onward[0] = ([6], 5, False)
    assert stage_times(onward)[1][2] == 4


def prediction_trace(outcomes, width, state):
    threshold = 1 << (width - 1)
    upper = (1 << width) - 1
    for taken in outcomes:
        prediction = state >= threshold
        state = min(state + 1, upper) if taken else max(state - 1, 0)
        yield prediction, state


def branch_redirect(pc, displacement, branch_ex):
    front_end = ("IF", "ID", "EX")
    later_fetches = front_end.index("EX")
    wrong_path = [pc + 4 * number for number in range(1, later_fetches + 1)]
    return wrong_path, pc + displacement, branch_ex + 1


def precise_state(program, fault):
    """Only stores from instructions strictly earlier than the fault survive."""
    memory = {address: 0 for _, address, _ in program}
    for pc, address, value in program:
        if pc < fault:
            memory[address] = value
    return fault, memory


def check_control_flow():
    loop = [True, True, True, False] * 2
    one_bit = list(prediction_trace(loop, 1, 0))
    two_bit = list(prediction_trace(loop, 2, 2))
    assert [i for i, (outcome, (guess, _)) in enumerate(zip(loop, one_bit), 1) if outcome != guess] == [1, 4, 5, 8]
    assert [i for i, (outcome, (guess, _)) in enumerate(zip(loop, two_bit), 1) if outcome != guess] == [4, 8]
    assert [state for _, state in two_bit] == [3, 3, 3, 2, 3, 3, 3, 2]
    quiz = list(prediction_trace([True, True, False], 2, 1))
    assert quiz == [(False, 2), (True, 3), (True, 2)]
    assert branch_redirect(0x84, 12, 5) == ([0x88, 0x8C], 0x90, 6)
    assert branch_redirect(0x84, 12, 4) == ([0x88, 0x8C], 0x90, 5)
    assert branch_redirect(0x100, 16, 3) == ([0x104, 0x108], 0x110, 4)
    assert precise_state([(0x200, 0x300, 7), (0x208, 0x308, 9)], 0x204) == (0x204, {0x300: 7, 0x308: 0})
    assert precise_state([(0x44, 0x100, 1), (0x4C, 0x108, 2)], 0x48) == (0x48, {0x100: 1, 0x108: 0})


def bind_registers(program, incoming):
    live_names = dict(incoming)
    bound = []
    for source, target, fresh_name in program:
        bound.append((live_names[source], fresh_name))
        live_names[target] = fresh_name
    return bound


def check_dynamic_scheduling():
    def issue(allow_reordering):
        pending = {"A": None, "B": "A", "C": None}
        completed = set()
        cycles = []
        while pending:
            selected = []
            for label, dependency in pending.items():
                if dependency is None or dependency in completed:
                    selected.append(label)
                elif not allow_reordering:
                    break
                if len(selected) == 2:
                    break
            cycles.append(selected)
            for label in selected:
                del pending[label]
            completed.update(selected)
        return cycles

    assert issue(False) == [["A"], ["B", "C"]]
    assert issue(True) == [["A", "C"], ["B"]]
    rows = bind_registers([(8, 5, 10), (5, 6, 11), (0, 5, 12), (5, 7, 13)], {0: 0, 8: 8})
    assert rows == [(8, 10), (10, 11), (0, 12), (12, 13)]
    ready = {0: 1, 10: 4}
    executing = {}
    for label, (source, target) in zip("BCD", rows[1:]):
        executing[label] = ready[source]
        ready[target] = ready[source] + 1
    assert executing == {"B": 4, "C": 1, "D": 2}
    retirement = []
    next_slot = 5
    for _, target in rows:
        next_slot = max(next_slot, ready[target])
        retirement.append(next_slot)
        next_slot += 1
    assert retirement == [5, 6, 7, 8]
    assert 7 + 2 == 9
    assert bind_registers([(0, 3, 6), (3, 1, 7), (0, 3, 9), (3, 2, 10)], {0: 0})[1::2] == [(6, 7), (9, 10)]


def main():
    check_pipeline_registers()
    check_stage_timing()
    check_control_flow()
    check_dynamic_scheduling()
    delays = (190, 120, 190, 230, 100)
    assert sum(delays) == 830 and (max(delays) + 20) * 5 == 1250
    assert 10 * sum(delays) == 8300 and (10 + len(delays) - 1) * (max(delays) + 20) == 3500
    assert abs(8300 / 3500 - 2.37) < 0.002
    occurs = stage_times([([6], 5, True), ([5, 8], 7, False), ([7, 10], 9, False)])
    assert [t[2] for t in occurs] == [3, 5, 6] and occurs[-1][-1] == 8
    check_reading_chart(occurs)
    check_pipeline_board()
    writes = [(5, 5 + 8), (5, 12 - 2)]
    assert dict(writes)[5] & 6 == 2
    assert 10000 * (1 + Fraction(20, 100) * Fraction(10, 100) * 2 + Fraction(5, 100)) == 10900
    assert 6 + 12 - 1 == 17 and 280 + 30 == 310
    assert 1 + Fraction(25, 100) * Fraction(8, 100) * 3 == Fraction(106, 100)
    assert 20 + 5 - 1 + 3 == 27


if __name__ == "__main__":
    main()
