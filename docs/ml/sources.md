---
search:
  exclude: true
---

# 机器学习参考资料

正文和题目可以独立阅读。下表按章节记录可选出处。p. 指 PDF 从封面开始数的物理页，§ 指教材节号。

本地机器学习章节 PDF。

概论 p.6 的原考核表记录期末开卷并占总评 50%，另有实验 40%、考勤与作业 10%。站内闭卷练习用于训练。实际考试方式以教师通知为准。

## 第0讲 数学基础提要 { #ch00-math-foundations }

[返回本章](ch00-math-foundations.md) · 课件：第0讲-数学基础提要.pdf（共 105 页）

- <span id="ch00-math-foundations-r1">[1]</span> 0.1 M1 齐次线性方程组 · 📄 课件 ch0 p.3–13
- <span id="ch00-math-foundations-r2">[2]</span> 0.2 M2 内积与方阵的特征分解 · 📄 课件 ch0 p.14–41
- <span id="ch00-math-foundations-r3">[3]</span> 0.3 M3 向量范数与矩阵范数 · 📄 课件 ch0 p.42–63
- <span id="ch00-math-foundations-r4">[4]</span> 0.4 M4 多元函数求导 · 📄 课件 ch0 p.64–76
- <span id="ch00-math-foundations-r5">[5]</span> 0.5 M5 矩阵分解 · 📄 课件 ch0 p.77–87
- <span id="ch00-math-foundations-r6">[6]</span> 0.6 M6 投影、广义逆与正定 · 📄 课件 ch0 p.88–104

原正文逐项定位：p.2、p.12–13、p.30–34、p.33–34、p.33、p.34、p.45、p.46、p.49、p.53、p.55–57、p.60、p.61–62、p.63、p.64、p.69、p.71、p.72、p.74、p.73、p.76、p.77、p.78、p.83、p.86–87、p.90、p.88–91、p.88、p.91、p.94–95、p.96、p.97、p.98、p.93、p.101、p.104。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.33–34。** p.33 先找 $\lambda=-1$ 下方的两个列向量，再看 p.34 正交化那行减掉的系数。第 5 步要减掉 $\alpha_3$ 沿 $\alpha_2$ 的分量，系数是 $(\alpha_2^\top\alpha_3)/(\alpha_2^\top\alpha_2)=1/2$。这里先做垂直，再除以各自长度，三个单位向量才可以作为 $Q$ 的列。

**读课件 p.88–91。** 在 p.88 先找分解式 $x=y+z$，确认其中 $y$ 属于 $L$、$z$ 属于 $M$。再对照 p.91 正交投影公式中的 $X^\top X$。本题 $X$ 只有一列，$X^\top X$ 等于这个方向向量的长度平方 $2$。

</details>


## 第1讲 概论 { #ch01-introduction }

[返回本章](ch01-introduction.md) · 课件：<code>第1讲-概论.pdf</code>（共 91 页）

- <span id="ch01-introduction-r1">[1]</span> 1.1 机器学习的用途与定义 · 📄 课件 ch1 p.8–22
- <span id="ch01-introduction-r2">[2]</span> 1.2 基本概念与学习过程 · 📄 课件 ch1 p.23–52
- <span id="ch01-introduction-r3">[3]</span> 1.3 学习类型与挑战 · 📄 课件 ch1 p.53–82
- <span id="ch01-introduction-r4">[4]</span> 1.4 发展和趋势 · 📄 课件 ch1 p.83–90

原正文逐项定位：p.2、p.7、p.6、p.15–18、p.34、38–40、p.38、p.42、p.48、p.47、p.50、p.51、p.54、p.66、p.71–72、p.75–76、p.79、p.80、p.82、p.84、p.85–86、p.89–90。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.42。** 先找「建立一个树状的假设空间」这句要求，再回看上图的通配符与分支，沿箭头逐次确定一个特征。用这个未见的西瓜对照两条规则，就能看出多加一个条件会怎样改变预测。

**读课件 p.47。** 先对照 Huber 分段式旁的绝对误差条件，再看交叉熵和 hinge 各自接收的是概率还是分类打分。

若 $y\hat y$ 被定义为分类间隔，正确且更有把握时它变大，相应损失应下降。课件 p.47 的正号和第7讲的负间隔式不一致。答题先写清 $y$ 和 $\hat y$ 的含义，AdaBoost 的推导用第7讲的负间隔写法。

</details>


## 第2讲 模型评估与选择 { #ch02-model-evaluation }

[返回本章](ch02-model-evaluation.md) · 课件：<code>第2讲-模型评估与选择.pdf</code>（共 103 页）

- <span id="ch02-model-evaluation-r1">[1]</span> 2.1 监督学习的计算理论 · 📄 课件 ch2 p.3–28
- <span id="ch02-model-evaluation-r2">[2]</span> 2.2 误差构成、偏差和方差 · 📄 课件 ch2 p.29–57
- <span id="ch02-model-evaluation-r3">[3]</span> 2.3 模型验证与测试 · 📄 课件 ch2 p.58–70
- <span id="ch02-model-evaluation-r4">[4]</span> 2.4 性能度量 · 📄 课件 ch2 p.71–97
- <span id="ch02-model-evaluation-r5">[5]</span> 2.5 带星比较检验 · 📄 课件 ch2 p.98–102

原正文逐项定位：ch2 p.11、p.7、13、ch2 p.13、p.14–21、p.19、p.28、p.22、p.23–28、ch2 p.32、p.37、p.38、p.39–42、p.47–48、p.47、p.49、p.51、ch2 p.50–51、p.52–57、p.68、p.74、p.73、p.75、p.86–87、p.79–85、ch2 p.76–85、p.101。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.73。** 看五类矩阵先找轴。第 5 行第 1 列的 10 表示实际 5 被判成 1。手指沿第 5 行往右到对角格，226 是实际 5 且判对的人数。把这一行所有值加起来得 $10+1+0+0+226=237$。算全局正确率时才把五个对角格相加，并除所有格的总和。

</details>


## 第3讲 线性模型 { #ch03-linear-models }

[返回本章](ch03-linear-models.md) · 课件：第3讲-线性模型.pdf（共 100 页）

- <span id="ch03-linear-models-r1">[1]</span> 3.1 线性回归及其推广 · 📄 课件 ch3 p.2–24
- <span id="ch03-linear-models-r2">[2]</span> 3.2 判别函数与线性可分性 · 📄 课件 ch3 p.25–44
- <span id="ch03-linear-models-r3">[3]</span> 3.3 线性判别函数求解 · 📄 课件 ch3 p.45–56
- <span id="ch03-linear-models-r4">[4]</span> 3.4 对数几率回归 · 📄 课件 ch3 p.57–77
- <span id="ch03-linear-models-r5">[5]</span> 3.5 线性判别分析 · 📄 课件 ch3 p.78–91
- <span id="ch03-linear-models-r6">[6]</span> 3.6 多分类 · 📄 课件 ch3 p.92–99

原正文逐项定位：p.98–99、p.3、p.15、p.23、p.21、p.33、37、41、p.33、p.37、p.41、p.34、p.42–43、p.43、p.50、p.52–56、p.69、p.70、p.71、p.86、p.80、p.81、84、p.87、p.88–89、p.92–93、p.97。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.15。** 在岭回归式里先找 $w_0$ 的惩罚条件。这里 $X$ 的最后一列全是 1，对应偏置。若只惩罚斜率，把 $\lambda=2$ 只加到原正规方程左矩阵的左上格 $4$。若连偏置也惩罚，右下格 $2$ 也加 $2$。

**读课件 p.80。** 先在图里找过原点的直线，再看样本点 $x=(3,2)^\top$。把 $x_1=1$ 代进 $3x_1-x_2=0$ 得 $x_2=3$，所以 $(1,3)^\top$ 确实沿直线。除以长度 $\sqrt{10}$ 得单位轴 $u$。一维坐标是在这根单位轴上走多远，$u^\top x=(1\cdot3+3\cdot2)/\sqrt{10}=9/\sqrt{10}$。把这个数乘回方向 $u$，才得到平面上的点。

</details>


## 第4讲 贝叶斯分类器 { #ch04-bayesian-classifiers }

[返回本章](ch04-bayesian-classifiers.md) · 课件：<code>第4讲-贝叶斯分类器.pdf</code>（共 109 页）

- <span id="ch04-bayesian-classifiers-r1">[1]</span> 4.1 贝叶斯决策 · 📄 课件 ch4 p.3–57
- <span id="ch04-bayesian-classifiers-r2">[2]</span> 4.2 类条件概率参数估计 · 📄 课件 ch4 p.58–73
- <span id="ch04-bayesian-classifiers-r3">[3]</span> 4.3 朴素贝叶斯 · 📄 课件 ch4 p.74–92
- <span id="ch04-bayesian-classifiers-r4">[4]</span> 4.4 EM · 📄 课件 ch4 p.93–108

原正文逐项定位：p.11–14、p.17、p.40、p.17、40、p.24、p.21、34、p.21、p.42–46、p.49–54、p.55–57、p.60、p.63–70、p.72、p.71、p.73、p.84、p.77、86–87、p.87、p.88–90、p.89、p.88、p.91、p.92、p.95、p.98–105、p.101–103、p.103、p.104、p.106。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.17、40。** 先对照 p.17 贝叶斯式的分子与分母，再到 p.40 看 $\lambda_{12}$ 乘的是第二类的后验，$\lambda_{21}$ 乘的是第一类的后验。后验最大的类别和期望损失最小的行动由这两步分别得到。

**读课件 p.101–103。** 顺着权重表第 2 组的 9 正、1 反读。E 步给这整组分配 A 币权重 $\gamma_{2A}\approx0.8050$，所以它给 A 币贡献 $9\gamma_{2A}\approx7.2449$ 次正面、$1\gamma_{2A}\approx0.8050$ 次反面。五组合计后，A 币承担约 $21.2975+8.5722=29.8697$ 次抛掷，M 步用 $21.2975/29.8697\approx0.7130$ 更新正面率。对照 p.103 的首轮结果时留意分母是 A 币承担的全部加权次数。

p.11–14 由 Thomas Bayes 的工作引出两种统计观点。频率学派用总体分布形式与样本观测推断，贝叶斯学派还显式使用经验或历史资料给出的先验信息，再用样本更新。

p.89 的标准差与除 $N_k-1$ 的计算相符；p.89 将根蒂 $5/8$ 印成 $0.375$，又将好瓜的凹陷计为 $6/8$，但 p.88 原表只有 1–5 号凹陷。采用 p.89 这两个值，乘积约 $0.038$。按原表重算判别方向不变。

</details>


## 第5讲 支持向量机 { #ch05-support-vector-machines }

[返回本章](ch05-support-vector-machines.md) · 课件：<code>第5讲-支持向量机.pdf</code>（共 70 页）

- <span id="ch05-support-vector-machines-r1">[1]</span> 5.1 间隔与支持向量 · 📄 课件 ch5 p.3–17
- <span id="ch05-support-vector-machines-r2">[2]</span> 5.2 硬间隔与对偶 · 📄 课件 ch5 p.18–31
- <span id="ch05-support-vector-machines-r3">[3]</span> 5.3 软间隔与正则化 · 📄 课件 ch5 p.32–46
- <span id="ch05-support-vector-machines-r4">[4]</span> 5.4 核函数 · 📄 课件 ch5 p.47–60
- <span id="ch05-support-vector-machines-r5">[5]</span> 5.5 非线性 SVM 实验 · 📄 课件 ch5 p.61–69

原正文逐项定位：p.9、p.22、p.26、29、p.29–31、ch5 p.7–9、29–31、ch5 p.44、p.45–46、p.49、ch5 p.49、p.48、p.57、p.58、p.62、p.63、p.64、p.65、p.66、p.62–64、p.67、p.67–69。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.29–31。** 先在 KKT 条件里找乘积 $\alpha_i[y_i(w^\top x_i+b)-1]=0$。第 3、4 点的括号都为 $3-1=2$，所以只能有 $\alpha_3=\alpha_4=0$。再在下图找这些离中线较远的点，和落在两条支持面上的近点对照。

</details>


## 第6讲 决策树 { #ch06-decision-trees }

[返回本章](ch06-decision-trees.md) · 课件：第6讲-决策树.pdf（共 92 页）

- <span id="ch06-decision-trees-r1">[1]</span> 6.1 生成流程 · 📄 课件 ch6 p.3–22
- <span id="ch06-decision-trees-r2">[2]</span> 6.2 划分选择 · 📄 课件 ch6 p.23–65
- <span id="ch06-decision-trees-r3">[3]</span> 6.3 剪枝 · 📄 课件 ch6 p.66–74
- <span id="ch06-decision-trees-r4">[4]</span> 6.4 连续、缺失与回归 · 📄 课件 ch6 p.75–91

原正文逐项定位：p.28–29、p.28、p.51、p.56–65、p.78、p.80、p.87。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.28–29。** 先对照 p.28 的中年分支人数 256 和熵 0，再看青年、老年两支各 384 人所用的外层占比。内层比例是在分支里算，外层占比用全部 1024 人算。

**读课件 p.80。** 对照同页空掉年龄的第 1、4、7 行，再读算式最外面的已知比例。它只在最后乘一次，表中三个子分支的权重在这之前已经归一。

</details>


## 第7讲 集成学习 { #ch07-ensemble-learning }

[返回本章](ch07-ensemble-learning.md) · 课件：<code>第7讲-集成学习.pdf</code>（共 97 页）

- <span id="ch07-ensemble-learning-r1">[1]</span> 7.1 个体与集成 · 📄 课件 ch7 p.3–16
- <span id="ch07-ensemble-learning-r2">[2]</span> 7.2 AdaBoost 与提升树 · 📄 课件 ch7 p.17–53
- <span id="ch07-ensemble-learning-r3">[3]</span> 7.3 Bagging、随机森林和 Stacking · 📄 课件 ch7 p.54–79
- <span id="ch07-ensemble-learning-r4">[4]</span> 7.4 多样性 · 📄 课件 ch7 p.80–96

原正文逐项定位：p.11–13、p.14–15、p.8、p.10、p.21–24、p.27、p.24、p.26、p.21、p.47、p.38、p.28–29、p.29、p.30–32、p.33–37、p.33–34、p.34、p.33、p.39–47、p.40–46、p.41–43、p.41、p.42、p.43、p.41、43、p.43–46、p.48–50、p.52、p.53、p.58、p.65、p.63–68、p.61、p.69、p.71、p.72–74、p.76–79，100、p.79、p.81、p.84、p.85、p.88、p.86、p.89–92、p.93–96。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.33–34。** 先在 p.34 找阈值 $1.5$ 的分类方向和那一个错点，再看 p.33 归一前后的权重行，把 $x=4$ 的一列沿着两行读一遍。

**读课件 p.41–43。** p.41 第一轮优先看切点 $6.5$ 那行，把 $x=1$ 至 $6$ 的标签平均得到左叶 $6.2367$。下一轮先换成残差数据。对照 p.42 的第一点，$5.56-6.2367\approx-0.6767$，这个数才是第二轮要拟合的目标。p.43 选切点 $3.5$ 后，第一点在新树的左叶，输出 $-0.5133$，累加回已有预测 $6.2367$，得到约 $5.7233$。

p.86 印的 $Q$ 与 $\rho$ 绝对值不等式方向写反。从公式看，$(a+b)(c+d)$ 和 $(a+c)(b+d)$ 各不小于 $ad+bc$，故分母皆有效时 $\lvert\rho\rvert\le\lvert Q\rvert$。

</details>


## 第8讲 降维与度量学习 { #ch08-dimensionality-reduction }

[返回本章](ch08-dimensionality-reduction.md) · 课件：<code>第8讲-降维与度量学习.pdf</code>（共 111 页）

- <span id="ch08-dimensionality-reduction-r1">[1]</span> 8.1 特征与特征选择 · 📄 课件 ch8 p.3–18
- <span id="ch08-dimensionality-reduction-r2">[2]</span> 8.2 低维嵌入和类别可分性 · 📄 课件 ch8 p.19–36
- <span id="ch08-dimensionality-reduction-r3">[3]</span> 8.3 K-L 与 PCA · 📄 课件 ch8 p.37–76
- <span id="ch08-dimensionality-reduction-r4">[4]</span> 8.4 核化降维 · 📄 课件 ch8 p.77–90
- <span id="ch08-dimensionality-reduction-r5">[5]</span> 8.5 流形学习 · 📄 课件 ch8 p.91–101
- <span id="ch08-dimensionality-reduction-r6">[6]</span> 8.6 MDS 度量学习 · 📄 课件 ch8 p.102–110

原正文逐项定位：p.19–30、p.45–76、p.81–96、p.103–107、p.3–9、p.15–18、p.23、p.31–35、p.52–55、p.50–51、p.50、p.57、p.62、p.70–72、p.74–76、p.82、p.85、p.90、p.105、p.107。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.62。** 先看左上两行五列的样本矩阵。每列是一点，所以先按行减均值。协方差矩阵右上格 $4/5$ 来自两行逐列相乘。五项依次是 $2,0,0,2,0$，相加再除以 5。表示样本个数的列数 5 决定这里的分母。

**读课件 p.105。** 找 $B_{ij}$ 等号右边四项。第一项是当前格，第二、三项是所在行和列的均值，第四项是全表均值。先确定上、下标，再往算式里填数。

</details>


## 第9讲 聚类 { #ch09-clustering }

[返回本章](ch09-clustering.md) · 课件：第9讲-聚类.pdf（共 91 页）

- <span id="ch09-clustering-r1">[1]</span> 9.1 聚类任务 · 📄 课件 ch9 p.3–9
- <span id="ch09-clustering-r2">[2]</span> 9.2 性能度量 · 📄 课件 ch9 p.10–15
- <span id="ch09-clustering-r3">[3]</span> 9.3 距离计算 · 📄 课件 ch9 p.16–27
- <span id="ch09-clustering-r4">[4]</span> 9.4 原型聚类 · 📄 课件 ch9 p.28–59
- <span id="ch09-clustering-r5">[5]</span> 9.5 密度聚类 · 📄 课件 ch9 p.60–71
- <span id="ch09-clustering-r6">[6]</span> 9.6 层次聚类 · 📄 课件 ch9 p.72–90

原正文逐项定位：p.14–15、p.20–21、p.35、p.36、p.62–63、p.62、p.63、p.79。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.36。** 在 $X_3$ 的两行距离式里，固定样本 $X_3=(0,1)$，只替换中心。到 $(0,0)$ 的距离是 1，到 $(1,0)$ 的距离是 $\sqrt2$，分到第一簇。扫描完这一轮，第一簇只有 $X_1=(0,0)$、$X_3=(0,1)$，分别平均两个坐标得到新中心 $(0,1/2)$。下一轮先换上两簇的新中心，再对所有样本重新比较距离。

**读课件 p.62–63。** p.62 的邻域按距离阈值数点，中心点距自己为 0，也要计入。p.63 找图中红色核心点与从核心出发的密度直达方向。代回这里的数轴，$X_2=0.4$ 左右各有一个距离 0.4 的邻居，加自己共 3 个。$X_1=0$ 却只有自己和 $X_2$ 两个。

</details>


## 第10讲 强化学习 { #ch10-reinforcement-learning }

[返回本章](ch10-reinforcement-learning.md) · 课件：<code>第10讲-强化学习.pdf</code>（共 97 页）

- <span id="ch10-reinforcement-learning-r1">[1]</span> 10.1 强化学习问题基本设置 · 📄 课件 ch10 p.3–19
- <span id="ch10-reinforcement-learning-r2">[2]</span> 10.2 K-摇臂赌博机 · 📄 课件 ch10 p.20–26
- <span id="ch10-reinforcement-learning-r3">[3]</span> 10.3 有模型学习 · 📄 课件 ch10 p.27–40
- <span id="ch10-reinforcement-learning-r4">[4]</span> 10.4 免模型学习 · 📄 课件 ch10 p.41–56
- <span id="ch10-reinforcement-learning-r5">[5]</span> 10.5 值函数近似 · 📄 课件 ch10 p.57–63
- <span id="ch10-reinforcement-learning-r6">[6]</span> 10.6 模仿学习 · 📄 课件 ch10 p.64–73
- <span id="ch10-reinforcement-learning-r7">[7]</span> 10.7 基于人类反馈的强化学习 · 📄 课件 ch10 p.74–96

原正文逐项定位：p.4–5、p.6–8、p.16、p.15、p.17、30、p.31–33、p.34、p.38–40、p.38–39、p.46、p.50、p.45–50、p.49、p.51、p.55、p.56、p.55–56、p.63、p.61、p.68–69、p.73、p.75、p.76–79、p.83、p.84–89、p.90、p.92–94、p.95–96。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.38–39。** 先读「策略评估」里旧策略固定的一步，再读「策略改进」里对候选动作比较的一步。表中第 1 轮，旧策略在 $B$ 选择停止，所以先评估 $V(B)=0$。此时试选停留，动作值是 $3+0.5\cdot0=3$，于是把 $B$ 的动作换为停留。第 2 轮才重新求 $V(B)=3+0.5V(B)$，移项得到 $V(B)=6$。有了这个新后继值，$A$ 的前往才值 $0+0.5\cdot6=3$，超过停止的 2。

**读课件 p.55–56。** 在两张算法里定位更新式右侧的后继项。比较它是取下一次实际选中的动作，还是取该状态的最大动作值。把题目给出的 1 和 4 填在这里，再算下面的两列。

</details>


## 第11讲 神经网络 { #ch11-neural-networks }

[返回本章](ch11-neural-networks.md) · 课件：<code>第11讲-神经网络.pdf</code>（共 106 页）

- <span id="ch11-neural-networks-r1">[1]</span> 11.1 神经网络基本概念 · 📄 课件 ch11 p.4–24
- <span id="ch11-neural-networks-r2">[2]</span> 11.2 多层前馈神经网络 · 📄 课件 ch11 p.26–39
- <span id="ch11-neural-networks-r3">[3]</span> 11.3 BP 神经网络与计算图 · 📄 课件 ch11 p.41–74
- <span id="ch11-neural-networks-r4">[4]</span> 11.4 损失、优化与泛化 · 📄 课件 ch11 p.75–105

原正文逐项定位：p.2、p.26–36、p.46–69、p.75–100、p.1–106、p.5、p.14、p.19、p.26、p.27–29、p.30–32、p.36、p.37、p.38–39、p.46、p.46–48、p.47–48、p.47、p.48、p.49–56、p.49–51、p.49、p.51、p.55、p.61–67、p.65、p.68–69、p.58–60、p.70–74、p.46–56、p.93、p.92、p.94、p.95、p.94–95、p.98、p.100、p.103。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.47–48。** p.47 先对照 $h_1$ 的 $net$ 和 $out$ 两个结果。p.48 在「计算损失函数」那页分别找 $o_1$、$o_2$ 的平方误差，再看总损失 $0.2984$。课件用了四舍五入，自己算时中途多留几位小数。

**读课件 p.49–51。** 沿 p.49 与 $w_5$ 相连的 $o_1$ 看影响范围。对照 p.51 梯度式中组成 $\delta_{o_1}$ 的前两个因子，以及末尾单独乘的 $out_{h_1}$。

**读课件 p.55。** 先看右侧两个红框，标的是两路各自的 $\delta_{o_1},\delta_{o_2}$。接着找下面合并成 $\delta_{h_1}$ 的大红框。框外还有输入 $x_{i1}$，正是上表第 5 步乘的 $0.05$。

**读课件 p.65。** 第②项右边的 $\beta_j$ 已经减了 $\theta_j$，对应这里的净输入 $z_j$。再看第①项的 $-g_j$，区分课件记下的负梯度 $g_j$ 与求导所得的梯度。底部下括号标出隐层的 $e_h$，其后仍要乘这条输入边送入的 $x_i$。

</details>
