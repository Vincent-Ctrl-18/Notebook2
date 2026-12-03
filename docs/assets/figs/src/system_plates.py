"""Rebuild the native SVG teaching plates for the OS and architecture notes."""

from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent
INK = "#1a303b"
SUB = "#4a616c"
LINE = "#cfdbde"
PAPER = "#ffffff"
BLUE, SKY = "#1f5088", "#e6effa"
TEAL, MINT = "#146359", "#e0f3ec"
GOLD, SAND = "#88420b", "#fff0cd"
MIST = "#f1f5f5"


class Plate:
    def __init__(self, title, description, height):
        self.height = height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" '
            f'viewBox="0 0 720 {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<style>text{font-family:system-ui,"Microsoft YaHei",sans-serif}'
            '.num{font-family:Consolas,"Microsoft YaHei",monospace;font-variant-numeric:tabular-nums}</style>',
        ]
        self.box(1, 1, 718, height - 2, PAPER, LINE, 10)
        self.label(26, 38, title, 22, bold=True)

    def label(self, x, y, text, size=16, color=INK, anchor="start", bold=False, mono=False):
        weight = ' font-weight="700"' if bold else ''
        font = ' class="num"' if mono else ''
        self.parts.append(f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size}" '
                          f'text-anchor="{anchor}"{weight}{font}>{escape(str(text))}</text>')

    def box(self, x, y, w, h, fill, edge="none", radius=0):
        self.parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" '
                          f'rx="{radius}" fill="{fill}" stroke="{edge}"/>')

    def line(self, x1, y1, x2, y2, color=LINE, width=1, dashed=False):
        dash = ' stroke-dasharray="5 4"' if dashed else ''
        self.parts.append(f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" '
                          f'stroke="{color}" stroke-width="{width}"{dash}/>')

    def point(self, x, y, r, fill, edge=PAPER):
        self.parts.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" '
                          f'stroke="{edge}" stroke-width="2"/>')

    def save(self, file):
        (OUT / file).write_text("\n".join([*self.parts, "</svg>", ""]), encoding="utf-8")


def buddy_blocks():
    p = Plate("16 KiB 的块，哪一位决定伙伴？", "64 KiB 管理区的前两个 16 KiB 块起点是 0 和 16；"
              "以 KiB 作地址单位，异或 16 只改变第 4 位。", 325)
    p.label(26, 69, "相对起点按 KiB 编址，位号从右边的 0 数起。", color=SUB)
    x0, width = 48, 624
    for i, (label, tint, ink) in enumerate([("A", SKY, BLUE), ("B", MINT, TEAL), ("空闲", MIST, SUB)]):
        left, size = [0, 16, 32][i], [16, 16, 32][i]
        x = x0 + left * width / 64
        p.box(x, 106, size * width / 64, 38, tint, PAPER)
        p.label(x + size * width / 128, 132, label + f" · {size} KiB", 17, ink, "middle", True)
    for off in (0, 16, 32, 64):
        x = x0 + off * width / 64
        p.line(x, 96, x, 105, SUB)
        p.label(x, 91, str(off), 14, SUB, "middle", mono=True)
    p.label(35, 200, "A 的起点", 18)
    p.label(35, 256, "伙伴起点", 18)
    for j, bit in enumerate(range(5, -1, -1)):
        x = 167 + 52*j
        p.label(x + 22, 172, str(bit), 14, SUB, "middle", mono=True)
        for y, num in ((179, 0), (235, 16)):
            focus = bit == 4
            p.box(x, y, 44, 34, SAND if focus else MIST, GOLD if focus else LINE, 3)
            p.label(x+22, y+24, str((num >> bit) & 1), 20, GOLD if focus else INK, "middle", True, True)
    p.label(503, 202, "= 0 KiB", 19, BLUE, mono=True)
    p.label(503, 258, "= 16 KiB", 19, TEAL, mono=True)
    p.line(241, 214, 241, 234, GOLD, 2)
    p.label(26, 301, "掩码 010000 只选中权值为 16 的一位；再异或一次就回到 A。", 16, SUB)
    p.save("os09-buddy-bit.svg")


def round_robin():
    p = Plate("同一条时间轴上看运行与等待", "A、B、C 共用 CPU，时间片等于 2。"
              "条形表示运行，斜纹表示就绪等待。", 304)
    x0, tick = 116, 68
    p.label(26, 68, "时间片 q = 2，同刻先让新到进程入队。", color=SUB)
    p.parts.append('<defs><pattern id="waiting" width="7" height="7" patternUnits="userSpaceOnUse">'
                   '<rect width="7" height="7" fill="#fff4d9"/><path d="M-2 2L2 -2M0 7L7 0M5 9L9 5" '
                   'stroke="#cc9e54" stroke-width="1"/></pattern></defs>')
    for t in range(9):
        x = x0 + t*tick
        p.line(x, 99, x, 246)
        p.label(x, 91, t, 16, SUB, "middle", mono=True)
    for lane,(name, arrived, spans, wait, tint, ink) in enumerate([
        ("A",0,[(0,2),(5,7),(7,8)],(2,5), SKY, BLUE),
        ("B",1,[(2,4)],(1,2), MINT, TEAL),
        ("C",2,[(4,5)],(2,4), "#eeeaf8", "#624487"),
    ]):
        y=110+lane*47
        p.label(32,y+22,name,21,ink,bold=True)
        p.label(61,y+22,"进程",13,SUB)
        p.box(x0+wait[0]*tick,y,(wait[1]-wait[0])*tick,31,"url(#waiting)")
        p.label(x0+sum(wait)*tick/2,y+21,"等待",14,GOLD,"middle")
        for a,b in spans:
            p.box(x0+a*tick,y,(b-a)*tick,31,tint,ink,3)
            p.label(x0+(a+b)*tick/2,y+22,name+" 运行",15,ink,"middle",True)
        p.point(x0+arrived*tick,y+1,4.2,ink)
    p.label(26,279,"时刻 2 的队首顺序  B → C → A",16,INK,bold=True)
    p.label(352,279,"时刻 7 重新调度，A 继续运行。",16,SUB)
    p.save("os05-round-robin.svg")


def io_timing():
    p=Plate("一次 I/O 里，CPU 到底忙多久？","三条路线都以微秒为单位，横条表示从发起到完成的耗时，右栏只累计 CPU 为请求工作的时段。",343)
    p.label(26,68,"沿同一刻度量总延迟；只把蓝色段加起来，就得到 CPU 忙碌时间。",16,SUB)
    x0,scale=88,1.51
    for t in (0,60,120,180,240,300):
        x=x0+t*scale
        p.line(x,106,x,257)
        p.label(x,98,t,14,SUB,"middle",mono=True)
    p.label(566,98,"µs",14,SUB)
    p.label(611,98,"CPU 忙碌",15,BLUE,bold=True)
    specs=[("轮询",[(0,240,BLUE),(240,304,BLUE)],304),
           ("中断",[(0,240,MIST),(240,307,BLUE)],67),
           ("DMA",[(0,5,BLUE),(5,245,MINT),(245,248,BLUE)],8)]
    for i,(name,parts,busy) in enumerate(specs):
        y=111+i*54
        p.label(26,y+23,name,17,bold=True)
        for a,b,color in parts: p.box(x0+a*scale,y,(b-a)*scale,30,color)
        end=parts[-1][1]
        p.label(x0+end*scale+5,y+22,str(end),14,SUB,mono=True)
        p.label(613,y+23,f"{busy} µs",18,BLUE,bold=True,mono=True)
    p.line(x0+240*scale,111,x0+240*scale,141,PAPER,1.5)
    p.label(107,132,"循环检查设备",15,PAPER)
    p.label(475,132,"搬运",15,PAPER)
    p.label(107,186,"CPU 可做其他工作",15,SUB)
    p.label(455,186,"中断＋搬运",14,PAPER)
    p.label(112,240,"设备准备数据并直接传入主存",15,TEAL)
    p.label(26,291,"DMA 两端的短蓝段",17,INK,bold=True)
    p.label(26,319,"0–5 µs 配置设备；245–248 µs 处理完成中断。中间的 240 µs 由设备完成。",16,SUB)
    p.save("os12-io-timing.svg")


def replacement_order():
    p=Plate("命中两次以后，淘汰队首是谁？","在访问 5、1、2 后，FIFO 保留调入顺序，"
            "LRU 在命中时把页面移至队尾。接着缺页时 FIFO 淘汰 1，LRU 淘汰 5。",308)
    p.label(26,68,"三页都在内存。每格内的次序从最早到最近，左端是下次缺页的淘汰候选。",16,SUB)
    for j,h in enumerate(["第 7 步 · 调入 5","第 8 步 · 命中 1","第 9 步 · 命中 2"]):
        x=148+180*j
        p.label(x+73,100,h,15,SUB,"middle")
    for i,(name,subtitle,orders) in enumerate([("FIFO","按调入先后",[[1,2,5]]*3),("LRU","按最近访问",[[1,2,5],[2,5,1],[5,1,2]])]):
        y=115+76*i
        p.label(26,y+21,name,22,INK,bold=True,mono=True)
        p.label(26,y+42,subtitle,14,SUB)
        for j,row in enumerate(orders):
            x=148+180*j
            for n,page in enumerate(row):
                focus=n==0
                p.box(x+n*48,y,42,38,SAND if focus else MIST,GOLD if focus else LINE,4)
                p.label(x+n*48+21,y+26,page,21,GOLD if focus else INK,"middle",True,True)
            if j<2:p.label(x+155,y+25,"→",18,SUB)
    p.line(26,251,694,251)
    p.label(26,283,"下一步访问页 3",17,INK,bold=True)
    p.label(231,283,"FIFO 换走页 1",17,GOLD)
    p.label(448,283,"LRU 换走页 5",17,TEAL)
    p.save("os10-replacement-order.svg")




def cache_fields():
    p=Plate("同一组、同一偏移，怎样分清两个块？","两个 32 位地址的低五位相同。标记 0 与 1 分属不同内存块，都争组 5 的同一行。",337)
    p.label(26,68,"容量 32 B · 每块 4 B · 直接映射，故共有 8 组",16,SUB)
    cols=[(130,208,"标记 [31:5]",SKY,BLUE),(345,175,"组索引 [4:2]",SAND,GOLD),(527,164,"偏移 [1:0]",MINT,TEAL)]
    for x,width,name,_,ink in cols: p.label(x+width/2,104,name,17,ink,"middle",True)
    for j,(a,tag) in enumerate([("0x16","0"),("0x36","1")]):
        y=116+46*j
        p.label(26,y+26,a,21,bold=True,mono=True)
        for (x,width,_,tint,ink),digits in zip(cols,[tag,"101₂ = 5","10₂ = 2"]):
            p.box(x,y,width,35,tint,LINE,3)
            p.label(x+width/2,y+24,digits,19,ink,"middle",True)
    p.label(26,233,"组选行",17,bold=True)
    for group in range(8):
        x=129+72*group
        p.box(x,206,61,41,SAND if group==5 else MIST,GOLD if group==5 else LINE,4)
        p.label(x+30.5,232,group,19,GOLD if group==5 else SUB,"middle",group==5,True)
    p.line(26,267,693,267)
    p.label(26,293,"访问组 5 的前后",17,INK,bold=True)
    p.label(26,319,"块 5 带标记 0，块 13 带标记 1。组里只有一行，两个块不能同时留下。",16,SUB)
    p.save("co05-cache-address.svg")


def float_alignment():
    p=Plate("对齐指数后，在哪一位舍入？","两个示例加数在相同位权下相加。精确值 1.4375 位于 1.375 和 1.5 中间，"
            "四位有效数按最近偶数取 1.5。",384)
    p.label(26,67,"两项都写成指数 0；竖着对齐的两个 1 才有相同位权。",16,SUB)
    left,width=234,68
    for j,weight in enumerate(["1","½","¼","⅛","1/16","1/32"]):
        p.label(left+(j+.5)*width,103,weight,17,SUB,"middle")
    for i,(name,digits) in enumerate([("1.010₂ × 2⁰","101000"),("1.100₂ × 2⁻³","000110"),("精确和","101110")]):
        y=112+38*i
        p.label(26,y+23,name,17,INK,bold=i==2)
        for j,ch in enumerate(digits):
            x=left+j*width
            p.box(x,y,width-3,30,SKY if j<4 else SAND, PAPER,2)
            p.label(x+width/2-1,y+22,ch,18,BLUE if j<4 else GOLD,"middle",i==2,True)
    p.label(365,245,"保留四位",16,BLUE,"middle",True)
    p.label(581,245,"G=1，R=0",16,GOLD,"middle",True)
    p.label(26,244,"更低位全零，S=0。",15,SUB)
    p.line(70,302,650,302,LINE,3)
    for x,value,digits,color in [(95,"1.375","1.011₂",BLUE),(360,"1.4375","1.0111₂",GOLD),(625,"1.5","1.100₂",TEAL)]:
        p.point(x,302,7,color)
        p.label(x,288,value,19,color,"middle",True,True)
        p.label(x,331,digits,15,color,"middle")
    p.label(360,367,"到两端的距离都等于 0.0625，右端保留的末位为 0，选 1.5。",16,SUB,"middle")
    p.save("co03-float-alignment.svg")


def add_datapath():
    p=Plate("一条 ADD 同时准备两份写回值","蓝线把 PC 的顺序地址 0x104 送回 PC，绿色数据通路把 8 加 13 得到的 21 "
            "送回寄存器堆写数据端。目的寄存器 x7 在另一根线上指定。",345)
    p.label(26,69,"add x7, x5, x6",18,INK,bold=True,mono=True)
    p.label(250,69,"起始 PC = 0x100，寄存器 x5 = 8、x6 = 13。",16,SUB)
    p.parts.append('<defs>' + ''.join(
        f'<marker id="arrow-{name}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
        f'<path d="M0 0 L8 4 L0 8 Z" fill="{color}"/></marker>' for name,color in [("a",BLUE),("v",TEAL),("d",GOLD)])+'</defs>')
    def wire(path, color, kind, dashed=False):
        dash=' stroke-dasharray="5 4"' if dashed else ''
        p.parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"{dash} marker-end="url(#arrow-{kind})"/>')
    for x,y,w,h,label,tint,ink in [(41,165,69,64,"PC",SKY,BLUE),(152,165,91,64,"指令存储器",MIST,INK),
                                     (310,152,110,87,"寄存器堆",MINT,TEAL),(493,165,70,64,"ALU",MINT,TEAL),
                                     (602,165,86,64,"写回选择器",MIST,INK),(149,104,95,34,"加 4",SKY,BLUE)]:
        p.box(x,y,w,h,tint,LINE,5)
        p.label(x+w/2,y+h/2+5,label,16,ink,"middle",True)
    wire("M110 194 H152",BLUE,"a")
    wire("M122 194 V121 H149",BLUE,"a")
    p.point(122,194,3,BLUE,BLUE)
    wire("M244 121 H263 V89 H23 V195 H41",BLUE,"a")
    p.label(284,116,"下个 PC = 0x104",16,BLUE,bold=True)
    wire("M243 194 H310",BLUE,"a")
    p.label(277,182,"rs1, rs2",13,BLUE,"middle",mono=True)
    wire("M420 180 H493",TEAL,"v")
    wire("M420 212 H493",TEAL,"v")
    p.label(456,174,"8",16,TEAL,"middle",True)
    p.label(456,205,"13",16,TEAL,"middle",True)
    wire("M563 194 H602",TEAL,"v")
    p.label(582,186,"21",15,TEAL,"middle",True)
    wire("M197 229 V257 H335 V239",GOLD,"d",True)
    p.label(263,280,"写地址 rd = x7",15,GOLD,"middle")
    wire("M645 229 V294 H389 V239",TEAL,"v")
    p.label(522,283,"写数据 = 21",16,TEAL,"middle",True)
    p.label(26,326,"到时钟沿，PC 和 x7 各自接收准备好的值。",16,SUB)
    p.save("co04-single-cycle-add.svg")


def pipeline_timing():
    p=Plate("五个部件同时接力：纵读一拍，横读一条指令", "五级理想流水执行三条独立指令，第 3 拍同时在 EX、ID、IF，分别为 A、B、C。", 331)
    p.label(26,68,"三条独立指令依次进入流水线，每段占一拍。",16,SUB)
    x0,cell=103,83
    p.box(x0+2*cell-2,85,cell,171,SAND,GOLD,5)
    for col in range(7):
        p.label(x0+(col+.5)*cell,110,f"第 {col+1} 拍",16,GOLD if col==2 else SUB,"middle",col==2)
    for j,job in enumerate("ABC"):
        y=125+j*44
        p.label(26,y+25,f"指令 {job}",17,bold=True)
        for k,stage in enumerate(["IF","ID","EX","MEM","WB"]):
            col=j+k
            tint,ink=(GOLD,PAPER) if col==2 else (SKY,BLUE) if j==0 else (MINT,TEAL) if j==1 else ("#eeeaf8","#604281")
            x=x0+col*cell+3
            p.box(x,y,cell-9,34,tint,"none",3)
            p.label(x+(cell-9)/2,y+24,stage,20,ink,"middle",True,True)
    p.line(26,275,694,275)
    p.label(26,306,"第 3 拍",18,GOLD,bold=True)
    p.label(118,306,"A 在算，B 在译码，C 在取指；三条指令各占不同部件。",17,INK)
    p.save("co04-pipeline-timing.svg")


def pipeline_load():
    p=Plate("加载指令沿途携带什么？", "指令 ld x8,8(x6) 在 EX 得到 0x208，MEM 读出 9，目标号 x8 从 ID 保留至写回。", 273)
    p.label(26,68,"ld x8, 8(x6)",18,INK,bold=True,mono=True)
    p.label(253,68,"x6 = 0x200，内存地址 0x208 中的值为 9。",16,SUB)
    fields=[("IF","取指","PC 0x104"),("ID","译码读数","x6，偏移 8"),("EX","有效地址","0x208"),("MEM","内存读数","9"),("WB","写寄存器","x8 ← 9")]
    for k,(stage,name,value) in enumerate(fields):
        x=27+135*k
        p.label(x+61,106,stage+"  "+name,16,INK,"middle",True)
        p.box(x,122,122,52, SKY if k<3 else MINT,LINE,4)
        p.label(x+61,155,value,18,BLUE if k<3 else TEAL,"middle",True)
        if k<4:
            p.line(x+125,116,x+125,184,SUB,2)
            p.label(x+125,196,["IF/ID","ID/EX","EX/MEM","MEM/WB"][k],12,SUB,"middle",mono=True)
    p.line(219,221,628,221,GOLD,2,True)
    for x in [222,627]:p.point(x,221,5,GOLD)
    p.label(424,249,"目的寄存器编号 rd = x8 随指令穿过三级寄存器",16,GOLD,"middle")
    p.save("co04-pipeline-load.svg")


def tlb_paths():
    p=Plate("快表命中，能省下哪一次访存？","快表查询 10 ns，单次访存 100 ns。命中总计 110 ns，"
            "未命中且页驻留则总计 210 ns。两条路线都要访问最终数据。",287)
    p.label(26,68,"单级页表、地址翻译与访存串行。例 9.4 中，每一格横向距离都表示时间。",16,SUB)
    left,scale=128,2.54
    for t in [0,10,110,210]:
        x=left+t*scale
        p.line(x,101,x,213,LINE)
        p.label(x,93,t,15,SUB,"middle",mono=True)
    p.label(678,93,"ns",14,SUB)
    for y,title,parts in [(114,"命中",[(0,10,GOLD),(10,110,TEAL)]),(169,"未命中",[(0,10,GOLD),(10,110,BLUE),(110,210,TEAL)])]:
        p.label(26,y+25,title,18,INK,bold=True)
        for a,b,fill in parts:
            p.box(left+a*scale,y,(b-a)*scale,35,fill,PAPER)
            if b-a==100:p.label(left+(a+b)*scale/2,y+24,"读数据" if fill==TEAL else "读页表，取得页框号",17,PAPER,"middle",True)
    p.label(26,245,"短橙段为快表查询。命中后直接取数；未命中先走页表，再取同一份数据。",16,SUB)
    p.label(26,270,"图中两条路径都已通过权限检查，且数据页驻留。",15,SUB)
    p.save("os09-tlb-paths.svg")


if __name__ == "__main__":
    buddy_blocks()
    round_robin()
    io_timing()
    replacement_order()
    cache_fields()
    float_alignment()
    add_datapath()
    pipeline_timing()
    pipeline_load()
    tlb_paths()
