# 第0讲 数学基础提要

<div class="chapter-meta">建议学时：4 h｜重要度：★★★★☆（推断）</div>

## 本章导航

- **掌握（推断）** 从矩阵写出齐次方程的基础解系；计算内积、范数、特征值与特征向量；确定导数形状并推导最小二乘正规方程；做小规模 QR、SVD、投影和伪逆计算。
- **理解（推断）** 能解释正交化保留什么、为什么从属范数刻画放大、为什么投影的残差垂直，能根据特征值判断正定性。
- **了解（推断）** 会读范数等价、扰动界和 Hermite 矩阵不等式。本节将概率论和数理统计标作自行复习，相关概念在应用章节再用具体例题练习。
- **前置知识** 会代入方程。以下实向量默认写成列，矩阵左乘列向量。`T` 表示转置，`H` 表示共轭转置，实数情形二者相同。
- **读图**　[沿直线移动一个解](#free-variable)
- **同一个矩阵做了什么**　[哪些箭头只改变长短或正反](#ml00-directions) · [投到同一条线为何有两个落点](#ml00-projections)
- **知识地图**

~~~mermaid
flowchart LR
    A["向量与子空间"] --> B["基与正交化"] --> C["矩阵分解"] --> D["投影与最小二乘"]
~~~

## 0.1 M1 齐次线性方程组

<p class="src">📄 课件 ch0 p.3–13</p>

### 先用一行数据试着做预测

一家店把“买了几本练习册、几支笔”记成一行。两位顾客分别买了 $(1,2)$ 和 $(3,1)$。若练习册每本 4 元、笔每支 2 元，你会先把数量乘单价，再把两项相加。把两次相同的运算摞起来，就得到了机器学习里很常见的写法。

$$
\underbrace{\begin{pmatrix}1&2\\3&1\end{pmatrix}}_{\text{数量 }A}
\underbrace{\begin{pmatrix}4\\2\end{pmatrix}}_{\text{单价 }w}
=\begin{pmatrix}1\times4+2\times2\\3\times4+1\times2\end{pmatrix}
=\underbrace{\begin{pmatrix}8\\14\end{pmatrix}}_{\text{总价 }b}.
$$

横着看，第一行给第一位顾客算钱。竖着看，第一列记录所有人买了多少本，第二列记录所有人买了多少支。把第一列乘 4，第二列乘 2，再逐行相加，也会得到同一列总价。以后遇到 $Aw$，按行看能解释一个样本的预测，按列看能解释每个特征对整组预测的贡献。

先认清符号里的行和列。像 $w$ 这样有次序的一组数叫**向量**（Vector），像 $A$ 这样按行列排好的数表叫**矩阵**（Matrix）。写 $A\in\mathbb R^{2\times2}$，表示这张表有两行两列，每格是实数。**转置**（Transpose）把行和列互换。因此 $(4,2)^\top$ 把两个单价竖着排成一列，$A^\top$ 的第一行则是原来第一列的两个数量。

乘法顺序也会改变问题。拿第一位顾客的数量列 $u=(1,2)^\top$ 试一下。$u^\top w$ 是一行乘一列，只留下一个总价 8。交换次序得

$$
wu^\top=\begin{pmatrix}4\\2\end{pmatrix}\begin{pmatrix}1&2\end{pmatrix}
=\begin{pmatrix}4&8\\2&4\end{pmatrix}.
$$

右边每一格都只做了一次乘法，连“练习册单价乘笔的支数”也记进来了。它有两行两列，显然不能拿来当总价。遇到较长的连乘，可以先写下尺寸。$(m\times n)(n\times k)$ 的中间两个数必须相同，每个结果要把 $n$ 个乘积加起来，最后留下 $m\times k$ 个结果。

现在遮住单价，只给购物数量和总价。能把单价倒推回来吗？假设有两套单价 $w,w'$ 都能解释账单，那么 $Aw=Aw'=b$，相减得 $A(w-w')=0$。只要这个新方程除了零向量就没有别的解，两套单价便只能相同。这就是为什么研究右端全为零的方程也能回答一个总价不为零的问题。

假如第二人买的恰是第一人的两倍，第二行便改成 $(2,4)$，总价也跟着变成 16。此时每本加 2 元、每支减 1 元，两人最终都不多付一分钱。把 $(2,-1)^\top$ 乘上两行数量，恰好都得到 0。多收集一条完全重复比例的记录，并没有提供一条独立的定价依据。

### 把没有改变结果的方向找出来

把每条方程的系数排成一行，未知数排成列。`A` 为 $m\times n$ 时，`x` 有 $n$ 个分量，`Ax` 的第 $i$ 个分量就是第 $i$ 条方程左边。右边全为零的方程组称**齐次线性方程组**（Homogeneous Linear System）$Ax=0$。零向量一定是解。

只看一条方程 $x_1-2x_2=0$。假如我把第二个数遮起来，只告诉你第一个数是 4，你能把它补回去吗？能，第二个数只能是 2。可要是两个数都遮起来，$(4,2)$、$(2,1)$，甚至 $(-2,-1)$ 都说得通。

那就给自己留一个可以随便选的数。按从左到右消元的习惯，第一列用来解出 $x_1$，留下 $x_2$ 当**自由变量**（Free Variable）。把它叫作 $t$，整条方程就变成了 $x_1=2t$。

<link rel="stylesheet" href="../assets/css/quantitative-figures.css">

<figure class="scale-figure" id="free-variable" data-figure-title="两个未知数为什么只需要一个滑块？">
  <figcaption>两个数都在动，为什么只用一个滑块？</figcaption>
  <div class="solution-layout">
    <svg class="plot" viewBox="0 0 390 248" role="img" aria-labelledby="free-title free-desc">
      <title id="free-title">方程 x₁ − 2x₂ = 0 的解</title>
      <desc id="free-desc">横轴为第一个数，纵轴为第二个数。通过原点和点 (2, 1) 的整条直线都是解。虚线给出当前点在两轴上的读数。</desc>
      <defs><pattern id="solution-grid" x="22" y="22" width="34" height="34" patternUnits="userSpaceOnUse"><path d="M34 0H0V34" stroke="var(--plot-line)" fill="none" stroke-width="1.5"/></pattern></defs>
      <rect x="22" y="22" width="340" height="204" fill="url(#solution-grid)" stroke="var(--plot-line)"/>
      <path class="axis" d="M16 124H370m-6 -4 6 4 -6 4 M192 232V13m-4 6 4 -6 4 6"/>
      <g text-anchor="middle" aria-hidden="true">
        <text x="376" y="145">x₁</text><text x="211" y="15">x₂</text>
        <text x="56" y="116">−4</text><text x="124" y="116">−2</text><text x="180" y="116">0</text><text x="260" y="143">2</text><text x="328" y="143">4</text>
        <text x="180" y="61">2</text><text x="180" y="95">1</text><text x="209" y="165">−1</text><text x="209" y="199">−2</text>
      </g>
      <path d="M22 209L362 39" stroke="var(--plot-active)" stroke-width="3"/>
      <path data-solution-guide class="cut" d="M192 90H260V124" fill="none"/>
      <circle data-solution-point cx="260" cy="90" r="7" fill="var(--plot-warm)" stroke="var(--plot-paper)" stroke-width="2"/>
    </svg>
    <div class="solution-reader">
      <div class="solution-control" hidden>
        <label for="free-t">先选 x₂ <output for="free-t">t = 1</output></label>
        <input type="range" id="free-t" min="-2" max="2" value="1" step="0.5">
      </div>
      <div aria-live="polite" aria-atomic="true">
        <span>两个数一起确定了</span>
        <strong data-solution-pair>(x₁, x₂) = (2, 1)</strong>
        <span>代回左边检查</span>
        <strong data-solution-check>2 − 2 × 1 = 0</strong>
      </div>
    </div>
  </div>
  <p class="plot-readout" data-solution-note>从原点向右走 2 格，再向上走 1 格，就到了 (2, 1)。</p>
</figure>

<script src="../assets/js/free-variable.js" defer></script>

滑块停在 0 时，点落在原点。把它拉到负数，点就沿原来的直线走到另一侧。图上只截取了一小段，$t$ 可以取任意实数。所有的解都能写成 $t(2,1)^\top$，所以只要记住一个向量 $(2,1)^\top$，就能还原整条直线。

把所有解放在一起，得到的就是**解空间**（Solution Space，也叫零空间 Null Space）。如果 $Au=Av=0$，那么 $A(su+tv)=0$，所以几个解乘上系数再加起来，得到的仍然是解。挑一组能这样拼出全部解、又没有哪个向量能由其余向量拼出来的解向量，就得到**基础解系**（Basis of the Solution Space）。后一个条件叫作线性无关。

**消元**（Elimination）就是把某个未知数从别的行中消掉。例如把第二行减去第一行的两倍，这个操作随时能用加回两倍第一行来撤销，所以前后是同一批解。把右端也带上，就能看见一个很容易漏掉的条件。

| 账单 | 第二行减两倍第一行 | 能否找到单价 |
| --- | --- | --- |
| 两张分别为 8 元和 16 元，数量为 $(1,2)$ 和 $(2,4)$ | $0w_1+0w_2=0$ | 新的一行没有约束，第一行有无穷多组实数解 |
| 只把 16 改记成 17 | $0w_1+0w_2=1$ | 没有哪组单价能满足这条式子 |

这两份账单的系数完全一样，齐次方程也一样。“能否沿某个方向调价而保持总价”只有在先找到一组可行单价后，才能用来判断原账单有几组解。

换成好几条方程，还能自由选几个数？先消元，看有几个位置已经被主元占住。主元的个数叫矩阵 $A$ 的**秩**（Rank），记作 $r$。在 $n$ 个未知数中，剩下 $n-r$ 个可以自由选择，基础解系也就有 $n-r$ 个向量。当 $r=n$ 时，齐次方程组只有零解。

!!! note "算法：用自由变量求基础解系"

    1. 用初等行变换把系数阵化为行最简阶梯形（Reduced Row Echelon Form）。
    2. 每个非零行的首个 1 所在列是主元列。对应未知数为主变量，其余为自由变量。
    3. 把自由变量依次设为标准坐标向量，即一个为 1，其它为 0。回代每次的主变量，得到一个完整解向量。
    4. 将这些向量用任意系数组合。自由变量部分的标准坐标保证这些向量线性无关。

!!! example "例题 0.1｜求矩阵零空间的基础解系"

    对本例的矩阵

    $$
    A=\begin{pmatrix}1&1&-1&-1\\2&-5&3&2\\7&-7&3&1\end{pmatrix}
    $$

    求基础解系和通解。

    ??? success "解答"

        | 步骤 | 行变换或操作 | 得到 |
        | --- | --- | --- |
        | 1 | $R_2\gets R_2-2R_1$ | $R_2=(0,-7,5,4)$ |
        | 2 | $R_3\gets R_3-7R_1$ | $R_3=(0,-14,10,8)$ |
        | 3 | $R_3\gets R_3-2R_2$ | $R_3=0$ |
        | 4 | $R_2\gets R_2/(-7)$ | $R_2=(0,1,-5/7,-4/7)$ |
        | 5 | $R_1\gets R_1-R_2$ | $R_1=(1,0,-2/7,-3/7)$ |
        | 6 | 令 $(x_3,x_4)=(1,0)$ | $\xi_1=(2/7,5/7,1,0)^\top$ |
        | 7 | 令 $(x_3,x_4)=(0,1)$ | $\xi_2=(3/7,4/7,0,1)^\top$ |

        到第 5 步，两行方程实际写的是 $x_1-\tfrac27x_3-\tfrac37x_4=0$ 和 $x_2-\tfrac57x_3-\tfrac47x_4=0$。把含 $x_3,x_4$ 的项移到右侧，设 $x_3=c_1,\ x_4=c_2$，得到 $x_1=(2c_1+3c_2)/7$、$x_2=(5c_1+4c_2)/7$。第 6 步让 $c_1=1,c_2=0$，就把所有乘着 $c_1$ 的系数单独读了出来。第 7 步同理。

        主变量为 $x_1,x_2$，自由变量为 $x_3,x_4$。通解是 $x=c_1\xi_1+c_2\xi_2$。回乘原矩阵，两列都得到零；最后两坐标成单位阵，确认为两条不同方向。

自由变量有几个，基础解系就要找几个彼此独立的解。得到向量后代回原方程，再检查它们是否张成整个零空间。

!!! warning "易错点"

    对方程组做的是行变换。随意交换两列会改变未知数的对应关系，除非同步记录变量置换。自由变量有多少个，基就有多少列，不能按原方程数猜测。

!!! tip "考点（推断）"

    计算题写出行操作、主列、自由变量取值和基，再用矩阵乘法检查。推导题可用线性性解释解空间为何封闭。

## 0.2 M2 内积与方阵的特征分解

<p class="src">📄 课件 ch0 p.14–41</p>

### 内积、夹角和规范正交基

实列向量的**内积**（Inner Product）按本节的约定记 $[x,y]=x^\top y=\sum_i x_i y_i$。它对两个变量都是线性的，且交换两边结果不变。取自身内积的平方根得到长度 $\lVert x\rVert_2=\sqrt{[x,x]}$。非零向量除以长度得到单位向量（Unit Vector）。复数情形用 $x^Hy$，第一个变量共轭线性，第二个变量线性，交换两边会得到共轭值。

对非零 $x,y$，柯西–施瓦茨不等式（Cauchy–Schwarz Inequality）给出 $\lvert[x,y]\rvert\le \lVert x\rVert_2\lVert y\rVert_2$。实向量夹角满足

$$
\cos\theta=\frac{[x,y]}{\lVert x\rVert_2\lVert y\rVert_2}.
$$

因此可用内积比较方向。内积为零的非零向量方向互相垂直，称**正交**（Orthogonal）。两两正交的非零向量线性无关，因为把其线性组合与其中一个向量取内积，会单独留下这一项的系数。

**规范正交基**（Orthonormal Basis，也称标准正交基）把每条基方向单位化。若 $e_i$ 都是单位且互相正交，$a=\sum_i\lambda_i e_i$ 中 $\lambda_i=e_i^\top a$。以这组向量为列，实方阵 $P$ 正交（Orthogonal Matrix）当且仅当 $P^\top P=I$。此时 $P^{-1}=P^\top$，用它变换向量不改变内积、长度和夹角。如只取若干列，仍有 $P^\top P=I$，但 $PP^\top$ 一般是投影矩阵。

### 为什么减去这一段就能垂直

用两列数据 $a_1=(1,1)^\top$、$a_2=(3,1)^\top$ 说明。想保留第一列的方向，同时让第二列里不再含有沿第一列的成分，试着从第二列减去 $t$ 倍的第一列。未知的是 $t$，目标是剩余向量和 $a_1$ 内积为零。

| 步骤 | 对一般向量的操作 | 代入这两列 |
| --- | --- | --- |
| 1 | 写剩余向量 $b_2=a_2-ta_1$ | $(3-t,1-t)^\top$ |
| 2 | 要求 $a_1^\top b_2=0$ | $(3-t)+(1-t)=0$ |
| 3 | 解出 $t=(a_1^\top a_2)/(a_1^\top a_1)$ | $t=4/2=2$ |
| 4 | 分别检查去掉和留下的部分 | 去掉 $(2,2)^\top$，留下 $(1,-1)^\top$，两者内积为零 |

分母为什么要除以 $a_1$ 的长度平方？如果把第一列换成两倍长的 $(2,2)^\top$，计算出来的系数会减半，变成 1，减掉的向量仍是 $(2,2)^\top$。只用分子就会让结果随第一列的长度随意变化。把已经处理好的方向逐个照此减去，就得到下面的正交化算法。

!!! note "算法：Gram–Schmidt 正交化"

    分两步做。先按 $b_1=a_1$、$b_i=a_i-\sum_{j<i}\frac{[b_j,a_i]}{[b_j,b_j]}b_j$ 去掉沿已处理方向的投影，再取 $e_i=b_i/\lVert b_i\rVert_2$。若某个 $b_i$ 为零，说明输入列线性相关，不能继续除以长度。也可用已单位化的 $e_j$，投影系数变为 $e_j^\top a_i$。

!!! example "例题 0.2｜Gram–Schmidt 构造单位正交基"

    对 $a_1=(1,1,0)^\top$、$a_2=(1,0,1)^\top$，求原来夹角的余弦并构造规范正交基。

    ??? success "解答"

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | $a_1^\top a_2=1$，两者长度均为 $\sqrt2$ | $\cos\theta=1/2$ |
        | 2 | $b_1=a_1$ | $b_1^\top b_1=2$ |
        | 3 | $b_2=a_2-(1/2)b_1$ | $(1/2,-1/2,1)^\top$ |
        | 4 | 两列分别除以 $\sqrt2,\sqrt6/2$ | $e_1=(1,1,0)^\top/\sqrt2$，$e_2=(1,-1,2)^\top/\sqrt6$ |
        | 5 | 回检 $e_1^\top e_2$ 及各自平方长度 | 0、1、1 |

        减去投影只沿原来两列张成的平面移动，所以张成空间不变。

### 特征值、相似与二次型

拿一个只做两件事的矩阵 $A=\begin{pmatrix}2&0\\0&-1\end{pmatrix}$。把任意点 $(a,b)$ 送进来，它都会把横坐标放大为两倍，把纵坐标变号。观察下面三支箭头，哪几支经过变换后还躺在原来那条直线上？

<figure class="lesson-visual" id="ml00-directions" data-figure-title="哪些向量经过变换仍沿原来的直线？">
<img src="../assets/figs/ml00-directions-1.svg" alt="横向向量变为两倍长，纵向向量翻转，斜向向量的终点从一、一变到二、负一">
<figcaption>同一个矩阵作用在三支箭头上。两幅图采用相同刻度，按坐标比较变化。</figcaption>
</figure>

横箭头 $u$ 变成 $2u$，竖箭头 $v$ 变成 $-v$。虽然竖箭头反了，仍在纵轴所在的直线上。斜箭头 $s$ 却从第一象限偏到第四象限。若硬写 $As=\lambda s$，从第一行读出 $\lambda=2$，从第二行读出 $\lambda=-1$，没有一个倍数能同时符合。可以用两次乘法检验一支给定的箭头，若要找出所有这样的方向，就要把倍数也当成未知数。

方阵若让某个非零 $x$ 仅沿自己所在的直线伸缩，$Ax=\lambda x$，则 $\lambda$ 是**特征值**（Eigenvalue）、$x$ 是**特征向量**（Eigenvector）。必须 $x\ne0$，否则任意数都能使等式成立。

为什么解题时会冒出一个行列式？先引入**单位矩阵**（Identity Matrix）$I$，它的主对角线上都是 1，其余位置都是 0，所以 $Ix=x$。这样就能把右边的 $\lambda x$ 写成矩阵乘法 $\lambda Ix$，再移项得到 $(\lambda I-A)x=0$。这正是 0.1 节的齐次方程。要留下自由变量，方阵的秩必须小于列数，等价于它的**行列式**（Determinant）为零。二阶行列式用主对角线乘积减去另一条对角线乘积。

| 要解决的问题 | 代入前面的 $A=\operatorname{diag}(2,-1)$ |
| --- | --- |
| 哪些数能使方程留下自由变量 | $\det(\lambda I-A)=(\lambda-2)(\lambda+1)-0=0$，得 $2,-1$ |
| 取 $\lambda=2$ 时哪一项能动 | $0x_1=0,\ 3x_2=0$，只许横坐标动，取 $(1,0)^\top$ |
| 取 $\lambda=-1$ 时呢 | $-3x_1=0,\ 0x_2=0$，只许纵坐标动，取 $(0,1)^\top$ |

本节也用 $E$ 表示 $I$。若把系数阵整体变号，齐次方程的解不变，所以写 $\det(A-\lambda I)=0$ 能求出相同的根。

- 按代数重数计，即一个根出现几次就记几次，所有特征值之和为迹（Trace，主对角元素之和）$\operatorname{tr}A$，之积为行列式 $\det A$。
- 转置具有同一特征多项式。$Ax=\lambda x$ 能推出 $A^kx=\lambda^kx$、$\varphi(A)x=\varphi(\lambda)x$。若 $A$ 可逆，$A^{-1}$ 的对应值是 $1/\lambda$，伴随矩阵的对应值是 $\det(A)/\lambda$。
- 不同特征值的特征向量线性无关；同一特征值的特征向量的非零线性组合仍对应这一值。
- **相似**（Similarity）写 $B=P^{-1}AP$。它描述同一个线性算子换基，保特征多项式，且 $B^k=P^{-1}A^kP$。相似关系具有自反、对称、传递性。
- $A$ **可对角化**（Diagonalization）当且仅当有 $n$ 个线性无关的特征向量。实对称矩阵总可用实正交基对角化，异特征值空间正交，同一特征空间内可再作 Gram–Schmidt。

!!! example "例题 0.3｜特征向量与正交对角化"

    对实对称矩阵 $A=\begin{pmatrix}3&2&4\\2&0&2\\4&2&3\end{pmatrix}$，求特征值和各空间的一组基，并写出正交对角化的列。

    ??? success "解答"

        第 4 步在求的是使 $Ax=-x$ 成立的向量。三行方程都能约成 $2x_1+x_2+2x_3=0$，所以可以先定 $x_1,x_3$，再由 $x_2=-2x_1-2x_3$ 算剩下一项。选 $(x_1,x_3)=(1,-1)$ 和 $(1,0)$，依次得到 $\alpha_2$ 和 $\alpha_3$。

        先找 $\lambda=-1$ 下方的两个列向量，再看正交化那行减掉的系数。第 5 步要减掉 $\alpha_3$ 沿 $\alpha_2$ 的分量，系数是 $(\alpha_2^\top\alpha_3)/(\alpha_2^\top\alpha_2)=1/2$。这里先做垂直，再除以各自长度，三个单位向量才可以作为 $Q$ 的列。

        | 步骤 | 操作 | 结果 |
        | --- | --- | --- |
        | 1 | 展开 $\det(\lambda I-A)$ | $\lambda^3-6\lambda^2-15\lambda-8=(\lambda-8)(\lambda+1)^2$ |
        | 2 | 求根，核对迹和行列式 | $8,-1,-1$，和为 6，积为 8 |
        | 3 | 对 $\lambda=8$ 解 $(8I-A)x=0$ | $x_1=x_3=2x_2$，基 $\alpha_1=(2,1,2)^\top$ |
        | 4 | 对 $\lambda=-1$ 解 $(-I-A)x=0$ | $2x_1+x_2+2x_3=0$，可取的基为 $\alpha_2=(1,0,-1)^\top$、$\alpha_3=(1,-2,0)^\top$ |
        | 5 | 对重根空间作正交化 | $\alpha_3-\tfrac12\alpha_2=(1/2,-2,1/2)^\top$ |
        | 6 | 单位化三列 | $q_1=\alpha_1/3$，$q_2=\alpha_2/\sqrt2$，$q_3=(1,-4,1)^\top/(3\sqrt2)$ |

        取 $Q=(q_1,q_2,q_3)$，则 $Q^\top AQ=\operatorname{diag}(8,-1,-1)$。同一特征值对应的空间可以选择不同的基，这里将两条对应特征值 $-1$ 的基向量分别记为 $\alpha_2,\alpha_3$。

**二次型**（Quadratic Form）是二次齐次式。将 $a_{ii}$ 放在对角，交叉项 $c_{ij}x_ix_j$ 的系数平分为 $a_{ij}=a_{ji}=c_{ij}/2$，得到 $f(x)=x^\top Ax$，其中 $A=A^\top$。这是因为展开时 $x_ix_j$ 会出现两次。对所有非零实 $x$ 有 $x^\top Ax>0$ 称**正定**（Positive Definite），恒小于零称负定（Negative Definite）。二次型的秩等于该对称矩阵的秩。

!!! tip "考点（推断）"

    特征题按“行列式、根、每个根的基础解系”作答。重根仍要解方程，不能用重复写同一向量凑列。将二次型写成矩阵时检查交叉系数是否加了两次。

## 0.3 M3 向量范数与矩阵范数

<p class="src">📄 课件 ch0 p.42–63</p>

**范数**（Norm）用实数衡量大小。向量范数要求 $\lVert x\rVert\ge0$ 且只在 $x=0$ 取零、$\lVert cx\rVert=\lvert c\rvert\lVert x\rVert$，并满足三角不等式 $\lVert x+y\rVert\le\lVert x\rVert+\lVert y\rVert$。交换 $x,y$ 可从三角不等式推出反三角不等式 $\lvert\lVert x\rVert-\lVert y\rVert\rvert\le\lVert x-y\rVert$。非零向量可按所用范数单位化。

| 向量范数 | 定义 | 怎样读 |
| --- | --- | --- |
| 1 范数 | $\lVert x\rVert_1=\sum_i\lvert x_i\rvert$ | 分量绝对值相加 |
| 2 范数 | $\lVert x\rVert_2=\sqrt{\sum_i\lvert x_i\rvert^2}$ | 欧氏长度 |
| $p$ 范数 | $\lVert x\rVert_p=(\sum_i\lvert x_i\rvert^p)^{1/p}$，$1\le p<\infty$ | 先幂再加，再开相应根 |
| 无穷范数 | $\lVert x\rVert_\infty=\max_i\lvert x_i\rvert$ | 最大分量绝对值 |

为什么能像日常的长度一样用三角不等式？先从每个分量的 $\lvert x_i+y_i\rvert\le\lvert x_i\rvert+\lvert y_i\rvert$ 出发。若要算 1 范数，两边求和即可。算无穷范数时，右边的两项各自不会超过该向量的最大分量绝对值，所以左边即使取最大值也不会超过这两个上限之和。

一般的 $1<p<\infty$ 还要处理幂次。取 $1/p+1/q=1$，也就是 $q=p/(p-1)$。Hölder 不等式（Hölder's Inequality）允许把乘积之和拆开估计，即 $\sum_i\lvert a_i b_i\rvert\le\lVert a\rVert_p\lVert b\rVert_q$。记 $b_i=\lvert x_i+y_i\rvert^{p-1}$，$S=\sum_i\lvert x_i+y_i\rvert^p$。

| 步骤 | 从分量到整体 |
| --- | --- |
| 留出一次幂 | $S=\sum_i\lvert x_i+y_i\rvert b_i\le\sum_i\lvert x_i\rvert b_i+\sum_i\lvert y_i\rvert b_i$ |
| 两项分别套用 Hölder | $S\le(\lVert x\rVert_p+\lVert y\rVert_p)\lVert b\rVert_q$ |
| 算共同因子 | $(p-1)q=p$，故 $\lVert b\rVert_q=(\sum_i\lvert x_i+y_i\rvert^p)^{1/q}=S^{1/q}$ |
| 消掉共同因子 | 若 $S>0$，两边除以 $S^{1/q}$。左边只剩 $S^{1-1/q}=S^{1/p}=\lVert x+y\rVert_p$ |

若 $S=0$，左侧长度已经为零，可直接下结论，无需做最后的除法。

在任意有限维空间先选基、取坐标的 $p$ 范数；对连续函数可把坐标求和换成 $\int_a^b\lvert f(t)\rvert^p\,dt$ 后开 $p$ 次根，或取区间最大绝对值。实对称正定 $A$ 还能定义加权范数（Weighted Norm）$\lVert x\rVert_A=\sqrt{x^\top Ax}$。由正交对角化可写 $A=B^\top B$，所以 $\lVert x\rVert_A=\lVert Bx\rVert_2$，正定让 $Bx$ 只在 $x=0$ 时为零。

有限维范数等价（Equivalence of Norms）指存在固定常数 $0<c_1\le c_2$ 夹住两范数的比值。直接从分量得到 $\lVert x\rVert_\infty\le\lVert x\rVert_1\le n\lVert x\rVert_\infty$ 和 $\lVert x\rVert_\infty\le\lVert x\rVert_2\le\sqrt n\lVert x\rVert_\infty$。一般证明用单位球面上连续函数的正最小值与最大值。等价使“误差范数趋于零”的结论不依赖选哪个有限维范数，大小的具体数值仍可不同。

### 矩阵范数、从属范数与应用

矩阵范数（Matrix Norm）除非负、齐次、三角条件外，这里进一步要求乘法相容 $\lVert AB\rVert\le\lVert A\rVert\lVert B\rVert$。与向量范数相容又指 $\lVert Ax\rVert_V\le\lVert A\rVert_M\lVert x\rVert_V$。这是两条不同的不等式。

- 这里的 $\lVert A\rVert_{m1}=\sum_{ij}\lvert a_{ij}\rvert$ 与向量 1 范数相容。按列看 $AB=(Ab_1,\ldots,Ab_k)$，把每列界相加得到乘法相容性。
- 本例的 Frobenius 范数 $\lVert A\rVert_{m2}=\lVert A\rVert_F=\sqrt{\sum_{ij}\lvert a_{ij}\rvert^2}=\sqrt{\operatorname{tr}(A^HA)}$。对 $AB$ 中每个行列内积用柯西–施瓦茨，再求和，得 $\lVert AB\rVert_F\le\lVert A\rVert_F\lVert B\rVert_F$；取 $B=x$ 即得与 2 范数相容。
- 从属范数（Induced Norm）用一个向量范数定义矩阵最大放大率

    $$
    \lVert A\rVert=\max_{\lVert x\rVert_V=1}\lVert Ax\rVert_V=\max_{x\ne0}\frac{\lVert Ax\rVert_V}{\lVert x\rVert_V}.
    $$

    由定义 $\lVert I\rVert=1$。一般矩阵范数只需 $\lVert I\rVert\ge1$。例如 $\lVert I_n\rVert_F=\sqrt n$。
- 这些常用的从属范数分别是最大绝对列和 $\lVert A\rVert_1$、最大奇异值即谱范数（Spectral Norm）$\lVert A\rVert_2$、最大绝对行和 $\lVert A\rVert_\infty$。元素平方和根式是 Frobenius 范数，不能当作谱范数。

最大绝对行和、列和为什么没有写反？试把输入想成一笔可以分配的额度。约束 $\lVert x\rVert_1=1$ 时，要把总共 1 个单位分给各分量。只给第 $j$ 个分量 1，就只取出矩阵第 $j$ 列。把额度分散给几列，输出的 1 范数至多是各列绝对值和的加权平均，不会超过其中最大的一列，集中在最大那列就能取到上界。

若约束改为 $\lVert x\rVert_\infty=1$，每个分量都可以取到绝对值 1。这时只需让某一行的输出尽可能大。以接下来的第二行 $(-3,4)$ 为例，取 $x=(-1,1)^\top$，两项同号相加得到 $3+4=7$。无论怎样选取，第一行最多达到 $1+2=3$，第二行最多达到 7，所以这里找的正是最大绝对行和。

!!! example "例题 0.4｜向量、矩阵与加权范数"

    对 $x=(3,-4)^\top$、$A=\begin{pmatrix}1&2\\-3&4\end{pmatrix}$，算三种常见向量范数及五种矩阵范数。取 $D=\operatorname{diag}(4,1)$，求 $\lVert x\rVert_D$。

    ??? success "解答"

        | 步骤 | 操作 | 结果 |
        | --- | --- | --- |
        | 1 | 对两个分量相加、平方开根、取最大 | $\lVert x\rVert_1=7,\ \lVert x\rVert_2=5,\ \lVert x\rVert_\infty=4$ |
        | 2 | 求 A 元素绝对值总和和平方和 | $\lVert A\rVert_{m1}=10,\ \lVert A\rVert_F=\sqrt{30}$ |
        | 3 | 取列和 4、6 中的较大值 | $\lVert A\rVert_1=6$ |
        | 4 | 取行和 3、7 中的较大值 | $\lVert A\rVert_\infty=7$ |
        | 5 | 算 $A^\top A=\begin{pmatrix}10&-10\\-10&20\end{pmatrix}$ 的最大特征值，再开根 | $\lVert A\rVert_2=\sqrt{15+5\sqrt5}$ |
        | 6 | 先求 $x^\top Dx=4\cdot9+16$ | $\lVert x\rVert_D=\sqrt{52}$ |

扰动界说明变化小的矩阵在一定条件下仍可逆。若 $\lVert A\rVert<1$，$I-A$ 可逆，且 $\lVert(I-A)^{-1}\rVert\le\lVert I\rVert/(1-\lVert A\rVert)$，$\lVert I-(I-A)^{-1}\rVert\le\lVert A\rVert/(1-\lVert A\rVert)$。可用 $I+A+A^2+\cdots$ 的几何级数理解界限。若原方阵 $A$ 可逆、$E=A^{-1}B$ 且 $\lVert E\rVert<1$，由 $A+B=A(I+E)$ 知 $A+B$ 仍可逆；相对逆误差 $\lVert(A+B)^{-1}-A^{-1}\rVert/\lVert A^{-1}\rVert\le\lVert E\rVert/(1-\lVert E\rVert)$。这里用 $I+E$，套 $I-E$ 型定理时使用 $-E$。条件数（Condition Number）$\operatorname{cond}(A)=\lVert A\rVert\lVert A^{-1}\rVert$，谱半径（Spectral Radius）$\rho(A)=\max_i|\lambda_i(A)|$ 不超过矩阵范数。

给出构造例，满列秩 $S$ 可把向量范数换为 $\lVert Sx\rVert$；固定非零 $y_0$ 可用矩阵范数 $\lVert xy_0^\top\rVert_M$ 定义向量范数；向量范数可生成从属矩阵范数；可逆 $S$ 也可用 $\lVert S^{-1}AS\rVert_M$ 构造新矩阵范数。

条件数究竟在提醒什么？设一台仪器把输入 $(u,v)^\top$ 记为 $(u,0.01v)^\top$，即 $A=\operatorname{diag}(1,0.01)$。看到读数 $(1,0.01)^\top$，还原出 $(1,1)^\top$。第二个读数若只偏高 $0.01$，解出的第二个分量就变成了 2。误差发生在一个被压扁的方向上，倒推时也就被放大。这里 $\lVert A\rVert_2=1$、$\lVert A^{-1}\rVert_2=100$，条件数为 100。若同样大小的误差出在第一个读数，恢复出的第一分量只偏 $0.01$。条件数大说明**有的方向**可能很敏感。

!!! tip "考点（推断）"

    范数题先写清下标，矩阵 $1$、$\infty$ 分别核对列和、行和，矩阵 $2$ 从 $A^HA$ 求。证明题多要求写出三角或相容不等式的计算链。

## 0.4 M4 多元函数求导

<p class="src">📄 课件 ch0 p.64–76</p>

把误差最小化，首先要知道把一个参数调高一点，误差会增大还是减小。设预测值是 $t$，目标是 3，误差分数为 $f(t)=(t-3)^2$。从 $t=1$ 出发，把预测调高 $h$，每调高一个单位对应的平均变化为

$$
\frac{f(1+h)-f(1)}{h}=\frac{(-2+h)^2-4}{h}=-4+h\quad(h\ne0).
$$

让 $h$ 越来越接近 0，就得到这一点的**导数**（Derivative）$f'(1)=-4$。负号告诉我们向右挪一小步能降低误差。这里的“一小步”很重要。若直接从 1 跳到 6，误差就从 4 增到 9。第 3 讲做梯度下降时会专门控制这一步的大小。

当一个函数同时依赖 $x_1$ 与 $x_2$，求 $\partial f/\partial x_1$ 时先把 $x_2$ 当常数，再交换角色求 $\partial f/\partial x_2$。把两个偏导上下排成一列，就是**列梯度**（Column Gradient）。对矩阵 $X\in\mathbb R^{m\times n}$ 的求法相同，第 $(i,j)$ 项是 $\partial f/\partial x_{ij}$，所以梯度和 $X$ 同形。

### 从两个分量推出矩阵求导规则 { #component-gradients }

令 $w=(w_1,w_2)^\top$，常量列向量 $a=(a_1,a_2)^\top$。先把内积写成 $a^\top w=a_1w_1+a_2w_2$。求第一项偏导时第二项是常数，求第二项偏导时第一项是常数，故

$$
\nabla_w(a^\top w)
=\begin{pmatrix}
\partial(a_1w_1+a_2w_2)/\partial w_1\\
\partial(a_1w_1+a_2w_2)/\partial w_2
\end{pmatrix}
=\begin{pmatrix}a_1\\ a_2\end{pmatrix}=a.
$$

对二次型，先乘出矩阵和右侧向量得到两项，再乘左侧 $w^\top$。设 $A=(a_{ij})$，四个乘积分别是

$$
\begin{aligned}
w^\top Aw
&=w_1(a_{11}w_1+a_{12}w_2)+w_2(a_{21}w_1+a_{22}w_2)\\
&=a_{11}w_1^2+(a_{12}+a_{21})w_1w_2+a_{22}w_2^2.
\end{aligned}
$$

交叉项含有两个变量，所以对每个变量求导时都贡献一项。平方项只贡献给自己对应的分量。

$$
\begin{aligned}
\frac{\partial(w^\top Aw)}{\partial w_1}&=2a_{11}w_1+(a_{12}+a_{21})w_2,\\
\frac{\partial(w^\top Aw)}{\partial w_2}&=(a_{12}+a_{21})w_1+2a_{22}w_2,\\
\nabla_w(w^\top Aw)
&=\begin{pmatrix}2a_{11}&a_{12}+a_{21}\\ a_{12}+a_{21}&2a_{22}\end{pmatrix}w
=(A+A^\top)w.
\end{aligned}
$$

两个非对角系数在展开式中乘的是同一个 $w_1w_2$，因此最后出现在 $A+A^\top$ 中。只有 $A$ 对称时才可直接合成 $2Aw$。例如 $A=\begin{pmatrix}2&3\\-1&4\end{pmatrix}$ 给出 $2w_1^2+2w_1w_2+4w_2^2$，在 $w=(1,-1)^\top$ 的两个偏导为 $(2,-6)^\top$。

| 函数（实数） | 同形或列导数 | 由来 |
| --- | --- | --- |
| $\operatorname{tr}(XX^\top)=\sum_{ij}x_{ij}^2$ | $2X$ | 每项平方独立 |
| $\operatorname{tr}(BX)$，$B$ 为 $n\times m$ | $B^\top$ | 展开 $\sum_{ij}b_{ji}x_{ij}$ |
| $a^\top w$ | $a$ | $w_j$ 的系数为 $a_j$ |
| $w^\top Aw$ | $(A+A^\top)w$ | 每个 $w_j$ 在两侧均出现 |
| $w^\top Aw$，$A=A^\top$ | $2Aw$ | 前式合并 |

和与标量乘积沿用单变量的求导规则。若改为对行 $x^\top$ 求导，上面的列梯度应转成行。矩阵微分也可写 $df=\operatorname{tr}((\partial f/\partial X)^\top dX)$，检查结果和 $X$ 同形。

!!! note "本节记号辨析"

    一种容易抄错的写法是 $\operatorname{tr}(XAX^\top)$ 却给出左乘 $(A+A^\top)X$，与给定的 $X(m\times n)$、$A(m\times m)$ 不配套。保留这个维度时应写 $\operatorname{tr}(X^\top AX)$，对 $X$ 求导得到 $(A+A^\top)X$。若 $A$ 是 $n\times n$ 而函数确为 $\operatorname{tr}(XAX^\top)$，其梯度应为右乘 $X(A+A^\top)$。在偏导展开处先写行，但最后 $2Ax$ 是列，这里统一为列。

!!! info "拓展（非课件）"

    **求导结果中谁要转置，可以先看一格。** 周志华《机器学习》附录 A.2 第 401 页把 $\operatorname{tr}(XB)$ 和 $\operatorname{tr}(X^\top B)$ 分开。假设 $X$ 只有两行两列，先把第一种迹展开成 $x_{11}b_{11}+x_{12}b_{21}+x_{21}b_{12}+x_{22}b_{22}$。挪动右上角的 $x_{12}$，受影响的系数是左下角的 $b_{21}$，所以整张梯度表是 $B^\top$。

    现在把 $X$ 先转置再乘，$x_{12}$ 已被放到左下角，取迹后它配到的恰好是 $b_{12}$，于是梯度直接等于 $B$。例如 $B=\begin{pmatrix}1&3\\7&2\end{pmatrix}$ 时，同样给 $x_{12}$ 加 1，前一种迹增加 7，后一种只增加 3。碰到两个候选答案形状恰巧相同，就挑一个非对称例子查一格。

### 最小二乘与正规方程

给很多可能无法同时满足的方程 $Ax=b$，选 $x$ 最小化残差平方和（Least Squares）。设 $A$ 是 $m\times n$、$x$ 是 $n\times1$、$b$ 是 $m\times1$。本节先展开：

$$
f(x)=\lVert Ax-b\rVert_2^2=x^\top A^\top Ax-2b^\top Ax+b^\top b.
$$

第一项用对称二次型导数，第二项是线性型，第三项是常数。因此列梯度为 $2A^\top Ax-2A^\top b$，令其为零得到**正规方程**（Normal Equations）$A^\top Ax=A^\top b$。等价地，残差 $Ax-b$ 与 $A$ 的各列正交。$A$ 列满秩时唯一解为 $(A^\top A)^{-1}A^\top b$。无满列秩时正规方程仍有解，不能贸然求逆，可用 §0.5–0.6 的奇异值分解或伪逆。

现在不求导也能判断这个驻点是不是最小值。设 $x_*$ 已满足正规方程，记 $r=Ax_*-b$。再给解加任意一列改动 $h$，新残差为 $r+Ah$。由于 $A^\top r=0$，交叉项 $r^\top Ah=(A^\top r)^\top h$ 恰好消失，只剩

$$
\lVert A(x_*+h)-b\rVert_2^2=\lVert r\rVert_2^2+\lVert Ah\rVert_2^2.
$$

右边多出一个非负数，所以换成别的解不可能改进结果。再回到开头的购物单，如果存在一种调价 $h\ne0$ 能让所有账单都不变，式中第二项正好为零。于是同一份最小误差可以由多套单价取得。这里从“损失最低”走到“解唯一”用上的正是 $A$ 列满秩。

!!! example "例题 0.5｜正交残差与最小二乘"

    取 $A=\begin{pmatrix}1&0\\0&1\\1&1\end{pmatrix}$、$b=(1,2,2)^\top$，根据上面的推导求最小二乘解并检查残差。

    ??? success "解答"

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | 两列互取内积及与 b 取内积 | $A^\top A=\begin{pmatrix}2&1\\1&2\end{pmatrix}$，$A^\top b=(3,4)^\top$ |
        | 2 | 解 $2x_1+x_2=3$ 与 $x_1+2x_2=4$ | $x=(2/3,5/3)^\top$ |
        | 3 | 回算 $Ax-b$ | $(-1/3,-1/3,1/3)^\top$ |
        | 4 | 与 A 的两列分别取内积 | 均为 0 |

### 向量函数的雅可比矩阵

对 $F=(f_1,\ldots,f_m)^\top$ 与 $x=(x_1,\ldots,x_n)^\top$，把每个输出分量的各项偏导写成一行，得到 $J_{ij}=\partial f_i/\partial x_j$，记为 $dF/dx^\top$。如果改用输入作行、输出作列，记为 $dF^\top/dx$，所得矩阵是前者的转置。例如 $F=Ax$ 时，按输出作行恰有 $J=A$。链式法则依形状相乘，例如 $J_{G\circ F}(x)=J_G(F(x))J_F(x)$，常数矩阵左乘输出时也左乘雅可比矩阵。

!!! example "例题 0.6｜计算雅可比矩阵"

    求 $F(x)=(x_1^2+x_2,x_1x_2)^\top$ 在 $x=(2,3)^\top$ 的雅可比，并写出本节的转置排列。

    ??? success "解答"

        | 步骤 | 对哪个输出求导 | 行 |
        | --- | --- | --- |
        | 1 | $f_1=x_1^2+x_2$ | $(2x_1,1)\mapsto(4,1)$ |
        | 2 | $f_2=x_1x_2$ | $(x_2,x_1)\mapsto(3,2)$ |
        | 3 | 按输出为行排列 | $dF/dx^\top=\begin{pmatrix}4&1\\3&2\end{pmatrix}$ |
        | 4 | 切换到输入为行 | $dF^\top/dx=\begin{pmatrix}4&3\\1&2\end{pmatrix}$ |

!!! tip "考点（推断）"

    推导题可能要求从残差展开到正规方程，写出梯度两项和最后的维度。若题面给另一种导数布局，先注明行或列，再按其顺序写，不要漏转置。

## 0.5 M5 矩阵分解

<p class="src">📄 课件 ch0 p.77–87</p>

### QR：把列拆成方向与坐标

QR 分解（QR Factorization）写作 $A=QR$。将 $A$ 的列按顺序规范正交化，得到列正交的 $Q$。第 $j$ 个原列只用 $q_1,\ldots,q_j$ 表示，因此坐标系数排成上三角（Upper Triangular）矩阵 $R$。对列满秩 $A\in\mathbb C^{m\times n}$，薄 QR 的 $Q$ 为 $m\times n$、$Q^HQ=I_n$，$R$ 是可逆的 $n\times n$ 上三角。可逆方阵是列满秩的一个特例。本节先以未单位化的 $b_j$ 表示，再把它们的长度转入 $R$。

!!! example "例题 0.7｜从单位正交基写薄 QR"

    把例题 0.2 的 $a_1=(1,1,0)^\top$ 和 $a_2=(1,0,1)^\top$ 按顺序排成 $A$ 的两列。求薄 QR 分解，约定 $R$ 的对角元取正。

    ??? success "解答"

        | 步骤 | 取什么 | 得到 |
        | --- | --- | --- |
        | 1 | 规范正交化第一列 | $q_1=(1,1,0)^\top/\sqrt2,\ r_{11}=\sqrt2$ |
        | 2 | 第二列在 $q_1$ 上的坐标 | $r_{12}=q_1^\top a_2=1/\sqrt2$ |
        | 3 | 剩余向量 $a_2-r_{12}q_1$ | $b_2=(1/2,-1/2,1)^\top,\ r_{22}=\sqrt6/2$ |
        | 4 | 单位化剩余量，复原 | $q_2=(1,-1,2)^\top/\sqrt6$；$R=\begin{pmatrix}\sqrt2&1/\sqrt2\\0&\sqrt6/2\end{pmatrix}$ |

        $QR$ 两列分别是 $r_{11}q_1$、$r_{12}q_1+r_{22}q_2$，回算得到两列原值。

### SVD：把任意矩阵分成输入方向、伸缩和输出方向

任意矩阵（可为矩形）都有**奇异值分解**（Singular Value Decomposition，SVD）。$A^HA$ 是 Hermite 半正定矩阵，因为 $x^HA^HAx=\lVert Ax\rVert_2^2$。从等式还能看出 $A^HAx=0$ 和 $Ax=0$ 同解，所以二者秩相等，且 $A^HA=0$ 当且仅当 $A=0$。

将 $A^HA$ 的特征值从大到小排列，奇异值（Singular Value）为 $\sigma_i=\sqrt{\lambda_i}$。本节使用 $n$ 个特征值，其中 $r=\operatorname{rank}(A)$ 个非零，后面用零补齐。数值软件常只列 $\min(m,n)$ 个对角位置。$V$ 的列 $v_i$ 是右奇异向量，$U$ 的列 $u_i$ 是左奇异向量。对非零 $\sigma_i$ 可用 $u_i=Av_i/\sigma_i$，以匹配正负号和次序。其余方向补成规范正交基。

| 表示 | 矩阵尺寸 |
| --- | --- |
| 完整 $A=UDV^H$ | $U:m\times m$，$D:m\times n$，$V:n\times n$；$U,V$ 酉（Unitary），即 $U^HU=I$、$V^HV=I$ |
| 紧致 $A=U_r\Sigma_rV_r^H$ | $U_r:m\times r$，$\Sigma_r:r\times r$，$V_r:n\times r$，只保留正奇异值 |
| 外积和 | $A=\sum_{i=1}^r\sigma_i u_i v_i^H$，列空间由前 $r$ 个 $u_i$ 张成，零空间由剩余 $v_i$ 张成 |

方阵可逆时所有奇异值正。$U,V$ 的基选择一般不唯一，但奇异值固定。特征分解用 $\lambda$ 描述方阵相似，在 SVD 中输入和输出可用不同基，描述的是非负伸缩。

对 $Ax=b$ 比较三种思路。若有 LU 分解（LU Factorization）$A=LU$，先解 $Ly=b$，再解 $Ux=y$。若方阵 $A=QR$，解 $Rx=Q^Hb$。对一般 $A=UDV^H$，左乘 $U^H$、令 $y=V^Hx$，得到 $Dy=c$，其中 $c=U^Hb$。有解需 $c_{r+1},\ldots,c_m$ 都为零。前 $r$ 项 $y_i=c_i/\sigma_i$，其余自由。最后 $x=Vy$，即一个特解加零空间通解。

可以用[前面那三支箭头](#ml00-directions)检查这一区别。对 $A=\operatorname{diag}(2,-1)$，特征值是 $2,-1$。但 $A^\top A=\operatorname{diag}(4,1)$，开平方只得到奇异值 $2,1$。竖箭头反向的信息去了哪里？选 $V=I$，把第二个输出方向写作 $(0,-1)^\top$，便有

$$
\underbrace{\begin{pmatrix}1&0\\0&-1\end{pmatrix}}_U
\underbrace{\begin{pmatrix}2&0\\0&1\end{pmatrix}}_D
\underbrace{\begin{pmatrix}1&0\\0&1\end{pmatrix}}_{V^\top}
=\begin{pmatrix}2&0\\0&-1\end{pmatrix}.
$$

从最右边向左读。先确定输入沿各个方向的份量，再乘非负的长度倍率，最后用输出方向拼回来。下一题把输入扩为三个分量，输出却只有两个。试着找出哪个输入分量无论怎么改都不会改变输出。

!!! example "例题 0.8｜比较完整与紧致 SVD"

    对 $A=\begin{pmatrix}3&0&0\\0&2&0\end{pmatrix}$ 写完整与紧致 SVD，并解 $Ax=(6,4)^\top$。

    ??? success "解答"

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | $A^\top A$ | $\operatorname{diag}(9,4,0)$，奇异值为 3、2，列端有一个额外零方向 |
        | 2 | 选左右基 | 完整 $U=I_2,D=A,V=I_3$ |
        | 3 | 去掉零方向 | $U_r=I_2,\Sigma_r=\operatorname{diag}(3,2)$，$V_r$ 为 $I_3$ 前两列 |
        | 4 | $c=U^\top b$，解 $Dy=c$ | $y_1=6/3=2,\ y_2=4/2=2,\ y_3$ 自由 |
        | 5 | $x=Vy$ | $x=(2,2,0)^\top+k(0,0,1)^\top$ |

        最短解取 $k=0$。若某行对应的奇异作用全零而 $c$ 的该项非零，精确方程会无解，仍可以保留可拟合分量求最小二乘。

复核紧致分解时可以按列重建 $A$。即使中间矩阵只剩两行两列，最右边的 $V_r^\top$ 还保留三列，因而乘出的矩阵仍然接收三个数。

!!! info "拓展（非课件）"

    **删掉零方向和删掉小方向，损失相同吗？** 《机器学习》附录 A.3 第 402 页把中间矩阵写作 $\Sigma$，对应这里的 $D$。例题 0.8 的第三个输入方向被乘成零，所以紧致写法删掉它还能原样还原矩阵。若再去掉奇异值 2 对应的方向，只留下第一行的 3，矩阵作用在 $(2,2,0)^\top$ 上就只给出 $(6,0)^\top$，原来的第二个输出 4 已无法恢复。

    量化这次损失可以看两个矩阵之差。它只有一个非零元素 2，Frobenius 范数恰好等于 2。如果反过来丢掉第一方向，就会留下误差 3。[第 8 讲的 PCA](ch08-dimensionality-reduction.md#pca-axis)也要在保留信息与减少坐标之间做类似选择。

!!! tip "考点（推断）"

    做 QR 写每列投影系数、剩余向量、单位向量。做 SVD 先把 $m,n,r$ 与各矩阵尺寸排出来，再写 $c,y,x$，避免把自由的零空间方向漏掉。

## 0.6 M6 投影、广义逆与正定

<p class="src">📄 课件 ch0 p.88–104</p>

### 投影沿什么方向

在平面上有点 $x=(2,0)^\top$，想用直线 $L$ 上的一点代替它。$L$ 上所有点的横纵坐标相等。如果只许竖直移动，那就保留横坐标 2，纵坐标也得变成 2。如果要求移动距离最短，落点还会一样吗？

<figure class="lesson-visual" id="ml00-projections" data-figure-title="竖直距离和正交投影距离有什么区别？">
<img src="../assets/figs/ml00-directions-2.svg" alt="点二、零沿竖直方向到达二、二，沿垂线只需走根号二到达一、一">
<figcaption>虚线是从原位置到落点的位移，右图的小方角表示垂直。两图用的是同一条目标直线 L。</figcaption>
</figure>

左图要走 2，右图只走 $\sqrt{2}$。把任意一个候选落点写成 $(a,a)^\top$，到原位置 $x$ 的距离平方为 $(2-a)^2+a^2=2(a-1)^2+2$，只有 $a=1$ 时最小。这个结果也可以从几何上解释。把右图垂足沿蓝线挪动一小段，就会出现一个直角三角形，新的距离是斜边，必定比原垂线段更长。

一般地，选定需要保留的方向集合 $L$，再指定可以丢掉的方向集合 $M$，就能描述左、右两种情况。记号 $\oplus$ 表示直和（Direct Sum），意思是每个向量都能且只能用这两部分拼出来。

若 $\mathbb C^n=L\oplus M$，每个 $x$ 有唯一分解 $x=y+z$，其中 $y\in L,\ z\in M$。沿 $M$ 到 $L$ 的投影（Projection）保留 $y$，丢掉 $z$。投影矩阵 $P=P_{L,M}$ 因此满足 $P^2=P$（幂等，Idempotence）。反过来，幂等矩阵沿自己的零空间投到列空间，因为 $x=Px+(I-P)x$，第二项被 $P$ 送到零。

若 $X,Y$ 分别是 $L,M$ 的列基，本节写 $P(X\mid Y)=(X\mid 0)$，故

$$
P=(X\mid0)(X\mid Y)^{-1}.
$$

左图丢掉竖直分量，竖直方向与 $L$ 斜交，称为**斜投影**（Oblique Projection）。右图取 $M=L^\perp$，这时得到**正交投影**（Orthogonal Projection），满足 $P^H=P$。设 $X$ 满列秩，要找 $y=Xc$，残差应满足 $X^H(x-Xc)=0$，所以

$$
P_L=X(X^HX)^{-1}X^H.
$$

若 $X$ 本来就是规范正交列，则简化为 $XX^H$。

!!! example "例题 0.9｜沿指定方向投影与正交投影"

    $L=\operatorname{span}\{(1,1)^\top\}$，$M=\operatorname{span}\{(0,1)^\top\}$。对 $x=(2,0)^\top$，分别沿 $M$ 投影和作正交投影。

    ??? success "解答"

        斜投影先定残差方向 $(0,1)^\top$。把 $(a,a)+(0,b)=(2,0)$ 按坐标拆开，第一坐标给 $a=2$，第二坐标给 $a+b=0$。正交投影先让残差垂直于 $(1,1)^\top$。此时 $x-y=(2-a,-a)$，内积 $2-a-a=0$，得 $a=1$。两种投影落在同一条线上，决定落点的是不同的残差条件。

        先写分解式 $x=y+z$，确认其中 $y$ 属于 $L$、$z$ 属于 $M$。再对照正交投影公式中的 $X^\top X$。本题 $X$ 只有一列，$X^\top X$ 等于这个方向向量的长度平方 $2$。

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | 使 $(y,z)=((a,a),(0,b))$ 满足 $x=y+z$ | $a=2,b=-2$，沿 $M$ 的投影是 $(2,2)^\top$ |
        | 2 | 将上述规则用于任意输入 $x$ | $P_{L,M}=\begin{pmatrix}1&0\\1&0\end{pmatrix}$，满足 $P^2=P$ |
        | 3 | 取 $X=(1,1)^\top$，$X^\top X=2$ | $P_L=\tfrac12\begin{pmatrix}1&1\\1&1\end{pmatrix}$ |
        | 4 | 用 $P_L$ 乘原向量 | 投影 $(1,1)^\top$；残差 $(1,-1)^\top$ 与 $X$ 正交 |

        斜投影的残差是 $(0,-2)^\top$，沿指定的 $M$。同一目标空间可有不同投影矩阵，正交投影额外要求残差垂直。

### Moore–Penrose 广义逆

如果顾客总是按相同比例购买，账单能确定一组组合价格，却不能给出每件商品唯一的单价。有人会问，既然普通逆不存在，计算器为什么仍能返回一列特定的数？这里多用了一个选择标准。先把拟合误差降到最低，再从同样好的答案里取长度最小的一个。用 SVD 看，能通过非零奇异值倒推回去的部分已经确定，剩下完全不影响预测的分量设为零时长度最小。

对 $A\in\mathbb C^{m\times n}$，Moore–Penrose 逆（Moore–Penrose Pseudoinverse）$A^+\in\mathbb C^{n\times m}$ 是满足四个 Penrose 方程的唯一 $X$：

$$
AXA=A,\qquad XAX=X,\qquad (AX)^H=AX,\qquad (XA)^H=XA.
$$

满列秩可用 $(A^HA)^{-1}A^H$，满行秩可用 $A^H(AA^H)^{-1}$。方阵可逆则回到 $A^{-1}$，零矩阵的伪逆也是相反尺寸的零矩阵。对满秩分解 $A=FG$，$F$ 满列秩、$G$ 满行秩，构造 $A^+=G^+F^+$。由 $F^+F=I,GG^+=I$ 可代回四式。SVD 基下同样直接，四式要求只反转非零伸缩，所以有

$$
A^+=V_r\Sigma_r^{-1}U_r^H.
$$

取倒数后要交换左右位置，零奇异值保留零贡献。秩为 $r$ 时，可用对应非零奇异值的前 $r$ 列计算，其余列的贡献为零。若 $B=\begin{pmatrix}A\\A\end{pmatrix}$，$B^+=\tfrac12(A^+\mid A^+)$，两份数据等权汇总。$A^+b$ 即最小二乘中的最小范数解，即便 $b$ 含不在列空间里的分量也可使用。

伪逆的性质包括：$\operatorname{rank}(A^+)=\operatorname{rank}(A)$、$(A^+)^+=A$，共轭转置或转置与伪逆可交换。$(A^HA)^+=A^+(A^H)^+$、$(AA^H)^+=(A^H)^+A^+$；$A^+=(A^HA)^+A^H=A^H(AA^H)^+$。$A^+$ 与 $A^H$ 有同一列空间及零空间。

!!! example "例题 0.10｜用伪逆取最小范数解"

    求 $A=(1,1)$ 的 $A^+$，再求 $Ax=4$ 的最小范数解并用增广系统的堆叠公式复核。

    ??? success "解答"

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | $AA^\top=2$，使用满行秩公式 | $A^+=\tfrac12(1,1)^\top$ |
        | 2 | 回验 $AA^+=1$ 与 $A^+A=\tfrac12\begin{pmatrix}1&1\\1&1\end{pmatrix}$ | 前二式给恒等复原，两个矩阵对称，都可验证方程 |
        | 3 | $x_*=A^+\cdot4$ | $x_*=(2,2)^\top$，其它解为 $x_*+t(1,-1)^\top$，平方长度 $8+2t^2$ |
        | 4 | 上下堆叠成 $B=\begin{pmatrix}1&1\\1&1\end{pmatrix}$ | $B^+=\tfrac14\begin{pmatrix}1&1\\1&1\end{pmatrix}$ |

### Hermite 正定与矩阵序

满足 $A=A^H$ 的方阵称 Hermite 矩阵（Hermitian Matrix）。$x^HAx$ 为实数，对所有非零 $x$ 严格大于零是正定，任意 $x$ 非负是半正定（Positive Semidefinite，本节称非负定）。由酉对角化 $A=U\Lambda U^H$，令 $z=U^Hx$，二次型化为 $\sum_i\lambda_i\lvert z_i\rvert^2$。于是正定当且仅当所有特征值正，半正定当且仅当都非负。也可写 $A=P^HP$，正定时 $P$ 可逆；或取唯一半正定平方根。正定阵的正倍数、和、逆仍正定。两个可交换的正定矩阵乘积也正定；可交换的正定与半正定矩阵乘积半正定。

!!! example "例题 0.10a｜每个元素都为正，矩阵就正定吗"

    给 $A=\begin{pmatrix}1&2\\2&1\end{pmatrix}$。先试 $x=(1,1)^\top$，再把第二个分量改成 $-1$。能由第一次试算断定正定吗？

    ??? success "解答"

        | $x$ | $Ax$ | $x^\top Ax$ |
        | --- | --- | --- |
        | $(1,1)^\top$ | $(3,3)^\top$ | $3+3=6$ |
        | $(1,-1)^\top$ | $(-1,1)^\top$ | $-1-1=-2$ |

        展开就是 $x_1^2+4x_1x_2+x_2^2$。改变一个分量的符号，交叉项也变号，足以抵消两个平方项。二次型既能为正也能为负，这个矩阵不定。要肯定正定必须覆盖所有非零方向，要否定它只需找到一个使结果非正的方向。

矩阵序（Loewner Order）写 $A\succeq B$，表示 $A-B$ 半正定，从而 $x^HAx\ge x^HBx$。可传递、加同一矩阵、作非负线性组合，以及作合同（Congruence）$P^HAP\succeq P^HBP$。正定阵的逆序反转为 $A^{-1}\preceq B^{-1}$；下面使用的平方保序条件包括 $A,B$ 可交换且正定。对半正定 $A$，有 $A\preceq(\operatorname{tr}A)I$。

!!! note "正定与半正定判据辨析"

    正定矩阵的顺序主子式**严格为正**判据成立。半正定要看**全部**主子式非负，或直接看特征值非负。反例 $\operatorname{diag}(0,-1)$ 两个顺序主子式都是零，却有负特征值。条件 $\operatorname{tr}A>\lambda_i(A)$ 也不能反推正定，如 $\operatorname{diag}(2,2,-1)$ 的迹为 3，却有负特征值。

    这里的 $I-AA^+$ 是正交投影，因此总是**半正定**；存在非零列空间时它在该空间取零。$B^H(I-AA^+)B$ 同样半正定，只有 $(I-AA^+)B$ 列满秩时才正定。

!!! tip "考点（推断）"

    投影先检验 $P^2=P$，正交还检验 $P^H=P$。伪逆题写清矩阵尺寸并用 Penrose 方程或 SVD 验算。判断正定优先看特征值或正确的主子式判据。

## 本章小结

- $Ax=0$ 用行化简找主列与自由列，得到 $n-r$ 条基础解向量。
- 内积给长度和方向；Gram–Schmidt 先减已知方向的投影，再单位化。特征分解先找根，再解各自的齐次方程。
- 矩阵 1 范数取最大绝对列和，无穷取最大绝对行和，2 范数是最大奇异值，Frobenius 取全部元素平方和开根。
- 标量对列向量求列梯度。$x^\top Ax$ 的梯度为 $(A+A^\top)x$，最小二乘令 $A^\top(Ax-b)=0$。
- QR 用正交列与上三角坐标。SVD 用左右基与非负奇异值，逆转非零奇异值即可得伪逆。
- 投影满足 $P^2=P$，正交投影再满足 $P^H=P$。实对称或 Hermite 矩阵的正定、半正定看特征值正或非负。

## 自测题

??? question "Q1. 自由变量的两个方向"

    齐次方程组系数阵两行为 $(1,1,1)$ 与 $(2,2,2)$。求秩、基础解系和通解。

    ??? success "答案"

        | 步骤 | 操作 | 结果 |
        | --- | --- | --- |
        | 1 | $R_2\gets R_2-2R_1$ | 第二行清零，秩 1 |
        | 2 | $x_2=1,x_3=0$ | $(-1,1,0)^\top$ |
        | 3 | $x_2=0,x_3=1$ | $(-1,0,1)^\top$ |

        通解为最后两向量的任意组合。

??? question "Q2. 用内积读垂直关系"

    $u=(3,4)^\top,\ v=(4,-3)^\top$。求内积、夹角以及两个单位向量。

    ??? success "答案"

        内积 $3\cdot4+4\cdot(-3)=0$，两长度均为 5，所以夹角 $90^\circ$。单位向量分别为 $(3/5,4/5)^\top$ 与 $(4/5,-3/5)^\top$。

??? question "Q3. 非对称阵的特征分解"

    求 $A=\begin{pmatrix}2&1\\0&1\end{pmatrix}$ 的特征值和对应空间各一组基。

    ??? success "答案"

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | 上三角的特征行列式 | $(\lambda-2)(\lambda-1)$ |
        | 2 | $\lambda=2$，解 $(2I-A)x=0$ | $x_2=0$，取 $(1,0)^\top$ |
        | 3 | $\lambda=1$，解 $(I-A)x=0$ | $x_1+x_2=0$，取 $(-1,1)^\top$ |

        两向量线性无关，能对角化；这个例子的两个方向不正交。

??? question "Q4. 交叉项的系数如何放"

    把 $3x_1^2-2x_1x_2+2x_2^2$ 写成二次型。判正定，并核对 $x=(1,2)^\top$ 的值。

    ??? success "答案"

        对称矩阵 $A=\begin{pmatrix}3&-1\\-1&2\end{pmatrix}$。顺序主子式为 3、5，均正，所以正定。代入得 $3-4+8=7$。

??? question "Q5. 区分谱范数和 Frobenius 范数"

    对 $A=\begin{pmatrix}1&1\\0&1\end{pmatrix}$，求 $\lVert A\rVert_1,\lVert A\rVert_\infty,\lVert A\rVert_F,\lVert A\rVert_2$。

    ??? success "答案"

        | 步骤 | 求法 | 结果 |
        | --- | --- | --- |
        | 1 | 最大绝对列和 | 2 |
        | 2 | 最大绝对行和 | 2 |
        | 3 | 所有元素平方和开根 | $\sqrt3$ |
        | 4 | $A^\top A=\begin{pmatrix}1&1\\1&2\end{pmatrix}$，取最大特征值开根 | $\sqrt{(3+\sqrt5)/2}$ |

??? question "Q6. 非对称二次型的列梯度"

    $f(x)=x^\top Ax$，$A=\begin{pmatrix}1&2\\0&3\end{pmatrix}$。在 $x=(1,2)^\top$ 求列梯度。

    ??? success "答案"

        $f=x_1^2+2x_1x_2+3x_2^2$，分量求导得到 $(2x_1+2x_2,\ 2x_1+6x_2)^\top$，代入为 $(6,14)^\top$。用 $(A+A^\top)x$ 可复核。

??? question "Q7. 用正规方程拟合一个常数"

    $A=(1,1)^\top$，$b=(2,4)^\top$，最小化 $\lVert Ax-b\rVert^2$。残差和列空间关系如何？

    ??? success "答案"

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | $A^\top A,\ A^\top b$ | 2，6 |
        | 2 | 解 $2x=6$ | $x=3$ |
        | 3 | 算 $Ax-b$ 再取内积 | 残差 $(1,-1)^\top$，与 A 的列正交 |

??? question "Q8. 从正交化读出 R"

    矩阵的两列依次为 $(1,1,0)^\top$ 和 $(1,0,1)^\top$。按例题 0.7 做薄 QR 分解，令 $R$ 的对角元取正。为什么 $r_{21}=0$？$r_{12}$ 和 $r_{22}$ 分别是多少？

    ??? success "答案"

        第一列就是 $r_{11}q_1$，不需要 $q_2$，故 $r_{21}=0$。第二列先投影到 $q_1$，其坐标 $r_{12}=1/\sqrt2$，再取剩余长度 $r_{22}=\sqrt6/2$。

??? question "Q9. 秩亏时的奇异值与方程"

    $A=\begin{pmatrix}0&2\\0&0\end{pmatrix}$。找一个非零奇异方向对应对，并判断 $Ax=(4,1)^\top$ 是否有精确解及最短最小二乘解。

    ??? success "答案"

        | 步骤 | 计算 | 结果 |
        | --- | --- | --- |
        | 1 | $A^\top A=\operatorname{diag}(0,4)$ | $\sigma_1=2,\ v_1=(0,1)^\top$ |
        | 2 | $u_1=Av_1/2$ | $(1,0)^\top$ |
        | 3 | $Ax=(2x_2,0)^\top$ | 第二行永远为零，无精确解 |
        | 4 | 匹配可拟合分量，零空间坐标取零 | $x_2=2,\ x_1=0$，得 $(0,2)^\top$ |

??? question "Q10. 投影结果会相同吗"

    沿用例题 0.9 的 $L=\operatorname{span}\{(1,1)^\top\}$ 和 $M=\operatorname{span}\{(0,1)^\top\}$。把 $x=(0,2)^\top$ 投到 $L$ 上，沿 $M$ 投影与正交投影各得到什么？

    ??? success "答案"

        $x$ 在 $M$ 内，沿 $M$ 的投影为零；正交投影为 $\tfrac12(2,2)^\top=(1,1)^\top$。目标空间相同，丢掉的方向不同。

??? question "Q11. 零奇异值怎么取伪逆"

    求 $A=\operatorname{diag}(3,0)$ 的 $A^+$ 和 $AA^+$。

    ??? success "答案"

        非零奇异值 3 取倒数，零方向继续为零，所以 $A^+=\operatorname{diag}(1/3,0)$。$AA^+=\operatorname{diag}(1,0)$，它投影到第一坐标轴。

??? question "Q12. 正定、半正定还是不定"

    判 $A=\operatorname{diag}(2,0)$ 与 $B=\operatorname{diag}(2,-1)$，并给出使后者取负值的向量。

    ??? success "答案"

        $A$ 半正定，沿 $(0,1)^\top$ 取零，所以不正定。$B$ 有正负两个特征值，是不定矩阵（Indefinite Matrix），取 $(0,1)^\top$ 时二次型为 $-1$。

??? question "Q13. 两份账单能恢复单价吗"

    每本练习册 $u$ 元，每支笔 $v$ 元。第一人买 1 本 2 支付 8 元，第二人买 2 本 4 支付 16 元。能唯一确定两种单价吗？现在增加一条记录，第三人买 2 本 1 支付 10 元，情况有什么变化？

    ??? success "答案"

        | 步骤 | 计算 | 结论 |
        | --- | --- | --- |
        | 1 | 第二个方程减去第一个的两倍，得到 $0=0$ | 前两行只给出 $u+2v=8$，例如 $(4,2)$ 和 $(6,1)$ 都可行 |
        | 2 | 第三个方程 $2u+v=10$ 减去第一个的两倍 | $-3v=-6$，得 $v=2$ |
        | 3 | 回代第一个方程 | $u=4$，两列都有主元，解唯一 |

        真正带来新信息的是第三人的购买比例。单纯把前两张账单再复印一遍不会增加秩。
