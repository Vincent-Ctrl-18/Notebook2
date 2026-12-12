"""Redraw ch1 p.46 and ch9 p.51 for the local storage-and-forward and flow examples."""

from network_figures import BLUE, GOLD, GREEN, INK, PALE, TEAL, Diagram


def pipeline():
    d = Diagram("net01-store-forward", "同样的三跳，为什么分组能提前送完？", 417, 720)
    left, step = 108, 48  # 12 kb/s, 3000 bits per packet, one column per quarter second
    d.label(360, 59, "每格 0.25 s，三条链路都是 12 kb/s。只计发送时间。", color=BLUE)
    for k in range(13):
        x = left + k * step
        d.line(x, 98, x, 354, color="#c6d6e1", width=1, dash=bool(k % 2))
        if k % 2 == 0:
            d.label(x, 90, f"{k / 4:g}", color=BLUE, size=16)
    d.label(53, 90, "时间 / s", color=BLUE)
    for i, link in enumerate(["A → B", "B → C", "C → D"]):
        y = 104 + 37*i
        d.label(53, y + 21, link, weight=600)
        d.rect(left + 4*i*step, y, 4*step, 30, PALE, stroke=BLUE)
        d.label(left + (4*i+2)*step, y + 21, "整份 12,000 bit", color=BLUE, weight=600)
        y += 145
        d.label(53, y + 21, link, weight=600)
        for j, fill in enumerate([GREEN, PALE, GOLD, "#e8e4f4"]):
            x = left + (i+j)*step
            d.rect(x + 1, y, step - 2, 30, fill, radius=3, stroke="#99aeb7")
            d.label(x + step/2, y + 21, f"P{j+1}", weight=600)
    d.line(24, 228, 694, 228, color="#acbfcc", width=1)
    d.label(110, 202, "整份转发，D 在 3 s 收完", anchor="start", color=BLUE, weight=600)
    d.rect(203, 244, 50, 114, "none", stroke=TEAL)
    d.label(426, 274, "每组 3,000 bit", anchor="start", color=TEAL)
    d.label(426, 305, "P1 在 0.75 s 到达 D", anchor="start", color=TEAL)
    d.label(426, 336, "P4 在 1.50 s 到达 D", anchor="start", color=TEAL, weight=700)
    d.line(228, 358, 228, 373, color=TEAL)
    d.label(360, 396, "0.50–0.75 s，三条链路同时发送 P3、P2、P1。", color=TEAL, weight=600)
    d.write()


def openflow():
    d = Diagram("net09-openflow-ports", "S3 和 S2 直接相连，为什么还要经过 S1？", 348, 720)
    d.label(360, 57, "以 h5 发往 h4 为例。数字是紧邻它的交换机端口号。", color=BLUE)
    for x, name in [(163, "S3"), (481, "S2")]:
        d.rect(x, 148, 76, 88, GREEN, stroke=TEAL)
        d.label(x+38, 199, name, size=21, weight=700, color=TEAL)
    d.rect(322, 77, 76, 50, GREEN, stroke=TEAL)
    d.label(360, 109, "S1", size=21, weight=700, color=TEAL)
    for x, y, host, ip, active in [
        (13, 135, "h6", "10.3.0.6", False), (13, 199, "h5", "10.3.0.5", True),
        (603, 135, "h3", "10.2.0.3", False), (603, 199, "h4", "10.2.0.4", True),
    ]:
        d.box(x, y, 104, 50, f"{host}\n{ip}", GREEN if active else PALE)
        start, end = (117, 163) if x == 13 else (557, 603)
        d.line(start, y+25, end, y+25, color=TEAL if active else BLUE, arrow=active, width=2.5)
    d.line(201, 148, 201, 102, color=TEAL, width=3)
    d.line(201, 102, 322, 102, color=TEAL, arrow=True, width=3)
    d.line(398, 102, 519, 102, color=TEAL, width=3)
    d.line(519, 102, 519, 148, color=TEAL, arrow=True, width=3)
    d.line(239, 197, 481, 197, color=BLUE, dash=True)
    d.label(360, 184, "本次未选的直连链路", color=BLUE)
    for x, y, number, color in [
        (143, 151, 1, BLUE), (143, 215, 2, TEAL), (216, 138, 3, TEAL),
        (303, 93, 1, TEAL), (415, 93, 4, TEAL), (503, 138, 2, TEAL),
        (577, 151, 3, BLUE), (577, 215, 4, TEAL), (253, 188, 4, BLUE), (467, 188, 1, BLUE),
    ]:
        d.label(x, y, str(number), color=color, weight=700, size=17)
    d.line(22, 270, 698, 270, color="#bfd1d9", width=1)
    for x, name, ports, check in [
        (122, "S3", "2 → 3", "匹配源和目的网段"),
        (360, "S1", "1 → 4", "再检查入端口 1"),
        (598, "S2", "2 → 4", "入端口 2，目的为 h4"),
    ]:
        d.label(x, 298, f"{name}   {ports}", color=TEAL, weight=700, size=18)
        d.label(x, 326, check, color=INK)
    d.write()


if __name__ == "__main__":
    pipeline()
    openflow()
