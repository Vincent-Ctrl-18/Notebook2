"""Generate the networking notes' standalone SVG diagrams with Python 3."""

from html import escape
from pathlib import Path


FIGURES = Path(__file__).resolve().parents[1]
INK = "#182b3d"
TEAL = "#14665b"
RED = "#a3402f"
BLUE = "#2b5585"
PALE = "#edf3f8"
GREEN = "#d9eee7"
GOLD = "#fbebca"
PINK = "#fbe3de"


class Diagram:
    def __init__(self, name, title, height, width=760):
        self.name, self.title = name, title
        self.width, self.height = width, height
        self.elements = []
        self.label(width / 2, 30, title, size=22, weight=700)

    def label(self, x, y, text, *, size=16, weight=400, color=INK, anchor="middle"):
        self.elements.append(
            f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">{escape(text)}</text>'
        )

    def rect(self, x, y, width, height, fill=PALE, *, radius=5, stroke="#9caebe"):
        self.elements.append(
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" '
            f'rx="{radius}" fill="{fill}" stroke="{stroke}"/>'
        )

    def line(self, x1, y1, x2, y2, *, color=INK, dash=False, arrow=False, width=2):
        style = ' stroke-dasharray="6 4"' if dash else ""
        marker = ' marker-end="url(#arrow)"' if arrow else ""
        self.elements.append(
            f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" '
            f'stroke="{color}" stroke-width="{width}"{style}{marker}/>'
        )

    def dot(self, x, y, *, color=TEAL, radius=4):
        self.elements.append(f'<circle cx="{x:g}" cy="{y:g}" r="{radius:g}" fill="{color}"/>')

    def box(self, x, y, width, height, text, fill=PALE, *, size=16):
        self.rect(x, y, width, height, fill)
        for row, line in enumerate(text.split("\n")):
            self.label(x + width / 2, y + height / 2 + 5 + (row - text.count("\n") / 2) * 18,
                       line, size=size)

    def write(self):
        contents = "\n  ".join(self.elements)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" '
            f'role="img" aria-labelledby="diagram-title">\n'
            f'  <title id="diagram-title">{escape(self.title)}</title>\n'
            '  <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" '
            'markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 z" fill="{INK}"/></marker></defs>\n'
            f'  <rect width="{self.width}" height="{self.height}" rx="8" fill="#f8fbfd"/>\n'
            '  <g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif">\n'
            f'  {contents}\n  </g>\n</svg>\n'
        )
        (FIGURES / f"{self.name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def header(name, title, rows, footer=()):
    """Draw each field to its exact bit width in a 32-bit row."""
    diagram = Diagram(name, title, 100 + len(rows) * 42 + len(footer) * 27)
    left, bit = 28, 22
    for index in (0, 4, 8, 12, 16, 20, 24, 28, 31):
        diagram.label(left + index * bit + bit / 2, 56, str(index), size=13)
    for i, fields in enumerate(rows):
        assert sum(field[0] for field in fields) == 32
        x, y = left, 66 + i * 42
        for width, text, fill in fields:
            diagram.box(x, y, width * bit, 42, text, fill, size=14 if width <= 8 else 16)
            x += width * bit
    for i, sentence in enumerate(footer):
        diagram.label(28, 87 + len(rows) * 42 + i * 27, sentence, anchor="start", size=15)
    diagram.write()


def protocol_headers():
    ipv4 = [
        [(4, "版本", PALE), (4, "首部长度", GREEN), (8, "服务类型", PALE), (16, "总长度（字节）", GOLD)],
        [(16, "标识", GOLD), (1, "0", PALE), (1, "DF", GREEN), (1, "MF", GREEN), (13, "片偏移（8 字节）", GOLD)],
        [(8, "TTL", GREEN), (8, "协议", GREEN), (16, "首部校验和", PALE)],
        [(32, "源 IPv4 地址", PALE)],
        [(32, "目的 IPv4 地址", PALE)],
    ]
    header("net05-ipv4-header", "IPv4 基本首部 · 20 B", ipv4, (
        "首部长度每增加 1 就增加 4 B；总长度包括首部和数据。",
        "同一数据报的各片共用标识。片偏移从原始数据区起点计。",
    ))
    ipv6 = [
        [(4, "版本 6", PALE), (8, "流量类别", PALE), (20, "流标签", GREEN)],
        [(16, "有效载荷长度", GOLD), (8, "下一个首部", GREEN), (8, "跳数限制", GREEN)],
        *[[(32, label, color)] for label, color in (
            ("源 IPv6 地址 · 128 位", PALE), ("", PALE), ("", PALE), ("", PALE),
            ("目的 IPv6 地址 · 128 位", GREEN), ("", GREEN), ("", GREEN), ("", GREEN),
        )],
    ]
    header("net05b-ipv6-header", "IPv6 固定首部 · 40 B", ipv6, (
        "有效载荷长度从 40 B 之后起算；扩展首部也计入。",
        "固定首部没有 IPv4 的首部校验和与分片字段。",
    ))
    udp = [
        [(32, "源 IPv4 地址", GREEN)],
        [(32, "目的 IPv4 地址", GREEN)],
        [(8, "全 0", GREEN), (8, "协议 = 17", GREEN), (16, "UDP 长度", GREEN)],
        [(16, "源端口", PALE), (16, "目的端口", PALE)],
        [(16, "UDP 长度", PALE), (16, "校验和（计算时置 0）", GOLD)],
        [(16, "⋯ 前面的数据字 ⋯", PALE), (8, "末尾数据", PALE), (8, "补零", GOLD)],
    ]
    header("net06-udp-pseudo-header", "IPv4 UDP 校验和的求和输入", udp, (
        "绿：12 B 伪首部，只参与求和。蓝：8 B UDP 首部和数据。",
        "数据字节数为奇数时末尾补零，只供凑成 16 位求和字。",
    ))
    tcp = [
        [(16, "源端口", PALE), (16, "目的端口", PALE)],
        [(32, "序号 Seq", GREEN)], [(32, "确认号 Ack", GREEN)],
        [(4, "数据偏移", GOLD), (6, "保留", PALE), (6, "六个标志", GOLD), (16, "接收窗口", GREEN)],
        [(16, "TCP 校验和", PALE), (16, "紧急指针", PALE)],
    ]
    header("net06-tcp-header", "TCP 基本首部 · 20 B", tcp, (
        "课件所列六个标志从高位到低位：URG、ACK、PSH、RST、SYN、FIN。",
        "数据偏移的单位是 4 B。若有选项，数据从扩展后的首部之后开始。",
    ))
    diagram = Diagram("net04-ethernet-vlan-frame", "Ethernet II 与 802.1Q 帧字段", 275)
    for y, tagged in ((75, False), (145, True)):
        diagram.label(22, y - 9, "带 Tag 的 Trunk 帧" if tagged else "原以太网帧", anchor="start")
        fields = [(162, "目的地址\n6 B", PALE), (162, "源地址\n6 B", PALE)]
        if tagged:
            fields.extend([(54, "TPID\n0x8100", GREEN), (54, "TCI\n2 B", GREEN)])
        fields.extend([(54, "类型\n2 B", GOLD), (124, "载荷 …", PALE), (108, "FCS\n4 B", PALE)])
        x = 22
        for w, text, fill in fields:
            diagram.box(x, y, w, 43, text, fill, size=13)
            x += w
    diagram.label(22, 215, "Tag 共 4 B，插入后原类型和载荷后移。TPID 占 2 B。", anchor="start", size=15)
    diagram.label(22, 238, "TCI 为 16 位：PRI 3 位、CFI 1 位、VID 12 位。", anchor="start", size=14)
    diagram.label(22, 259, "除省略的载荷外，字段按字节等比例绘制。加标签后须按新帧内容计算 FCS。", anchor="start", size=13)
    diagram.write()


def medium_access():
    diagram = Diagram("net04-aloha-vulnerable", "危险期衡量的是其他帧的起发时刻", 262)
    for y, title, lo in ((102, "纯 ALOHA", 244), (196, "分隙 ALOHA", 408)):
        diagram.label(26, y, title, anchor="start", weight=700)
        diagram.rect(lo, y - 17, 572 - lo, 30, PINK)
        diagram.line(164, y + 15, 705, y + 15, arrow=True)
        for x, text in ((244, "−T"), (408, "0"), (572, "T")):
            diagram.line(x, y + 12, x, y + 24)
            diagram.label(x, y + 43, text)
        diagram.box(408, y - 51, 164, 26, "待考察帧", GREEN)
        diagram.label((lo + 572) / 2, y + 4, "危险期 2T" if lo == 244 else "同槽  T", size=15, color=RED)
    diagram.write()

    diagram = Diagram("net04-csmacd-spacetime", "CSMA/CD：两站检测冲突的时间可以不同", 362)
    left, right, base, scale = 135, 625, 75, 24
    for x, name in ((left, "甲"), (right, "乙")):
        diagram.label(x, 58, name, weight=700)
        diagram.line(x, base, x, base + 245, arrow=True)
    diagram.label(85, 333, "时间 / μs", size=14)
    diagram.line(left, base, right, base + 5 * scale, color=TEAL)
    diagram.line(right, base + 4 * scale, left, base + 9 * scale, color=BLUE)
    diagram.dot(left + 0.9 * (right - left), base + 4.5 * scale, color=RED, radius=6)
    diagram.label(447, 176, "波前在 4.5 μs 相遇", color=RED)
    for x, t, label, side in (
        (left, 0, "0：甲开始发", 1), (right, 4, "4：乙开始发", 1),
        (right, 5, "5：乙检出", 1), (left, 9, "9：甲检出", 1),
    ):
        diagram.dot(x, base + t * scale, color=RED if t in (5, 9) else BLUE)
        diagram.label(x + 12 * side, base + t * scale + 4, label, anchor="start")
    diagram.label(380, 347, "若乙几乎在 5 μs 才发，甲在接近 10 μs（2τ）时才察觉。", size=15)
    diagram.write()

    diagram = Diagram("net04-wlan-hidden-nav", "隐蔽站与 802.11 预约", 368)
    for x, color in ((236, "#c6e6e1"), (524, "#cfddee")):
        diagram.elements.append(
            f'<ellipse cx="{x}" cy="116" rx="196" ry="66" fill="{color}" '
            'fill-opacity=".47" stroke="#518499" stroke-dasharray="5 5"/>'
        )
    for x, label in ((143, "A  发射端"), (380, "B  接收端"), (617, "C  隐蔽站")):
        diagram.box(x - 60, 95, 120, 38, label)
    diagram.label(380, 200, "A、C 听不到彼此，却都可以和 B 通信。")
    blocks = [
        (72, "DIFS"), (80, "RTS"), (65, "SIFS"), (80, "CTS"), (65, "SIFS"),
        (176, "DATA"), (65, "SIFS"), (80, "ACK"),
    ]
    x = 34
    bounds = {}
    for w, label in blocks:
        diagram.box(x, 223, w, 37, label, GREEN if label in {"RTS", "CTS", "DATA", "ACK"} else PALE)
        bounds[label] = x + w
        x += w
    for y, label, color in ((287, "RTS", BLUE), (321, "CTS", TEAL)):
        diagram.line(bounds[label], y, bounds["ACK"], y, color=color, width=4)
        diagram.label(bounds[label] - 8, y + 5, f"听到 {label}", anchor="end", color=color)
    diagram.label(490, 349, "NAV 到 ACK 结束时归零", color=TEAL)
    diagram.write()

    diagram = Diagram("net04-stp-election", "生成树选出根桥与转发端口", 300)
    for shift, chosen in ((0, False), (360, True)):
        a, b, c = (100 + shift, 219), (200 + shift, 97), (300 + shift, 219)
        for p, q in ((a, b), (b, c), (a, c)):
            diagram.line(*p, *q, color=TEAL if chosen else BLUE, dash=chosen and p == a and q == c)
        for (x, y), name in zip((a, b, c), ("A", "B", "C"), strict=True):
            diagram.box(x - 25, y - 18, 50, 36, name, GREEN if chosen and name == "B" else PALE)
        diagram.label(200 + shift, 66, "环路：三个网段均转发" if not chosen else "B 的桥 ID 最小，当选根桥")
    for x, y, label, color in (
        (506, 121, "DP", BLUE), (614, 121, "DP", BLUE),
        (464, 180, "RP", TEAL), (656, 180, "RP", TEAL),
        (499, 250, "DP", BLUE), (649, 259, "C 的 F0/1 阻塞", RED),
    ):
        diagram.label(x, y, label, color=color, size=14)
    diagram.label(380, 278, "A 和 C 均以直连 B 的端口为根端口。A 桥 ID 较小，A–C 网段由 A 的端口指定。", size=15)
    diagram.write()


def network_layer():
    diagram = Diagram("net05-vc-label-swap", "虚电路标签的作用域是一条链路", 288)
    for x, name in zip((80, 228, 380, 532, 682), ("A", "R1", "R4", "R5", "B"), strict=True):
        diagram.box(x - 31, 78, 62, 42, name, GREEN if name == "R4" else PALE)
    for x, label in zip((80, 228, 380, 532), ("11", "22", "33", "44"), strict=True):
        diagram.line(x + 32, 99, x + 111, 99, arrow=True, color=TEAL)
        diagram.label(x + 72, 91, label, size=14)
    diagram.label(380, 147, "例 5.1：R4 将入端口 1 的 22 换为出端口 3 的 33。", size=15)
    diagram.box(30, 180, 172, 64, "来自两条链路\n标签都为 11", PALE)
    diagram.line(202, 212, 258, 212, arrow=True)
    diagram.box(258, 172, 249, 80, "汇聚处按入端口查表\n(1, 11) → (3, 31)\n(2, 11) → (3, 32)", GREEN)
    diagram.line(507, 212, 559, 212, arrow=True)
    diagram.box(559, 180, 169, 64, "同一链路分别使用\n标签 31 和 32", GOLD)
    diagram.write()

    diagram = Diagram("net05-ip-fragmentation", "IPv4 分片：偏移以原始数据区为基准", 282)
    ranges = [(0, 1399, 1400, 1, 0), (1400, 2799, 1400, 1, 175), (2800, 3799, 1000, 0, 350)]
    x, unit = 28, 704 / 3800
    for i, (start, end, length, mf, offset) in enumerate(ranges):
        width = length * unit
        diagram.box(x, 66, width, 56, f"{start}–{end}\n{length} B 原载荷", (GREEN, PALE, GOLD)[i])
        diagram.line(x + width / 2, 124, x + width / 2, 147, arrow=True)
        diagram.box(x + 4, 148, width - 8, 79,
                    f"第 {i+1} 片  首部 20 B\n总长 {length + 20} B\nMF {mf}  偏移 {offset}", PALE)
        x += width
    diagram.label(380, 255, "第二片填 1400 ÷ 8 = 175，第三片填 2800 ÷ 8 = 350。")
    diagram.write()

    diagram = Diagram("net05-dv-count-to-infinity", "距离向量：断链后两端轮流相信过期消息", 295)
    diagram.box(43, 61, 110, 37, "目的 X", PINK)
    diagram.line(153, 80, 319, 80, dash=True, color=RED)
    diagram.label(230, 69, "代价 1，现已断", color=RED, size=15)
    diagram.box(319, 61, 110, 37, "A", PALE)
    diagram.line(429, 80, 599, 80, color=TEAL)
    diagram.label(514, 69, "代价 1", size=15)
    diagram.box(599, 61, 110, 37, "B", PALE)
    grid = [
        ("断开前", "1（直连）", "2（经 A）"), ("A 先听 B 的旧 2", "3（经 B）", "2（经 A）"),
        ("B 听到 A 的 3", "3（经 B）", "4（经 A）"), ("A 听到 B 的 4", "5（经 B）", "4（经 A）"),
    ]
    for i, (event, a, b) in enumerate(grid):
        diagram.box(42, 117 + i * 35, 254, 35, event)
        diagram.box(296, 117 + i * 35, 210, 35, a, GREEN)
        diagram.box(506, 117 + i * 35, 211, 35, b, GOLD)
    diagram.label(380, 279, "两台路由器的下一跳互指，实际没有任何一方还能到达 X。", size=15)
    diagram.write()


def transport_and_http():
    diagram = Diagram("net06-maxmin-fairness", "最大–最小公平：先锁瓶颈，再分剩余容量", 320)
    coords = {1: (75, 88), 2: (382, 88), 3: (678, 88), 4: (75, 170), 5: (382, 170), 6: (678, 170)}
    for start, end, label, color in (
        (1, 2, "A", BLUE), (2, 3, "A、B", RED), (4, 5, "B、C、D", RED),
        (5, 2, "B", BLUE), (5, 6, "C、D", BLUE),
    ):
        x, y = coords[start]
        u, v = coords[end]
        if y == v:
            diagram.line(x + 28, y, u - 28, v, arrow=True, color=color)
            diagram.label((x + u) / 2, y - 9, label, color=color)
        else:
            diagram.line(x, y - 17, u, v + 17, arrow=True, color=color)
            diagram.label(x + 20, (y + v) / 2 + 4, label, color=color)
    for node, (x, y) in coords.items():
        diagram.box(x-28, y-17, 56, 34, f"R{node}")
    diagram.box(35, 222, 690, 34, "第一轮  R4→R5 容量 1 由 B、C、D 各占 1/3，三者锁定。", GREEN)
    diagram.box(35, 264, 690, 34, "第二轮  R2→R3 还余 1/3，全给 A，A 最终为 2/3。", GOLD)
    diagram.write()

    diagram = Diagram("net06-cwnd-reno-sawtooth", "TCP Reno 拥塞窗口随往返轮次变化", 365)
    baseline, scale = 283, 10
    diagram.line(64, baseline, 716, baseline, arrow=True)
    diagram.line(64, baseline, 64, 56, arrow=True)
    diagram.label(70, 53, "cwnd / MSS", anchor="start", size=14)
    diagram.label(709, 311, "RTT 轮次", anchor="end", size=14)
    for value in (1, 4, 8, 12, 16, 20):
        y = baseline - value * scale
        diagram.label(48, y + 5, str(value), size=13)
        diagram.line(64, y, 694, y, dash=True, color="#b3c2cc", width=1)
    points = [(65, 1), (101, 2), (137, 4), (173, 8), (214, 9), (255, 10), (296, 11), (337, 12),
              (337, 9), (348, 6), (385, 7), (426, 8), (467, 9), (508, 10), (549, 11), (590, 12),
              (590, 1), (625, 2), (660, 4), (696, 6)]
    for (x1, n1), (x2, n2) in zip(points, points[1:]):
        diagram.line(x1, baseline - n1 * scale, x2, baseline - n2 * scale,
                     color=RED if x1 == x2 else TEAL, width=3)
    diagram.label(145, 160, "慢启动 1→2→4→8", color=TEAL)
    diagram.label(233, 142, "每轮约 +1", size=15)
    diagram.label(337, 104, "3 个重复 ACK", color=RED)
    diagram.label(338, 126, "12→9→6", color=RED, size=15)
    diagram.label(585, 128, "超时 12→1", color=RED, size=15)
    diagram.label(380, 332, "初始门限 8。两次丢包事件都将门限更新为 6。", size=14)
    diagram.label(380, 352, "快速恢复先临时增加 3 MSS，补发成功后的新 ACK 将窗口降回门限。", size=14)
    diagram.write()

    diagram = Diagram("net07-http-evolution", "同一网页加载一个 HTML 和三张图", 329)
    colors = {"握手": PALE, "HTML": GREEN, "图 1": GOLD, "图 2": GOLD, "图 3": GOLD,
              "发 3 个 GET": GOLD, "交错传帧": GREEN}
    timeline = (
        ("HTTP/1.0 串行", ["握手", "HTML", "握手", "图 1", "握手", "图 2", "握手", "图 3"]),
        ("1.1 持久非流水", ["握手", "HTML", "图 1", "图 2", "图 3"]),
        ("1.1 持久流水", ["握手", "HTML", "发 3 个 GET"]),
        ("HTTP/2 多路复用", ["握手", "HTML", "交错传帧"]),
    )
    for row, (label, phases) in enumerate(timeline):
        y = 65 + row * 50
        diagram.label(18, y + 24, label, anchor="start", size=15)
        for index, phase in enumerate(phases):
            diagram.box(158 + index * 71, y, 69, 37, phase, colors[phase], size=13)
    for i in range(9):
        diagram.label(158 + i*71, 275, str(i), size=13)
    diagram.label(380, 296, "时间 / RTT（略 DNS、TLS、对象发送时间与并行 TCP 连接）", size=14)
    diagram.label(380, 318, "后两行一轮发三图请求。HTTP/2 可穿插返回不同图的帧。", size=14)
    diagram.write()


def sequence_panel(diagram, left, top, title, rows, *, height=228, lifeline_end=218):
    panel_width = 352
    diagram.rect(left, top, panel_width, height, "#fff", radius=7)
    diagram.label(left + panel_width / 2, top + 23, title, weight=700)
    x1, x2 = left + 26, left + panel_width - 26
    for x, name in ((x1, "A"), (x2, "B")):
        diagram.label(x, top + 42, name, weight=700)
        diagram.line(x, top + 48, x, top + lifeline_end, color="#8096aa", dash=True, width=1)
    for i, (direction, label) in enumerate(rows):
        y = top + 68 + i * (144 / max(len(rows) - 1, 1))
        middle = (x1 + x2) / 2
        if direction == "note":
            diagram.label(middle, y, label, size=13, weight=700, color=RED)
            continue
        start, end = (x1, x2) if direction.startswith(">") else (x2, x1)
        lost = direction.endswith("x")
        diagram.line(start, y + 3, middle if lost else end, y + 11, color=RED if lost else BLUE,
                     arrow=not lost, dash=lost)
        diagram.label(middle, y - 1, label, size=13, color=RED if lost else INK)
        if lost:
            diagram.label(middle, y + 14, "×", size=15, color=RED)


def transport_sequences():
    diagram = Diagram("net06-old-cr-handshake", "第三次握手确认的是这次新给出的序号", 303)
    sequence_panel(diagram, 19, 46, "旧请求迟到", [
        (">", "旧 CR，Seq=x"), ("<", "B 新提议 Seq=y，Ack=x+1"),
        ("note", "A 当前未发起建连"),
        (">", "拒绝或复位，B 不进入已连接"),
    ])
    sequence_panel(diagram, 389, 46, "旧请求与旧数据一同迟到", [
        (">", "旧 CR，Seq=x"), ("<", "B 新提议 Seq=y，Ack=x+1"),
        (">", "旧 ACK / 数据，Ack=y_old+1"),
        ("note", "y_old 与 y 不同，旧确认不能建连"),
    ])
    diagram.label(380, 293, "纵向时间向下。扫一遍第二个箭头，再检查第三个能否确认这次的 y。", size=14)
    diagram.write()

    diagram = Diagram("net06-tcp-retransmission", "累计确认如何改变 TCP 的重传时机", 573)
    for left, top, title, rows in (
        (19, 46, "① ACK 丢失，重传第一个段", [
            (">", "Seq 92 · 8 B"), ("<x", "ACK 100 丢失"), ("note", "Seq 92 超时"),
            (">", "重发 Seq 92"), ("<", "ACK 100"),
        ]),
        (389, 46, "② 过早超时，只重传最早段", [
            (">", "Seq 92 · 8 B；Seq 100 · 20 B"), ("note", "返回确认尚未到 A，Seq 92 超时"),
            (">", "重发 Seq 92"), ("<", "收到早先发出的 ACK 100，再收 ACK 120"),
            ("<", "若重复段到达，B 可再回 ACK 120"),
        ]),
        (19, 303, "③ ACK 丢失，随后被累计 ACK 覆盖", [
            (">", "Seq 92 · 8 B"), ("<x", "ACK 100 丢失"), (">", "Seq 100 · 20 B"),
            ("<", "超时前收到 ACK 120"), ("note", "前两段均确认，无须重发"),
        ]),
        (389, 303, "④ 三个重复 ACK 触发快速重传", [
            (">", "Seq 92 · 8 B，随后收到 ACK 100"), (">x", "Seq 100 · 20 B 丢失"),
            (">", "三个后续段到达 B"), ("<", "连续三个重复 ACK 100"),
            (">", "立即重发 Seq 100"),
        ]),
    ):
        sequence_panel(diagram, left, top, title, rows, height=246, lifeline_end=234)
    diagram.label(380, 566, "四格独立。黑字事件按时间向下；红色虚线和 × 表示丢失。", size=14)
    diagram.write()


if __name__ == "__main__":
    protocol_headers()
    medium_access()
    network_layer()
    transport_and_http()
    transport_sequences()
