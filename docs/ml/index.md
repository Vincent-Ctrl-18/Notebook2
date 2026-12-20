# 机器学习

如果你担心线性代数学得不够好，可以先读[垃圾邮件过滤器的例子](ch01-introduction.md#12)，接着[调整八台设备的送检阈值](ch02-model-evaluation.md#ml02-threshold)，看看少漏报一台需要多检查几台。遇到矩阵、向量和导数时，再回到[第 0 讲](ch00-math-foundations.md)做对应的小题。

读到 $\mathbb E$ 可以从[三封邮件的平均损失](ch01-introduction.md#ml01-expectation)开始。接着比较[同一位顾客的多次预测](ch02-model-evaluation.md#ml02-variance)，就能把均值和方差分开。若在一长串求导式里跟丢了方向，先用[只有一个权重的神经元](ch11-neural-networks.md#ml11-chain)算一次链式法则。做题前先看清样本按行还是按列放、对数用什么底、求和后有没有除以样本数。

<div class="chapter-meta">12 讲｜建议学习 60.5 h｜130 道例题｜163 道自测</div>

第一次读公式时，先写一句话说明在算什么。比如“降低阈值，原来排在边缘的两台设备会一起送检”，再去算查准率和召回率。推导卡住时，可以从下面对应的图回到这个问题。

- [课件原图索引](sources.md#original-figures) · 从课件页码回到原图和读图步骤
- [教材章页对照](sources.md#textbooks) · 周志华《机器学习》第 1 版的印刷页、PDF 页序、公式记号和例题勘误
- [术语表](glossary.md) · 回查中英术语、缩写和符号
- [考前速查](cheatsheet.md) · 练默写公式和算法
- [考点分析（推断）](exam-analysis.md) · 按代表例题定位训练重点
- [100 分闭卷模拟卷](mock-exam.md) · 逐题展开详解和评分点

## 学习路线

```mermaid
flowchart TB
    A["0 数学基础和 1 学习任务"] --> B["2 模型评估"]
    B --> C["3 线性模型"]
    C --> D["4 贝叶斯分类和 5 支持向量机"]
    C --> E["6 决策树和 7 集成学习"]
    A --> F["8 降维和 9 聚类"]
    B --> F
    A --> G["10 强化学习"]
    C --> H["11 神经网络和反向传播"]
    B --> H
```

| 讲次 | 建议学时 | 重要度（推断） | 练到能独立完成 |
|---|---:|---|---|
| [0 数学基础提要](ch00-math-foundations.md) | 4 h | ★★★★☆ | 消元、内积、范数、求导、特征分解和投影 |
| [1 概论](ch01-introduction.md) | 2 h | ★★★☆☆ | 从场景判断学习类型，区分损失和风险 |
| [2 模型评估与选择](ch02-model-evaluation.md) | 5 h | ★★★★★ | 折分防泄漏，按预测排序求 ROC/AUC，并用混淆矩阵计算 P/R/F1 |
| [3 线性模型](ch03-linear-models.md) | 6 h | ★★★★★ | 推导正规方程和对数几率回归梯度，比较 LDA 和多分类 |
| [4 贝叶斯分类器](ch04-bayesian-classifiers.md) | 5 h | ★★★★★ | 逐类算后验、条件风险、朴素贝叶斯预测与拉普拉斯修正 |
| [5 支持向量机](ch05-support-vector-machines.md) | 5 h | ★★★★★ | 列间隔约束、对偶和 KKT，求支持向量与决策分数 |
| [6 决策树](ch06-decision-trees.md) | 5 h | ★★★★★ | 用频数手算信息增益、增益率、基尼，并判断剪枝 |
| [7 集成学习](ch07-ensemble-learning.md) | 4 h | ★★★★☆ | 求 AdaBoost 权重、提升树残差和多数投票 |
| [8 降维与度量学习](ch08-dimensionality-reduction.md) | 5 h | ★★★★★ | 选 PCA 主轴、求坐标与重构，做 MDS 双中心化 |
| [9 聚类](ch09-clustering.md) | 6 h | ★★★★★ | 用距离联结样本，手推 k-means、混合高斯 EM、DBSCAN |
| [10 强化学习](ch10-reinforcement-learning.md) | 5.5 h | ★★★★☆ | 分状态、动作、回报并做 Bellman、MC、TD、Sarsa、Q 学习更新 |
| [11 神经网络](ch11-neural-networks.md) | 8 h | ★★★★★ | 列感知机更新表、前向中间值及输出与隐层的 BP 梯度 |
| 合计 | 60.5 h | | |

## 一讲读懂一幅图

下表中的链接直接打开正文相应位置。带操作的图可以复位，打印或关闭脚本后仍能对照题面和计算表阅读。

| 讲次 | 先试着回答 | 再检查哪一步 |
| --- | --- | --- |
| 0 | [同一个向量为什么可以有两种投影？](ch00-math-foundations.md#ml00-projections) | 看被丢掉的方向。再调[自由变量](ch00-math-foundations.md#free-variable)，检查为何仍满足原方程 |
| 1 | [两条曲线都穿过已知点，哪条能预测新点？](ch01-introduction.md#ml01-two-fits) | 用左右两幅图的新点检验同一选择 |
| 2 | [同分设备一起送检，四个格子怎样变？](ch02-model-evaluation.md#ml02-threshold) | 降一档阈值，同时看送检台数、漏报数和 ROC 坐标 |
| 3 | [拟合线没穿过任何样本，也能最好吗？](ch03-linear-models.md#ml03-residuals) | 调斜率，追踪左图三条残差和右图一个点 |
| 4 | [一千封邮件里，看到“中奖”后要数哪一摞？](ch04-bayesian-classifiers.md#email-counts) | 算完后验再看[两块错分面积](ch04-bayesian-classifiers.md#ml04-error-area)，分清错误次数与错一次的代价 |
| 5 | [花瓣测量稍有偏差，哪条线更稳？](ch05-support-vector-machines.md#ml05-iris-gap) | 先圈限制间隔的两个点，再看[函数间隔和损失](ch05-support-vector-machines.md#ml05-loss) |
| 6 | [一条从根到叶的路径占平面上哪块区域？](ch06-decision-trees.md#ml06-regions) | 在[购物树上换一次提问](ch06-decision-trees.md#shop-split)，检查叶中有多少买与不买的顾客 |
| 7 | [三个分类器各错一题，投票能全对吗？](ch07-ensemble-learning.md#ml07-votes) | 接着跟踪[两颗变大的圆点](ch07-ensemble-learning.md#ml07-adaptive)，分清样本权重和分类器票重 |
| 8 | [旋转主轴，为什么方差和重构误差此消彼长？](ch08-dimensionality-reduction.md#pca-axis) | 再看[两类点的投影](ch08-dimensionality-reduction.md#ml08-two-axes)，判断投影后还剩多少类别信息 |
| 9 | [两簇都碰到点 5，会合成一簇吗？](ch09-clustering.md#ml09-border) | 先换扩张方向，再降核心门槛。比较[树形图切割](ch09-clustering.md#dendrogram-cut)怎样改变分组 |
| 10 | [收到同一次奖赏，为什么一边调高、一边调低？](ch10-reinforcement-learning.md#ml10-step) | 切换后继动作、折扣和步长，对照 Sarsa 与 Q-学习 |
| 11 | [一根输入边影响两个输出，要把哪两项相加？](ch11-neural-networks.md#ml11-branches) | 先在 [Sigmoid 曲线上看局部斜率](ch11-neural-networks.md#sigmoid-tangent)，再沿两条路径反传 |

## 怎样练

1. 第 0、1 讲可交替。第 2 讲先辨训练、验证、测试，否则后面的模型得分难以解释。
2. 做第 3–7 讲时，每种模型画出一张输入、分数、目标及优化表。把线性模型和 SVM 按推导原样写一遍。概率和树模型都从小样本频数算起。
3. 第 8、9 讲先统一样本行列和距离口径。第 10 讲每步标清当前状态、奖励和下一状态。第 11 讲先标节点和权重，再前向、反向、同步更新。
4. 做题时先折起答案。对易错公式在纸上写出变量含义和形状，隔一段时间重新做错题。

这里提供闭卷练习。模拟题型与重点来自课程材料的推断，实际考试方式以教师最新通知为准。原考核说明收录在下方资料索引。

[本课程参考资料与页码索引](sources.md)
