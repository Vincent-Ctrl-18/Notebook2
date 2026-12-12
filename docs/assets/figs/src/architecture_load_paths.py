"""Rebuild the two architecture chapter openers with the site's native SVG palette."""

from system_plates import BLUE, GOLD, INK, LINE, MINT, MIST, PAPER, SAND, SKY, SUB, TEAL, Plate


class Paths(Plate):
    """Orthogonal wires and selectors, in a 720-unit diagram with selectable text."""

    def __init__(self, title, description, height):
        super().__init__(title, description, height)
        self.parts.append("<defs>")
        for color in (BLUE, TEAL, GOLD, SUB):
            self.parts.append(
                f'<marker id="arrow-{color[1:]}" viewBox="0 0 10 10" refX="9" refY="5" '
                f'markerWidth="10" markerHeight="10" markerUnits="userSpaceOnUse" orient="auto">'
                f'<path d="M0 0 L10 5 L0 10 L2 5 Z" fill="{color}"/></marker>'
            )
        self.parts.append("</defs>")

    def wire(self, d, color, dashed=False):
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        width = 1.6 if color == SUB else 2.5
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
            f' stroke-linejoin="round"{dash} marker-end="url(#arrow-{color[1:]})"/>'
        )

    def center(self, x, y, text, color=INK, size=16, bold=False, mono=False):
        self.label(x, y, text, size, color, "middle", bold, mono)

    def block(self, x, y, w, title, detail, fill=MIST, ink=INK):
        self.box(x, y, w, 66, fill, LINE, 6)
        self.center(x + w/2, y + 26, title, ink, 17, True)
        self.center(x + w/2, y + 50, detail, ink, 16)

    def selector(self, x, y, upper, lower, ink, tint, select_top):
        """An unselected input still carries a value. Highlight only the chosen route."""
        self.parts.append(
            f'<path d="M{x} {y} l76 18 v80 l-76 18 Z" fill="{PAPER}" stroke="{ink}" stroke-width="1.6"/>'
        )
        for offset, text, active in [(27, upper, select_top), (89, lower, not select_top)]:
            if active:
                self.box(x + 9, y + offset - 11, 53, 22, tint, radius=4)
            self.center(x + 36, y + offset + 5, text, ink if active else SUB, 16, active)


def load_branch_loops():
    p = Paths("寄存器和 PC 各自记住什么？",
              "第一拍，加载地址为 0x200，读到的 7 写回 x5。第四拍，x7 和 x10 相等，"
              "分支目标为 0x10C 加 12，PC 更新为 0x118。", 506)
    p.label(26, 72, "第 1 拍", 17, TEAL, bold=True)
    p.label(113, 72, "ld  x5, 0(x6)", 18, mono=True)
    p.label(691, 72, "写回选择器", 16, SUB, "end")

    # The ALU result feeds two inputs. LD selects the memory value, not its address.
    p.box(27, 98, 130, 99, MINT, LINE, 6)
    p.center(92, 123, "寄存器堆", TEAL, 17, True)
    p.center(92, 146, "x6 = 0x200", TEAL, 17, mono=True)
    p.line(28, 158, 156, 158, "#aad3c6")
    p.center(92, 183, "写入 x5", TEAL)
    p.block(214, 98, 117, "加法器", "0x200 + 0")
    p.block(405, 98, 103, "数据存储器", "读出 7", MINT, TEAL)
    p.selector(565, 104, "内存", "运算", TEAL, MINT, True)
    p.wire("M157 131 H214", TEAL)
    p.wire("M273 186 V164", TEAL)
    p.center(273, 205, "指令中的 0", SUB)
    p.wire("M331 131 H405", TEAL)
    p.center(368, 120, "0x200", TEAL, 16, True, True)
    p.wire("M368 131 V193 H565", SUB)
    p.point(368, 131, 2.5, TEAL, TEAL)
    p.center(460, 184, "加法器的结果", SUB, 15)
    p.wire("M508 131 H565", TEAL)
    p.center(536, 120, "7", TEAL, 17, True, True)
    p.wire("M641 162 H680 V246 H92 V197", TEAL)
    p.center(368, 236, "拍末，x5 写入从内存读出的 7", TEAL, 17, True)

    # Both candidate addresses use the branch instruction's PC as the base.
    p.line(26, 268, 694, 268)
    p.label(26, 299, "第 4 拍", 17, BLUE, bold=True)
    p.label(113, 299, "beq  x7, x10, done", 18, mono=True)
    p.label(691, 299, "下一地址选择器", 16, SUB, "end")
    p.block(27, 358, 130, "当前 PC", "0x10C", SKY, BLUE)
    p.block(222, 315, 134, "顺序地址", "0x10C + 4")
    p.block(222, 400, 134, "分支目标", "0x10C + 12", SKY, BLUE)
    p.selector(565, 333, "顺序", "分支", BLUE, SKY, False)
    p.wire("M157 391 H187 V348 H222", SUB)
    p.wire("M157 391 H187 V433 H222", BLUE)
    p.point(187, 391, 2.5, BLUE, BLUE)
    p.wire("M356 348 H529 V360 H565", SUB)
    p.center(438, 339, "0x110", SUB, 17, False, True)
    p.wire("M356 433 H529 V422 H565", BLUE)
    p.center(438, 423, "0x118", BLUE, 17, True, True)
    p.wire("M641 391 H680 V485 H92 V424", BLUE)
    p.center(511, 474, "拍末，PC 写入 0x118", BLUE, 17, True)
    p.box(367, 366, 181, 33, SAND, radius=5)
    p.center(457, 388, "x7 = x10，选分支", GOLD, 16, True)
    p.wire("M548 383 H565", GOLD, dashed=True)
    p.save("co04-load-branch-loops.svg")


def load_cache_path():
    p = Paths("一次加载怎样取回 4 B？",
              "地址翻译成功后，0x20 在两级缓存都未命中，主存提供 16 B 的缓存行，"
              "其中的前 4 B 交给处理器。地址翻译发生缺页异常时，内核才可能从磁盘读页。", 423)
    p.label(26, 69, "地址翻译成功，沿蓝线查找。沿绿线返回数据。", 16, SUB)
    p.block(26, 97, 132, "地址翻译", "检查读权限", SKY, BLUE)
    p.block(230, 97, 101, "L1 缓存", "缺失")
    p.block(405, 97, 101, "L2 缓存", "缺失")
    p.block(580, 97, 113, "主存", "页面在内存", MINT, TEAL)
    for x, end, label in [(158, 230, "0x20"), (331, 405, "查 L2"), (506, 580, "查主存")]:
        p.wire(f"M{x} 115 H{end}", BLUE)
        p.center((x + end)/2, 105, label, BLUE, 16, True)
    for x, end in [(580, 506), (405, 331)]:
        p.wire(f"M{x} 150 H{end}", TEAL)
        p.center((x + end)/2, 141, "16 B", TEAL, 16, True)

    # Keep the exceptional path to the left of the data return bus.
    p.wire("M280 163 V211", TEAL)
    p.label(310, 196, "填入 L1 的一行，共 16 B", 17, TEAL, bold=True)
    p.block(75, 210, 99, "处理器", "取 4 B", MINT, TEAL)
    p.wire("M220 243 H174", TEAL)
    for i in range(4):
        x = 220 + i*118
        fill, ink = (TEAL, PAPER) if i == 0 else (MIST, SUB)
        p.box(x, 211, 116, 64, fill, LINE, 4)
        p.center(x + 58, 236, f"第 {i} 项", ink, 16, True)
        p.center(x + 58, 260, f"0x{32 + 4*i:X}–0x{35 + 4*i:X}", ink, 16, mono=True)
    p.label(220, 301, "下次读 0x24，若这一行还在，L1 就能直接给出第 1 项。", 16, SUB)

    p.wire("M46 163 V364 H209", GOLD, dashed=True)
    p.center(123, 352, "发生缺页异常", GOLD, 16, True)
    p.block(209, 331, 149, "操作系统内核", "判断如何处理", SAND, GOLD)
    p.wire("M358 364 H580", GOLD, dashed=True)
    p.center(469, 352, "仅在需要调入时", GOLD, 16, True)
    p.block(580, 331, 113, "磁盘", "按页读取", SAND, GOLD)
    p.save("co05-load-cache-path.svg")


if __name__ == "__main__":
    load_branch_loops()
    load_cache_path()
