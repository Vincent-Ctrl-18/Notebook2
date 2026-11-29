"""Check the ticket schedules and record ordering from database chapter 1."""

from bisect import bisect_right


def execute_ticket_schedule(balance, quantities, schedule):
    local = {}
    trace = []
    for buyer, action in schedule:
        if action == "read":
            local[buyer] = balance
        elif action == "reserve":
            local[buyer] -= quantities[buyer]
        elif action == "write":
            balance = local[buyer]
        else:
            raise ValueError(action)
        trace.append((local.get("A"), local.get("B"), balance))
    return trace


def insert_record(rows, row, key):
    position = bisect_right([key(record) for record in rows], key(row))
    return rows[:position] + [row] + rows[position:]


if __name__ == "__main__":
    # p.18 example 1.1 and Q3, including serial control.
    actions = ("read", "reserve", "write")
    interleaved = [(buyer, action) for action in actions for buyer in "AB"]
    serial = [(buyer, action) for buyer in "AB" for action in actions]
    assert execute_ticket_schedule(15, {"A": 1, "B": 1}, interleaved) == [
        (15, None, 15), (15, 15, 15), (14, 15, 15),
        (14, 14, 15), (14, 14, 14), (14, 14, 14),
    ]
    assert execute_ticket_schedule(15, {"A": 1, "B": 1}, serial)[-1] == (14, 13, 13)
    assert execute_ticket_schedule(12, {"A": 2, "B": 3}, interleaved) == [
        (12, None, 12), (12, 12, 12), (10, 12, 12),
        (10, 9, 12), (10, 9, 10), (10, 9, 9),
    ]
    assert execute_ticket_schedule(12, {"A": 2, "B": 3}, serial)[-1] == (10, 7, 7)
    # p.72–73 example 1.4. Keys compare numeric IDs or ages.
    old_rows = [("S1", 16), ("S5", 17), ("S6", 16), ("S7", 17), ("S9", 18), ("S10", 16)]
    record = ("S3", 16)
    assert (old_rows + [record])[-1] == record
    ordered = insert_record(old_rows, record, lambda item: int(item[0][1:]))
    assert [identifier for identifier, _ in ordered] == ["S1", "S3", "S5", "S6", "S7", "S9", "S10"]
    clustered = insert_record(sorted(old_rows, key=lambda item: item[1]), record, lambda item: item[1])
    assert [identifier for identifier, _ in clustered] == ["S1", "S6", "S10", "S3", "S5", "S7", "S9"]
    print("DB-01: ticket schedules and record placement passed")
