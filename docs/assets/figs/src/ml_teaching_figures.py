"""Generate the eight ML evaluation and SVM figures from the examples in chapters 2 and 5."""
from html import escape
from math import sqrt
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]
INK, MUTED, GRID, PAPER = "#203734", "#4d625f", "#c9d7d2", "#fbfdfc"
BLUE, RED, GREEN = "#23658b", "#a84634", "#176b55"
PALE_GREEN, PALE_BLUE, PALE_RED = "#e3f2eb", "#e5eff6", "#f8ebe7"


class Plate:
    """A fixed teaching surface with a printable palette and selectable SVG text."""
    def __init__(self, height, title, description):
        self.height = height
        self.elements = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="{height}" viewBox="0 0 640 {height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<style>text{font-family:"Segoe UI","Microsoft YaHei",system-ui,sans-serif;font-variant-numeric:tabular-nums}path,line,polyline{stroke-linecap:round;stroke-linejoin:round}</style>',
        ]
        self.rect(0, 0, 640, height, PAPER)

    def rect(self, x, y, w, h, fill, stroke="none", radius=0):
        self.elements.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius:g}" fill="{fill}" stroke="{stroke}"/>')

    def path(self, d, color=MUTED, width=1, fill="none", dash=None):
        pattern = f' stroke-dasharray="{dash}"' if dash else ''
        self.elements.append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width:g}"{pattern}/>')

    def line(self, x1, y1, x2, y2, color=GRID, width=1, dash=None):
        self.path(f'M{x1:g} {y1:g} L{x2:g} {y2:g}', color, width, dash=dash)

    def circle(self, x, y, r, fill, stroke="none", width=1, dash=None):
        pattern = f' stroke-dasharray="{dash}"' if dash else ''
        self.elements.append(f'<circle cx="{x:g}" cy="{y:g}" r="{r:g}" fill="{fill}" stroke="{stroke}" stroke-width="{width:g}"{pattern}/>')

    def text(self, x, y, value, size=16, color=INK, anchor="start", bold=False):
        weight = 650 if bold else 400
        self.elements.append(f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def marker(self, x, y, symbol, color, r=5):
        if symbol == "triangle":
            self.path(f'M{x:g} {y-r:g}l{r:g} {2*r:g}h{-2*r:g}Z', color, 1, color)
        elif symbol == "square":
            self.rect(x-r, y-r, 2*r, 2*r, color)
        elif symbol == "cross":
            self.path(f'M{x-r:g} {y-r:g}l{2*r:g} {2*r:g} M{x-r:g} {y+r:g}l{2*r:g} {-2*r:g}', color, 3)
        else:
            self.circle(x, y, r, color)

    def save(self, slug):
        (OUT / (slug + ".svg")).write_bytes(("\n".join(self.elements + ["</svg>"]) + "\n").encode("utf8"))


def contours():
    s = Plate(231, "三种单位距离轮廓", "同一原点出发，沿坐标轴三条边界都到 1，沿对角线则依次到 0.5、1/√2、1。")
    for i, (name, rule, color) in enumerate([("L₁ · 曼哈顿", "|x₁| + |x₂| = 1", BLUE),
                                              ("L₂ · 欧氏", "x₁² + x₂² = 1", RED),
                                              ("L∞ · 切比雪夫", "max(|x₁|, |x₂|) = 1", GREEN)]):
        x, y, r = 105+215*i, 113, 49
        s.text(x, 27, name, 18, INK, "middle", True)
        if i: s.line(x-108, 15, x-108, 215)
        if i == 0:
            s.path(f'M{x} {y-r}l{r} {r}l{-r} {r}l{-r} {-r}Z', color, 2.8, PALE_BLUE)
        elif i == 1: s.circle(x, y, r, PALE_RED, color, 2.8)
        else: s.path(f'M{x-r} {y-r}h{2*r}v{2*r}h{-2*r}Z', color, 2.8, PALE_GREEN)
        s.line(x-65, y, x+68, y, MUTED)
        s.line(x, y+62, x, y-68, MUTED)
        s.line(x, y, x+55, y-55, MUTED, 1, "3 4")
        t = [0.5, 1/sqrt(2), 1][i]
        s.circle(x+r*t, y-r*t, 4, color, PAPER, 1.5)
        s.text(x+38,y+18,"1",13,MUTED)
        s.text(x+72,y+5,"x₁",14,MUTED)
        s.text(x+7,y-62,"x₂",14,MUTED)
        s.text(x, 201, rule, 17, color, "middle", True)
    s.save("ml02-evaluation-1")


def neighbors():
    s = Plate(332, "查询点 q 的最近邻", "三角和方块的位置来自例题。按与原点的距离排序，第三名是 B1，第五名是 B3。")
    ox, oy, scale = 211, 173, 26
    def xy(x,y): return ox+scale*x, oy-scale*y
    s.text(20, 24, "查询点 q = (0, 0)", 17, INK, bold=True)
    s.circle(ox, oy, scale*4.75, PALE_GREEN, GREEN, 1.8, "6 5")
    s.circle(ox, oy, scale*3.35, PAPER, GREEN, 2.3)
    for i in range(-6, 6, 2):
        x, _ = xy(i,0)
        s.line(x, oy-3, x, oy+3, MUTED)
        if i: s.text(x, oy+18, str(i).replace("-","−"), 12, MUTED, "middle")
    s.line(31,oy,358,oy,MUTED)
    s.line(ox,307,ox,30,MUTED)
    s.text(348,oy-9,"x₁",14,MUTED)
    s.text(ox+9,37,"x₂",14,MUTED)
    for x,y,label,kind,color,dx,dy in [(1,-1,"R₁","triangle",RED,9,14),(2,1,"R₂","triangle",RED,9,-8),
        (-2,5,"R₃","triangle",RED,9,4),(-3,0,"B₁","square",BLUE,-20,-12),(0,4,"B₂","square",BLUE,9,-5),
        (-4,2,"B₃","square",BLUE,-22,-10),(-6,0,"B₄","square",BLUE,-18,-12)]:
        xx, yy = xy(x,y)
        s.marker(xx,yy,kind,color)
        s.text(xx+dx,yy+dy,label,15,color,bold=True)
    s.circle(ox, oy, 5, GREEN)
    s.text(ox+6,oy+19,"q",16,GREEN,bold=True)
    s.line(376,28,376,304)
    s.text(405,68,"从内向外收邻居",18,INK,bold=True)
    s.line(407,102,448,102,GREEN,2.3)
    s.text(460,108,"内圈 · 前 3 个",16)
    s.line(407,151,448,151,GREEN,1.8,"6 5")
    s.text(460,157,"外圈 · 前 5 个",16)
    s.marker(416,219,"triangle",RED,6)
    s.text(435,225,"R 类训练样本",16,RED)
    s.marker(416,253,"square",BLUE,6)
    s.text(435,259,"B 类训练样本",16,BLUE)
    s.save("ml02-evaluation-2")


def bias_variance():
    s = Plate(246,"同一真值下的偏差和方差","各面板的十字是真值，五个蓝点是独立训练后的预测，空心环是五点的平均。")
    draws = [[(-.37,.32),(.47,.27),(-.38,-.39),(.33,-.28),(.12,.03)],
             [(.39,.32),(.5,.32),(.4,.44),(.46,.37),(.54,.43)],
             [(-.11,.17),(.47,.19),(.18,.46),(.64,.42),(.42,-.28)],
             [(-.11,.035),(.05,.10),(.09,.02),(.04,-.08),(-.06,-.075)]]
    labels = ["低偏差 · 高方差","高偏差 · 低方差","高偏差 · 高方差","低偏差 · 低方差"]
    s.marker(27,24,"cross",INK,4); s.text(39,29,"真值",15)
    s.circle(112,24,4,BLUE); s.text(125,29,"单次预测",15)
    s.circle(240,24,7,"none",RED,2.5); s.text(254,29,"平均预测",15)
    for i, points in enumerate(draws):
        x,y = 80+160*i,126
        for r in [17,38,61]: s.circle(x,y,r,"none",GRID)
        s.line(x-64,y,x+64,y,GRID)
        s.line(x,y-64,x,y+64,GRID)
        s.marker(x,y,"cross",INK,4)
        for dx,dy in points: s.circle(x+84*dx,y-84*dy,3.4,BLUE)
        mx = x+84*sum(a for a,_ in points)/len(points)
        my = y-84*sum(a for _,a in points)/len(points)
        s.circle(mx,my,8,"none",RED,2.5)
        s.text(x,215,f"{i+1}  {labels[i]}",15,INK,"middle",True)
    s.save("ml02-evaluation-3")


def roc_pr():
    s = Plate(332,"同一组阈值的 ROC 与 P–R 轨迹","左图用真正例率和假正例率，右图用查准率和查全率。同分的两个样本在阈值 0.56 同时进入。")
    scores = [(.77,1),(.65,0),(.56,1),(.56,0),(.50,1),(.30,1),(.20,0),(.15,0)]
    states = [(0,0,0,1)]
    for t in sorted({n for n,_ in scores}, reverse=True):
        predicted = [label for score,label in scores if score >= t]
        tp,fp = sum(predicted),len(predicted)-sum(predicted)
        states.append((fp/4,tp/4,tp/4,tp/(tp+fp)))
    for i,(heading, xl,yl,color) in enumerate([("ROC","假正例率 FPR","真正例率 TPR",BLUE),("P–R","查全率 R","查准率 P",RED)]):
        left, base, size = 58+322*i, 253, 185
        def xy(x,y): return left+x*size, base-y*size
        s.text(left,24,heading,20,INK,bold=True)
        s.text(left,53,yl,14,MUTED)
        for n in range(5):
            v=n/4; xx,yy=xy(v,v)
            s.line(xx,base-size,xx,base)
            s.line(left,yy,left+size,yy)
            if n in (0,2,4):
                s.text(xx,base+19,f"{v:g}",13,MUTED,"middle")
                s.text(left-9,yy+4,f"{v:g}",13,MUTED,"end")
        s.line(left,base,left+size,base,MUTED); s.line(left,base,left,base-size,MUTED)
        s.line(*xy(0,0),*xy(1,1),MUTED,1.3,"5 4")
        points=[xy(row[2*i],row[2*i+1]) for row in states]
        path="M"+" L".join(f"{x:g} {y:g}" for x,y in points)
        if i==0: s.path(path+f" V{base}Z","none",0,PALE_BLUE)
        s.path(path,color,2.8)
        for x,y in points: s.circle(x,y,3.3,PAPER,color,1.7)
        xx,yy=xy(.5,.5)
        s.circle(xx,yy,6.4,PAPER,GREEN,2.5)
        s.text(xx+10,yy+22,"阈值 .56",13,GREEN,bold=True)
        s.text(left+size,base+43,xl,15,MUTED,"end")
        s.text(left,319,["阴影面积的总和为 AUC","圆环处 P = R = 0.5"][i],16,color,bold=True)
    s.save("ml02-evaluation-4")


def learning_curves():
    s = Plate(262,"训练和验证误差随样本规模的变化","左边训练与验证仍有明显间距，右边两条曲线靠近且误差平台偏高。曲线只示意趋势。")
    for i,(title,train_y,valid_y) in enumerate([("10 阶多项式",153,83),("线性模型",99,92)]):
        left=37+320*i
        s.text(left,27,title,18,INK,bold=True)
        s.text(left,54,"误差",14,MUTED)
        s.line(left,64,left,195,MUTED)
        s.line(left,195,left+252,195,MUTED)
        s.text(left+252,217,"训练样本数 m",14,MUTED,"end")
        s.path(f'M{left+9} {185 if not i else 168} C{left+71} {train_y+12} {left+130} {train_y+1} {left+224} {train_y}',BLUE,2.7)
        s.path(f'M{left+9} 66 C{left+73} {valid_y} {left+133} {valid_y-1} {left+224} {valid_y}',RED,2.7,dash="8 4")
        s.line(left+233,valid_y,left+233,train_y,GREEN,1.8)
        s.line(left+228,valid_y,left+238,valid_y,GREEN,1.8); s.line(left+228,train_y,left+238,train_y,GREEN,1.8)
    s.line(120,244,153,244,BLUE,2.7); s.text(163,249,"训练误差",15,BLUE)
    s.line(307,244,340,244,RED,2.7,"8 4"); s.text(350,249,"验证误差",15,RED)
    s.save("ml02-evaluation-5")

def svm_margin():
    s = Plate(276,"硬间隔的四个样本和两条支持面","外侧两点函数间隔为 3。中间两个样本在 x₁=−1、+1 的支持面上，两面相隔 2。")
    left, center, right = 250, 320, 390
    s.rect(left,52,right-left,149,PALE_BLUE)
    s.line(47,149,592,149,MUTED); s.text(598,155,"x₁",15,MUTED)
    s.text(center+11,72,"x₂",15,MUTED)
    s.text(70,95,"1",13,MUTED); s.line(83,89,563,89,GRID,1,"4 5")
    for x,lbl in [(left,"m = −1"),(center,"m = 0"),(right,"m = 1")]:
        s.line(x,48,x,200,INK if x==center else BLUE,2.4 if x==center else 1.8,None if x==center else "7 4")
        s.text(x,37,lbl,16,INK if x==center else BLUE,"middle",True)
    for x,y,v,kind,col in [(-3,1,"(−3, 1)","cross",BLUE),(-1,0,"(−1, 0)","cross",BLUE),
                            (1,0,"(1, 0)","dot",RED),(3,1,"(3, 1)","dot",RED)]:
        xx,yy=center+70*x,149-60*y
        s.marker(xx,yy,kind,col,5)
        if abs(x)==1: s.circle(xx,yy,10,"none",col,1.6)
        s.text(xx+(13 if x>0 else -13),yy-10,v,15,col,"start" if x>0 else "end")
    s.line(left,212,right,212,GREEN,2)
    s.line(left,207,left,217,GREEN,2); s.line(right,207,right,217,GREEN,2)
    s.text(center,237,"全宽 2 / ‖w‖ = 2",17,GREEN,"middle",True)
    s.marker(50,258,"cross",BLUE,5); s.text(64,263,"负类",15,BLUE)
    s.marker(145,258,"dot",RED,5); s.text(159,263,"正类",15,RED)
    s.circle(241,258,8,"none",INK,1.6); s.text(255,263,"支持向量",15,INK)
    s.save("ml05-svm-1")


def svm_slack():
    s = Plate(253,"软间隔中的错分类距离","两个内侧点都被错分。正类样本 x=−0.5 到本类支持面 x=2 的距离是 2.5。")
    left, center, right = 116, 316, 516
    s.rect(left,81,right-left,108,PALE_BLUE)
    s.line(41,142,597,142,MUTED,1.7); s.text(603,149,"x",16,MUTED)
    for xx,lbl in [(left,"m = −1"),(center,"m = 0"),(right,"m = 1")]:
        s.line(xx,80,xx,189,INK if xx==center else BLUE,2,None if xx==center else "6 4")
        s.text(xx,210,lbl,15,INK,"middle",True)
    for value,kind,col,lab in [(-2,"cross",BLUE,"−2"),(-.5,"dot",RED,"−0.5"),(.5,"cross",BLUE,"+0.5"),(2,"dot",RED,"+2")]:
        xx=center+100*value
        s.marker(xx,142,kind,col,6)
        s.text(xx+9,165,lab,16,col)
    xwrong = center-50
    s.line(xwrong,63,right,63,RED,2)
    s.line(xwrong,59,xwrong,137,RED,1.3,"4 4")
    s.line(right,58,right,69,RED,2)
    s.text((xwrong+right)/2,46,"到本类支持面：1.25 / 0.5 = 2.5",16,RED,"middle",True)
    s.marker(63,236,"cross",BLUE,5); s.text(78,241,"负类",15,BLUE)
    s.marker(156,236,"dot",RED,5); s.text(171,241,"正类",15,RED)
    s.text(595,241,"决策分数 m(x) = 0.5x",15,MUTED,"end")
    s.save("ml05-svm-2")


def svm_features():
    s = Plate(286,"平方特征把椭圆变成直线","原图边界 x₁²/4+x₂²=1 变换为 u/4+v=1。A 和 B 在两图分别保持在边界两侧。")
    s.text(32,28,"原空间",19,INK,bold=True); s.text(351,28,"平方特征空间",19,INK,bold=True)
    s.line(320,24,320,238)
    x,y = 150,145
    s.elements.append(f'<ellipse cx="{x}" cy="{y}" rx="95" ry="62" fill="{PALE_BLUE}" stroke="{BLUE}" stroke-width="2.5"/>')
    s.line(25,y,275,y,MUTED); s.line(x,218,x,57,MUTED)
    s.text(278,y+5,"x₁",15,MUTED); s.text(x+6,60,"x₂",15,MUTED)
    s.text(x-93,y+17,"−2",13,MUTED,"middle"); s.text(x+95,y+17,"2",13,MUTED,"middle")
    for name,dx,dy,col,mark in [("A",1,.5,RED,"dot"),("B",1,1,BLUE,"square")]:
        xx,yy=x+47.5*dx,y-62*dy
        s.marker(xx,yy,mark,col,4.5); s.text(xx+10,yy+4,name,15,col,bold=True)
    x,y = 372,205
    s.path(f'M{x} {y}v-123l212 123Z',BLUE,2.3,PALE_BLUE)
    s.line(x,y,609,y,MUTED); s.line(x,y,x,53,MUTED)
    s.text(615,y+5,"u",15,MUTED); s.text(x+8,57,"v",15,MUTED)
    s.text(x-7,y-118,"1",14,MUTED,"end"); s.text(x+212,y+17,"4",14,MUTED,"middle")
    s.text(x+53,y+17,"1",14,MUTED,"middle")
    for name,dy,col,mark in [("A",.25,RED,"dot"),("B",1,BLUE,"square")]:
        xx,yy=x+53,y-123*dy
        s.marker(xx,yy,mark,col,4.5); s.text(xx+10,yy+4,name,15,col,bold=True)
    s.text(150,251,"x₁² / 4 + x₂² = 1",18,BLUE,"middle",True)
    s.text(472,251,"u / 4 + v = 1",18,BLUE,"middle",True)
    s.text(320,276,"A：(1, 0.5) → (1, 0.25)　　 B：(1, 1) → (1, 1)",15,MUTED,"middle")
    s.save("ml05-svm-3")


if __name__ == "__main__":
    for draw in (contours, neighbors, bias_variance, roc_pr, learning_curves, svm_margin, svm_slack, svm_features):
        draw()
