"""复算应用层章的时序、缓存、分帧、分块与编码例题。"""

from collections import defaultdict
from datetime import time
from fractions import Fraction


def query_trace(upstream):
    """取最终答案之前，本地解析器按上游列表顺序查询。"""
    messages = [("host", "local", "query")]
    for index, server in enumerate(upstream):
        messages.append(("local", server, "query"))
        answer = "answer" if index == len(upstream) - 1 else "referral"
        messages.append((server, "local", answer))
    messages.append(("local", "host", "answer"))
    return messages


def recursive_trace():
    """p.45 空缓存的教学模型：逐层请求，依原路径返回。"""
    path = ("host", "local", "root", "tld", "authority")
    queries = [(client, server, "query") for client, server in zip(path, path[1:])]
    responses = [(server, client, "answer") for client, server, _ in reversed(queries)]
    return queries + responses


def ttl_left(received, queried, ttl):
    initial = time.fromisoformat(received)
    current = time.fromisoformat(queried)

    def elapsed_seconds(clock):
        return clock.hour * 3600 + clock.minute * 60 + clock.second

    age = elapsed_seconds(current) - elapsed_seconds(initial)
    return max(0, ttl - age)


def http_timing(references, mode):
    """p.103：串行连接与请求阶段，同一源，不计对象发送时间。"""
    objects = ("/index.html",) + tuple(f"/pic{i}" for i in range(references))
    if mode == "nonpersistent":
        schedule = [("connect", item) for item in objects]
    elif mode == "persistent":
        schedule = [("connect",)] + [(item,) for item in objects]
    else:
        schedule = [("connect",), (objects[0],)]
        if references:
            schedule.append(objects[1:])
    connections = sum("connect" in event for event in schedule)
    rounds = sum(len(event) - ("connect" in event) > 0 for event in schedule)
    return connections, rounds, connections + rounds


def stream_bodies(frames):
    parts = defaultdict(list)
    for kind, sid, content in frames:
        if kind == "DATA":
            parts[sid].append(content)
    return {sid: "".join(chunks) for sid, chunks in parts.items()}


def proxy_stats(object_size, requests_per_second, access_rate, hit_rate, local_time, remote_time,
                *, miss_object_size=None):
    """传入各类对象的均长（Mbit）和请求命中率，返回流量（Mb/s）与平均时延（秒）。"""
    if miss_object_size is None:
        miss_object_size = object_size
    offered = object_size * requests_per_second
    forwarded = miss_object_size * requests_per_second * (1 - hit_rate)
    mean_time = hit_rate * local_time + (1 - hit_rate) * remote_time
    return offered, forwarded, Fraction(forwarded, access_rate), mean_time


def first_stall(arrivals, start):
    for planned, arrival in enumerate(arrivals, start=start):
        if arrival > planned:
            return planned
    return None


def tftp_blocks(size, block_size=512):
    """逐 DATA 取剩余文件，直到遇到短块才退出。"""
    chunks = []
    offset = 0
    while True:
        length = min(size - offset, block_size)
        chunks.append((len(chunks) + 1, length))
        offset += length
        if length < block_size:
            return chunks


def oid(parts):
    return ".".join(map(str, parts))


def ber_integer(hex_bytes):
    fields = bytes.fromhex(hex_bytes)
    tag, size = fields[:2]
    value = fields[2:]
    assert tag == 2 and size == len(value) and size < 128
    return int.from_bytes(value, byteorder="big", signed=True)


def check_illustrated_cases():
    from urllib.parse import urljoin, urlsplit

    page = "http://course.example:8000/net/index.html"
    parts = urlsplit(page)
    assert (parts.hostname, parts.port, parts.path) == ("course.example", 8000, "/net/index.html")
    assert urlsplit(urljoin(page, "figs/map.webp")).path == "/net/figs/map.webp"

    # Small objects hit, large objects miss. Count requests and volume independently.
    hits = [Fraction(1, 4)] * 8
    misses = [4, 4]
    assert Fraction(len(hits), len(hits + misses)) == Fraction(4, 5)
    assert sum(hits + misses) == 10 and sum(misses) == 8
    assert sum(hits) / sum(hits + misses) == Fraction(1, 5)

    # One segment, two possible choices. Playback stops when the buffer empties.
    for rate, size, download, stall, remaining in [(3, 12, 6, 1, 4), (1, 4, 2, 0, 7)]:
        assert 4 * rate == size and size / 2 == download
        assert max(0, download - 5) == stall and max(0, 5 - download) + 4 == remaining

    for order, expected in [((1, 3), [(0, 7), (0, 5)]), ((3, 1), [(1, 4), (0, 6)])]:
        buffered = 5
        history = []
        for rate in order:
            duration = Fraction(rate * 4, 2)
            stall = max(0, duration - buffered)
            buffered = max(0, buffered - duration) + 4
            history.append((stall, buffered))
        assert history == expected and sum(rate * 4 for rate in order) == 16

    commands = ["LIST", "RETR first", "RETR second"]
    assert 1 + len(commands) == 4 and 1 + min(1, len(commands)) == 2


def check_dns():
    # 例题 7.2，查询与响应是两条独立报文。
    recursive = recursive_trace()
    iterative = query_trace(("root", "tld", "authority"))
    assert recursive == [
        ("host", "local", "query"),
        ("local", "root", "query"),
        ("root", "tld", "query"),
        ("tld", "authority", "query"),
        ("authority", "tld", "answer"),
        ("tld", "root", "answer"),
        ("root", "local", "answer"),
        ("local", "host", "answer"),
    ]
    assert iterative == [
        ("host", "local", "query"),
        ("local", "root", "query"),
        ("root", "local", "referral"),
        ("local", "tld", "query"),
        ("tld", "local", "referral"),
        ("local", "authority", "query"),
        ("authority", "local", "answer"),
        ("local", "host", "answer"),
    ]
    assert (len(recursive), len(iterative)) == (8, 8)
    assert len(query_trace(("tld", "authority"))) == 6
    assert len(query_trace(())) == 2

    # 例题 7.3 与 Q3。
    assert ttl_left("09:00:00", "09:04:00", 300) == 60
    assert ttl_left("09:00:00", "09:05:01", 300) == 0
    assert ttl_left("10:00:00", "10:02:10", 180) == 50

    assert ttl_left("09:00:00", "09:05:01", 600) == 299
    assert len(query_trace(("authority",))) == 4


def check_http():
    # 例题 7.7、Q7、2023–2024 选择第 20 题。
    modes = ("nonpersistent", "persistent", "pipeline")
    assert [http_timing(2, mode) for mode in modes] == [(3, 3, 6), (1, 3, 4), (1, 2, 3)]
    four_refs = [http_timing(4, mode) for mode in modes]
    assert four_refs == [(5, 5, 10), (1, 5, 6), (1, 2, 3)]
    assert [rtts * 30 for _, _, rtts in four_refs] == [300, 180, 90]
    assert [http_timing(0, mode) for mode in modes] == [(1, 1, 2)] * 3
    for references in range(8):
        assert http_timing(references, "nonpersistent")[2] == 2 * (1 + references)
        assert http_timing(references, "persistent")[2] == 2 + references
        assert http_timing(references, "pipeline")[2] == 2 + (references > 0)

    # Each address becomes known only when its direct predecessor is complete.
    dependencies = {"html": None, "style": "html", "image": "style"}
    for pipeline in (False, True):
        rounds, finished = [], set()
        while len(finished) < len(dependencies):
            usable = [k for k, parent in dependencies.items()
                      if k not in finished and (parent is None or parent in finished)]
            batch = usable if pipeline else usable[:1]
            assert batch
            rounds.append(batch)
            finished.update(batch)
        assert rounds == [["html"], ["style"], ["image"]] and 1 + len(rounds) == 4

    # 同一条线路上分批接收完整对象，再请求依赖它们的下一批。
    transmit_ms = Fraction(120_000 * 8 * 1000, 8_000_000)
    assert transmit_ms == 120
    wait_rounds = (http_timing(2, "pipeline")[2], 1 + len(rounds))
    assert [n * 30 + transmit_ms for n in wait_rounds] == [210, 240]

    # 例题 7.9 与 Q9。Frame 类型和流号为输入，主体按流组装。
    assert 2 ** 14 == 16384
    assert stream_bodies([
        ("HEADERS", 1, ""), ("HEADERS", 3, ""), ("DATA", 3, "a"),
        ("DATA", 1, "b"), ("DATA", 1, "c"),
    ]) == {1: "bc", 3: "a"}
    assert stream_bodies([
        ("DATA", 1, "a"), ("DATA", 3, "b"), ("DATA", 3, "c"), ("DATA", 1, "d"),
    ]) == {1: "ad", 3: "bc"}

    # 例题 7.10 与 Q10。
    assert proxy_stats(1, 15, 15, 0, 0, 0)[:3] == (15, 15, 1)
    assert Fraction(15, 1000) == Fraction("0.015")
    assert proxy_stats(1, 15, 15, Fraction("0.4"), Fraction("0.01"), Fraction("2.01")) == (
        15, 9, Fraction("0.6"), Fraction("1.21")
    )
    assert proxy_stats(2, 5, 20, Fraction("0.25"), Fraction("0.02"), Fraction("1.02")) == (
        10, Fraction("7.5"), Fraction("0.375"), Fraction("0.77")
    )
    # 两个 1 Mbit 命中与两个 3 Mbit 未命中，请求命中一半，字节只命中四分之一。
    assert proxy_stats(2, 4, 10, Fraction(1, 2), 0, 0, miss_object_size=3)[:3] == (
        8, 6, Fraction(3, 5)
    )


def check_other_examples():
    # 例题 7.11。先到达再播，同一时刻可以直接使用。
    arrivals = [0, 1, 3, 3, 4, 5]
    assert first_stall(arrivals, 0) == 2
    assert first_stall(arrivals, 1) is None

    # 例题 7.11a。只在有持有者的缺失分片中选择。
    missing = (1, 2, 3)
    peers = {"A": {1, 2}, "B": {1, 3}, "C": {1, 2}}
    holders = {
        piece: {peer for peer, available in peers.items() if piece in available}
        for piece in missing
    }
    assert [len(holders[piece]) for piece in missing] == [3, 2, 1]
    rarest = min((piece for piece in missing if holders[piece]), key=lambda piece: len(holders[piece]))
    assert rarest == 3 and holders[rarest] == {"B"}
    assert not (holders[rarest] - {"B"})
    assert (holders[rarest] | {"自己"}) - {"B"} == {"自己"}

    # 例题 7.13、Q13。
    assert tftp_blocks(1024) == [(1, 512), (2, 512), (3, 0)]
    assert tftp_blocks(512) == [(1, 512), (2, 0)]
    assert tftp_blocks(513) == [(1, 512), (2, 1)]
    for size in (0, 1, 511, 512, 513, 1024, 1499):
        trace = tftp_blocks(size)
        assert len(trace) == size // 512 + 1
        assert sum(length for _, length in trace) == size
        assert trace[-1][1] < 512

    # 例题 7.13a。模拟第一次 ACK 1 丢失后的重发与去重。
    blocks = tftp_blocks(513)
    expected, written = 1, 0
    trace = []
    for block, size in [blocks[0], *blocks]:
        if block == expected:
            written += size
            expected += 1
        trace.append((block, size, written))
    assert trace == [(1, 512, 512), (1, 512, 512), (2, 1, 513)]
    assert sum(size for _, size, _ in trace) == 1025

    # 例题 7.14–7.15、Q14、2022–2023 选择第 15 题。
    mib2 = (1, 3, 6, 1, 2, 1)
    assert oid(mib2[:4]) == "1.3.6.1"
    assert oid(mib2[:5]) == "1.3.6.1.2"
    assert oid(mib2 + (2,)) == "1.3.6.1.2.1.2"
    assert oid(mib2 + (4,)) == "1.3.6.1.2.1.4"
    assert oid(mib2 + (6,)) == "1.3.6.1.2.1.6"
    assert oid(mib2 + (7,)) == "1.3.6.1.2.1.7"
    assert ber_integer("02 01 31") == 49


if __name__ == "__main__":
    check_illustrated_cases()
    check_dns()
    check_http()
    check_other_examples()
    print("应用层复算通过：DNS、HTTP、流媒体缓冲、BitTorrent、TFTP、SNMP 及两道数值真题。")
