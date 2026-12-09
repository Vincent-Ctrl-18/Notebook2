"""Generate the database and machine-learning diagrams used in the chapter notes."""

from html import escape
from pathlib import Path


OUT = Path(__file__).resolve().parents[1]
INK = "#233a39"
MUTED = "#4f6663"
LINE = "#8fa4a0"
PAPER = "#f8fbfa"
GREEN = "#176754"
LIGHT_GREEN = "#e2f2e9"
BLUE = "#235f85"
LIGHT_BLUE = "#e7f1f8"
AMBER = "#875122"
LIGHT_AMBER = "#f6eadb"


class Diagram:
    def __init__(self, width, height, title, description):
        self.elements = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="description">{escape(description)}</desc>',
            '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif}path,line{stroke-linejoin:round;stroke-linecap:round}</style>',
        ]
        self.rect(0, 0, width, height, PAPER, stroke="none")

    def rect(self, x, y, width, height, fill, stroke=INK, radius=0):
        self.elements.append(
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        )

    def text(self, x, y, value, size=17, color=INK, align="middle", weight=500):
        self.elements.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{align}" dominant-baseline="central" font-weight="{weight}">{escape(value)}</text>'
        )

    def path(self, shape, color=INK, width=1.6, fill="none", dash=""):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        self.elements.append(f'<path d="{shape}" fill="{fill}" stroke="{color}" stroke-width="{width}"{pattern}/>')

    def line(self, x1, y1, x2, y2, color=INK, width=1.6, dash=""):
        self.path(f"M{x1} {y1} L{x2} {y2}", color, width, dash=dash)

    def ellipse(self, x, y, rx, ry, fill, stroke=INK, dash=""):
        pattern = f' stroke-dasharray="{dash}"' if dash else ""
        self.elements.append(
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{pattern}/>'
        )

    def entity(self, x, y, label, weak=False, width=86):
        self.rect(x - width / 2, y - 18, width, 36, LIGHT_BLUE)
        if weak:
            self.rect(x - width / 2 + 4, y - 14, width - 8, 28, "none")
        self.text(x, y, label, weight=700)

    def relationship(self, x, y, label, identifying=False, width=41):
        self.path(f"M{x-width} {y} L{x} {y-22} L{x+width} {y} L{x} {y+22} Z", fill=LIGHT_GREEN)
        if identifying:
            self.path(f"M{x-width+7} {y} L{x} {y-17} L{x+width-7} {y} L{x} {y+17} Z", width=1.1)
        self.text(x, y, label, 15, weight=670)

    def attribute(self, x, y, label, kind="", radius=None):
        radius = radius or max(len(label) * 7.6 + 9, 30)
        self.ellipse(x, y, radius, 15, PAPER, dash="4 3" if kind == "derived" else "")
        if kind == "multi":
            self.ellipse(x, y, radius - 4, 11, "none")
        self.text(x, y, label, 14)
        if kind in {"key", "partial"}:
            half_label = len(label) * 7
            self.line(x - half_label, y + 9, x + half_label, y + 9,
                      width=1.15, dash="3 2" if kind == "partial" else "")

    def box(self, x, y, label, width=128, fill=LIGHT_BLUE):
        self.rect(x - width / 2, y - 15, width, 30, fill, radius=5)
        self.text(x, y, label, 14)

    def arrow(self, x1, y1, x2, y2, color=INK):
        from math import atan2, cos, pi, sin

        self.line(x1, y1, x2, y2, color)
        direction = atan2(y2 - y1, x2 - x1)
        self.path(
            f"M{x2 - 8 * cos(direction-pi/6):.1f} {y2 - 8 * sin(direction-pi/6):.1f} "
            f"L{x2} {y2} L{x2 - 8 * cos(direction+pi/6):.1f} {y2 - 8 * sin(direction+pi/6):.1f}",
            color,
        )

    def save(self, slug):
        (OUT / f"{slug}.svg").write_text("\n".join([*self.elements, "</svg>", ""]), encoding="utf8", newline="\n")


def horizontal_relationship(d, left, relation, right, y, first, second):
    d.line(left, y, right, y)
    d.text((left + relation) / 2, y - 13, first, 13, GREEN)
    d.text((relation + right) / 2, y - 13, second, 13, GREEN)


def bank():
    d = Diagram(760, 268, "银行的 Chen 实体联系图",
                "支行一对多聘用员工，员工多对多服务用户。每个属性独占一个椭圆，三处主码使用实线下划线。")
    y = 130
    groups = (
        (120, "支行", [(57, 47, "支行名", "key"), (170, 47, "经理名", ""),
                       (54, 208, "地址", ""), (170, 208, "联系电话", "")]),
        (380, "员工", [(320, 47, "员工号", "key"), (436, 47, "姓名", ""),
                       (281, 208, "性别", ""), (380, 231, "岗位", ""), (479, 208, "工资", "")]),
        (640, "用户", [(578, 47, "用户号", "key"), (696, 47, "姓名", ""),
                       (572, 208, "年龄", ""), (647, 231, "性别", ""), (722, 208, "住址", "")]),
    )
    horizontal_relationship(d, 120, 250, 380, y, "1", "n")
    horizontal_relationship(d, 380, 510, 640, y, "m", "n")
    for owner, label, attrs in groups:
        for x, ay, _, _ in attrs:
            d.line(owner, y, x, ay, LINE)
        d.entity(owner, y, label)
        for attr in attrs:
            d.attribute(*attr)
    d.relationship(250, y, "聘用")
    d.relationship(510, y, "服务")
    d.save("db07-er-bank")


def weak():
    d = Diagram(710, 232, "弱实体与标识联系",
                "职工工号为主码，双矩形亲属的局部标识是亲属姓名，标识联系有使用双菱形。")
    y = 103
    d.line(158, y, 545, y)
    d.line(355, y + 4, 545, y + 4)
    d.text(247, y - 15, "1", 16, GREEN)
    d.text(460, y - 15, "n", 16, GREEN)
    for owner, x, ay in ((158, 95, 42), (545, 470, 42), (545, 629, 42)):
        d.line(owner, y, x, ay, LINE)
    d.entity(158, y, "职工")
    d.relationship(355, y, "有", identifying=True, width=47)
    d.entity(545, y, "亲属", weak=True)
    d.attribute(95, 42, "工号", "key")
    d.attribute(470, 42, "亲属姓名", "partial")
    d.attribute(629, 42, "亲属关系")
    d.text(355, 166, "亲属必须对应一位职工，职工可以没有亲属。", 16, MUTED)
    d.text(355, 199, "局部标识用虚线下划线，建表时主码为（工号，亲属姓名）。", 15, BLUE)
    d.save("db07-er-weak-entity")


def extended():
    d = Diagram(760, 240, "单值、多值、派生和复合属性",
                "职工号有实线下划线，电话为双线椭圆、年龄为虚线椭圆，复合地址连六个分量。")
    base_attrs = [(61, 39, "职工号", "key"), (161, 39, "姓名", ""), (260, 39, "出生日期", ""),
                  (371, 39, "电话号码", "multi"), (103, 112, "年龄", "derived"), (373, 127, "地址", "")]
    components = [(250, 183, "省"), (326, 217, "市"), (410, 183, "邮政编码"), (512, 217, "街道号"),
                  (617, 183, "街道名"), (704, 217, "楼栋号")]
    for x, y, _, _ in base_attrs:
        d.line(243, 105, x, y, LINE)
    for x, y, _ in components:
        d.line(373, 127, x, y, LINE)
    d.entity(243, 105, "职工")
    for attr in base_attrs:
        d.attribute(*attr)
    for attr in components:
        d.attribute(*attr)
    d.save("db07-er-extended")


def integrated():
    d = Diagram(760, 306, "集成后的产品、零件和材料 E-R 图",
                "产品多对多组成零件，联系属性是零件数；零件多对一消耗材料，联系属性是耗用量。")
    y = 125
    horizontal_relationship(d, 117, 250, 380, y, "m", "n")
    horizontal_relationship(d, 380, 510, 649, y, "m", "1")
    groups = (
        (117, "产品", [(59, 48, "编号", "key"), (159, 48, "性能参数", ""), (58, 218, "价格", "")]),
        (380, "零件", [(321, 48, "零件号", "key"), (422, 48, "规格", "")]),
        (649, "材料", [(593, 48, "材料名", "key"), (700, 48, "库存量", ""), (693, 218, "价格", "")]),
    )
    for owner, label, attrs in groups:
        for x, ay, _, _ in attrs:
            d.line(owner, y, x, ay, LINE)
        d.entity(owner, y, label)
        for attr in attrs:
            d.attribute(*attr)
    for x, name, label in ((250, "组成", "零件数"), (510, "消耗", "单件耗用量")):
        d.line(x, y, x, 218, LINE)
        d.relationship(x, y, name)
        d.attribute(x, 218, label)
    d.text(380, 269, "产品的材料用量 = 同种材料各项（零件数 × 单件耗用量）之和", 16, BLUE)
    d.save("db07-er-integrated")


def school():
    d = Diagram(760, 330, "学校的 Chen 实体联系图",
                "系、班级、学生、课程与教研室、教员、研究生两条主线连在一起。教员号、姓名和职称各占一个属性椭圆。")
    def chain(y, labels, attrs, relations, counts):
        for i, (first, second) in enumerate(counts):
            x = 59 + i * 214
            horizontal_relationship(d, x, x + 107, x + 214, y, first, second)
        for i, (name, attr) in enumerate(zip(labels, attrs)):
            x = 59 + i * 214
            ay = y - 58 if y < 150 else y + 58
            d.line(x, y, x, ay, LINE)
            d.entity(x, y, name)
            d.attribute(x, ay, attr, "key")
        for i, name in enumerate(relations):
            d.relationship(166 + i * 214, y, name)

    d.line(59, 90, 59, 226)
    d.text(78, 126, "1", 13, GREEN)
    d.text(78, 191, "n", 13, GREEN)
    d.relationship(59, 158, "设有")
    chain(90, ("系", "班级", "学生", "课程"), ("系号", "班级号", "学号", "课程号"),
          ("设置", "归班", "选修"), (("1", "n"), ("1", "n"), ("m", "n")))
    teacher_attributes = ((185, "姓名"), (361, "职称"))
    for x, _ in teacher_attributes:
        d.line(273, 226, x, 295, LINE)
    chain(226, ("教研室", "教员", "研究生"), ("教研室号", "教员号", "研究生号"),
          ("任职", "指导"), (("1", "n"), ("1", "n")))
    for x, name in teacher_attributes:
        d.attribute(x, 295, name)
    d.text(655, 221, "指导须核对教员职称", 15, BLUE)
    d.text(655, 247, "教授或副教授可作导师", 14, MUTED)
    d.save("db07-er-school")


def factory():
    d = Diagram(760, 341, "工厂的 Chen 实体联系图",
                "区别普通多对多联系与产品、零件组合参与的存放关系。材料类别与仓库也有存放联系。")
    d.line(74, 90, 615, 90)
    for x, label in ((145, "m"), (278, "n"), (414, "m"), (550, "n")):
        d.text(x, 77, label, 13, GREEN)
    d.line(205, 90, 205, 216, BLUE, dash="5 4")
    d.line(205, 216, 410, 216)
    d.text(340, 201, "n", 13, GREEN)
    d.text(222, 132, "m", 13, GREEN)
    d.line(615, 90, 615, 278)
    d.line(615, 278, 410, 278)
    d.line(410, 216, 410, 278)
    for x, y, label in ((632, 123, "n"), (632, 229, "1"), (555, 265, "m"), (426, 243, "n")):
        d.text(x, y, label, 13, GREEN)
    entities = ((74, 90, 40, "产品", "产品号"), (350, 90, 40, "零件", "零件号"),
                (615, 90, 40, "原材料", "材料号"), (410, 216, 166, "仓库", "仓库号"),
                (615, 278, 320, "材料类别", "类别号"))
    for x, y, ay, label, key in entities:
        d.line(x, y, x, ay, LINE)
        d.entity(x, y, label)
        d.attribute(x, ay, key, "key")
    for x, y, label, width in ((205, 90, "组成", 39), (477, 90, "制成", 39),
                                (205, 216, "按产品存放", 65), (615, 176, "归类", 39),
                                (501, 278, "按类别存放", 65)):
        d.relationship(x, y, label, width=width)
    d.save("db07-er-factory")


def hospital():
    d = Diagram(760, 350, "医院的 Chen 实体联系图",
                "按联系分别记录医生所属科室、主任、病房归属、诊疗和主治。唯一标识为实线下划线。")
    d.line(117, 126, 390, 126)
    d.line(117, 126, 117, 279)
    d.line(117, 126, 256, 223)
    d.line(256, 223, 390, 126)
    d.line(390, 126, 664, 126)
    d.line(390, 126, 527, 223)
    d.line(527, 223, 664, 126)
    groups = (
        (117, 126, "科室", ((57, 44, "科室名", "key"), (146, 27, "地址", ""), (182, 70, "电话", ""))),
        (390, 126, "医生", ((265, 58, "工作证号", "key"), (320, 26, "年龄", ""), (390, 43, "姓名", ""),
                           (462, 26, "职称", ""), (515, 61, "性别", ""))),
        (664, 126, "住院病人", ((605, 63, "身份证号", "key"), (672, 29, "姓名", ""), (722, 65, "性别", ""))),
        (117, 279, "病房", ((60, 323, "病房号", "key"), (179, 323, "床位号", ""))),
    )
    for x, y, label, attrs in groups:
        for ax, ay, _, _ in attrs:
            d.line(x, y, ax, ay, LINE)
        d.entity(x, y, label)
        for attr in attrs:
            d.attribute(*attr)
    for x, y, label in ((256, 126, "所属科室"), (117, 198, "隶属房间"), (256, 223, "设主任"),
                         (527, 126, "诊疗"), (527, 223, "主治")):
        d.relationship(x, y, label, width=50)
    for x, y, factor in ((181, 108, "1"), (326, 108, "n"), (135, 151, "1"), (135, 251, "n"),
                         (181, 191, "0..1"), (321, 195, "1"), (454, 108, "m"), (599, 108, "n"),
                         (452, 193, "1"), (600, 193, "n")):
        width = 30 if len(factor) > 1 else 14
        d.rect(x - width / 2, y - 8, width, 16, PAPER, stroke="none")
        d.text(x, y, factor, 13, GREEN)
    d.text(490, 281, "主任须属于该科室", 15, BLUE)
    d.text(490, 311, "主治须也在该病人的诊疗医生中", 15, BLUE)
    d.save("db07-er-hospital")


def joins():
    d = Diagram(720, 294, "连接保留哪一侧的行",
                "左表有键1、2，右表有键2、3。四种连接分别显示匹配与空值填充结果。")
    d.text(360, 28, "左表 L（键 1、2）   ·   右表 R（键 2、3）   ·   按键相等连接", 18, weight=680)
    for i, (name, kept) in enumerate((("内连接", (False, True, False)),
                                      ("左外连接", (True, True, False)),
                                      ("右外连接", (False, True, True)),
                                      ("全外连接", (True, True, True)))):
        x = 91 + 179 * i
        d.text(x, 68, name, 18, weight=680)
        d.ellipse(x - 24, 130, 39, 36, LIGHT_BLUE if kept[0] else PAPER, BLUE)
        d.ellipse(x + 24, 130, 39, 36, LIGHT_GREEN if kept[2] else PAPER, GREEN)
        d.path(f"M{x} 102 Q{x+30} 130 {x} 158 Q{x-30} 130 {x} 102Z", GREEN, 1, LIGHT_AMBER)
        d.text(x-42, 132, "1", 16, BLUE if kept[0] else MUTED)
        d.text(x, 132, "2", 16, AMBER)
        d.text(x+42, 132, "3", 16, GREEN if kept[2] else MUTED)
        for j, (present, values) in enumerate(zip(kept, ("(1, NULL)", "(2, 2)", "(NULL, 3)"))):
            y = 191 + 24*j
            d.text(x, y, values if present else "—", 15, INK if present else LINE)
        if i < 3:
            d.line(x+90, 56, x+90, 254, LINE, 1)
    d.text(360, 272, "括号内为（L.键，R.键）。同一个键有多行时，所有符合条件的行对都要输出。", 14, MUTED)
    d.save("db03-joins-venn")


def checkpoint_timeline():
    diagram = Diagram(
        800, 460, "检查点恢复的五类事务",
        "T1 在检查点前提交，无需处理。T2、T4 在检查点后、故障前提交，按日志正向重做。"
        "T3、T5 在故障时仍活动，按日志反向撤销，其中 T3 的撤销跨过检查点。",
    )
    checkpoint, failure = 287, 577
    diagram.text(400, 25, "检查点恢复的五类事务", 21, weight=700)
    diagram.text(checkpoint, 60, "T_c · 检查点", 17, BLUE, weight=700)
    diagram.text(failure, 60, "T_f · 故障点", 17, AMBER, weight=700)
    diagram.text(693, 60, "恢复动作", 16, weight=700)
    diagram.line(checkpoint, 77, checkpoint, 326, BLUE, dash="6 5")
    diagram.line(failure, 77, failure, 326, AMBER, dash="6 5")

    lanes = (
        # The T2 commit precedes the T4 start, as in Example 8.6.
        ("T₁", 102, 86, 222, "已提交", "无需处理", "检查点已落盘", MUTED, "#e7ecea"),
        ("T₂", 150, 134, 339, "已提交", "REDO", "正向使用后像", GREEN, LIGHT_GREEN),
        ("T₃", 198, 180, failure, "未完成", "UNDO", "逆向跨过检查点", AMBER, LIGHT_AMBER),
        ("T₄", 246, 370, 458, "已提交", "REDO", "正向使用后像", GREEN, LIGHT_GREEN),
        ("T₅", 294, 486, failure, "未完成", "UNDO", "逆向用前像", AMBER, LIGHT_AMBER),
    )
    for name, y, start, end, status, action, detail, color, fill in lanes:
        diagram.text(52, y, name, 18, align="start", weight=700)
        diagram.rect(start, y - 9, end - start, 18, fill, color, radius=5)
        diagram.ellipse(start, y, 4, 4, color, color)
        if status == "已提交":
            diagram.ellipse(end, y, 4, 4, color, color)
        else:
            diagram.line(end, y - 11, end, y + 11, color, width=2)
        diagram.text(end - 12, y, status, 13, color, "end")
        diagram.text(615, y - 8, action, 16, color, "start", weight=700)
        diagram.text(615, y + 11, detail, 13, MUTED, "start")

    diagram.arrow(84, 326, 600, 326)
    diagram.text(609, 326, "日志时间", 14, MUTED, "start")
    diagram.line(35, 345, 766, 345, LINE)
    diagram.text(40, 369, "分类 · 正向扫描", 15, BLUE, "start")
    diagram.arrow(checkpoint, 369, failure, 369, BLUE)
    diagram.text(613, 369, "由检查点看到故障", 13, MUTED, "start")
    diagram.text(40, 402, "撤销 · 反向扫描", 15, AMBER, "start")
    diagram.arrow(failure, 402, 180, 402, AMBER)
    diagram.text(613, 402, "有时需早于检查点", 13, MUTED, "start")
    diagram.text(40, 435, "重做 · 正向扫描", 15, GREEN, "start")
    diagram.arrow(checkpoint, 435, failure, 435, GREEN)
    diagram.text(613, 435, "重放已提交更新", 13, MUTED, "start")
    diagram.line(checkpoint, 379, checkpoint, 422, BLUE, dash="4 5")
    diagram.save("db08-checkpoint-timeline")


def two_phase_locking():
    d = Diagram(720, 283, "基本两段锁和严格两段锁",
                "两个例子依次获得 S(A)、X(B)、X(C)，基本 2PL 提前释放，严格 2PL 持有写锁到提交。")
    for index, (title, trace, first_release) in enumerate((
        ("基本 2PL", "M54 206 H93 V168 H139 V130 H185 V92 H225 V130 H262 V168 H289 V206 H321", 225),
        ("严格 2PL", "M54 206 H93 V168 H139 V130 H185 V92 H225 V130 H289 V206 H321", 225),
    )):
        x = 360 * index
        d.text(x + 191, 28, title, 18, weight=700)
        d.arrow(x + 53, 207, x + 331, 207)
        d.arrow(x + 53, 207, x + 53, 61)
        for i in range(1, 4):
            y = 206 - i*38
            d.line(x+53, y, x+313, y, LINE, .7, "4 4")
            d.text(x+37, y, str(i), 13, MUTED)
        d.text(x + 80, 56, "持锁数", 13, MUTED)
        d.text(x + 124, 78, "扩展期", 14, BLUE)
        d.text(x + 255, 78, "收缩期", 14, GREEN)
        d.line(x+first_release, 90, x+first_release, 207, AMBER, 1, "4 4")
        d.line(x+289, 100, x+289, 207, LINE, 1, "4 4")
        d.elements.append(f'<g transform="translate({x} 0)">')
        d.path(trace, BLUE if index == 0 else GREEN, 3)
        d.elements.append("</g>")
        d.text(x+225, 230, "释放 S(A)", 13, MUTED)
        d.text(x+292, 253, "提交", 13, INK)
        d.text(x+321, 230, "时间", 13, MUTED)
    d.line(359, 30, 359, 257, LINE, 1)
    d.save("db09-2pl-phases")


def pruning():
    d = Diagram(720, 309, "同一组验证样本上的前剪枝与后剪枝",
                "四个验证样本上的完整树正确四个。根的单层划分得两分，前剪枝停止；后剪枝保留使局部正确率提高的子树。")
    for i, (title, score) in enumerate((("未剪枝", "4 / 4"), ("前剪枝", "2 / 4"), ("后剪枝", "4 / 4"))):
        x = 120 + 240*i
        d.text(x, 29, title, 18, weight=700)
        if i != 1:
            for sign, label in ((-1, "A=0"), (1, "A=1")):
                bx = x + 58*sign
                d.line(x, 72, bx, 137, LINE)
                d.text((x+bx)/2+12*sign, 100, label, 12, MUTED)
                for branch, prediction in ((-1, "负" if sign == -1 else "正"),
                                          (1, "正" if sign == -1 else "负")):
                    px = bx + 24*branch
                    d.line(bx, 137, px, 195, LINE)
                    d.text((bx+px)/2+9*branch, 163, f"B={0 if branch==-1 else 1}", 11, MUTED)
                    d.box(px, 195, prediction, width=39, fill=LIGHT_GREEN)
                d.box(bx, 137, "B", width=45)
            d.box(x, 72, "A", width=45)
        else:
            d.box(x, 72, "多数叶：负", width=115, fill=LIGHT_AMBER)
            d.text(x, 118, "立即按 A 切分", 15, MUTED)
            d.text(x, 143, "验证正确率仍为 2/4", 15, MUTED)
            d.text(x, 169, "按严格改善规则停止", 14, AMBER)
        d.text(x, 232, f"验证正确 {score}", 16, GREEN if i != 1 else AMBER, weight=700)
        if i < 2:
            d.line(x+120, 39, x+120, 248, LINE, 1)
    d.text(360, 275, "每个 A 分支内部，切 B 后从 1/2 提升到 2/2，后剪枝保留两棵子树。", 15, BLUE)
    d.save("ml06-tree-pruning")


def ensemble():
    d = Diagram(720, 296, "装袋和 AdaBoost 的训练与合并",
                "装袋的三个自助样本互不依赖；AdaBoost 每轮的误分改变下一轮的样本权重后才能训练。")
    d.text(360, 26, "装袋（Bagging）", 17, weight=700)
    for x, suffix in ((140, "A"), (360, "B"), (580, "C")):
        d.box(x, 70, f"自助样本 {suffix}", width=135)
        d.arrow(x, 86, x, 102)
        d.box(x, 119, f"模型 {suffix}", width=115, fill=LIGHT_GREEN)
        d.arrow(x, 136, 360 + (x-360)*.35, 159, GREEN)
    d.box(360, 175, "多数投票或取平均", width=190, fill=LIGHT_GREEN)
    d.line(44, 202, 676, 202, LINE, 1)
    d.text(360, 223, "AdaBoost", 17, weight=700)
    for x, label in ((79, "训练 h₁"), (231, "提高错分权重"), (390, "训练 h₂ …"),
                     (586, "按 αₜ 加权投票")):
        d.box(x, 266, label, width=130 if x<500 else 166, fill=LIGHT_AMBER)
    for x1,x2 in ((145, 165), (297, 324), (456, 502)):
        d.arrow(x1, 266, x2, 266, AMBER)
    d.save("ml07-bagging-vs-boosting")


def mdp():
    d = Diagram(720, 278, "Bellman 备份的动作层和后继层",
                "缺水状态在策略下混合两个动作值，每个动作值分别按概率累计即时奖赏和后继状态折扣值。")
    d.ellipse(360, 47, 95, 23, PAPER, BLUE)
    d.text(360, 47, "V(缺水)", 16, BLUE, weight=700)
    for x, action in ((186, "浇水"), (534, "不浇水")):
        d.arrow(360, 71, x, 118, BLUE)
        d.ellipse(x, 142, 81, 23, LIGHT_BLUE, BLUE)
        d.text(x, 142, f"Q(缺水, {action})", 15, BLUE, weight=700)
        d.text((360+x)/2, 78, f"π({action}｜缺水)", 13, MUTED)
    for sx, tx, label, p in ((186, 91, "V(缺水)", "0.5，−1"), (186, 274, "V(健康)", "0.5，+1"),
                             (534, 446, "V(缺水)", "0.4，−1"), (534, 629, "V(凋亡)", "0.6，−100")):
        d.arrow(sx, 167, tx, 215, GREEN)
        d.rect((sx+tx)/2 - 34, 171, 68, 17, PAPER, stroke="none")
        d.text((sx+tx)/2, 179, p, 13, MUTED)
        d.ellipse(tx, 234, 64, 18, PAPER, GREEN)
        d.text(tx, 234, label, 15, GREEN)
    d.text(360, 267, "沿边读概率 p、即时奖赏 r。向上按 p 汇总 r + γV，再按策略汇总动作值。", 14, MUTED)
    d.save("ml10-mdp-backup")


if __name__ == "__main__":
    for draw in (bank, weak, extended, integrated, school, factory, hospital, joins,
                 checkpoint_timeline, two_phase_locking, pruning, ensemble, mdp):
        draw()
