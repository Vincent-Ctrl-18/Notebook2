# 机器学习

如果你担心线性代数学得不够好，可以先读[垃圾邮件过滤器的例子](ch01-introduction.md#12)，接着用[八个样本的评分](ch02-model-evaluation.md#roc-pr-threshold)练习判断模型好不好用。遇到矩阵、向量和导数时，再回到第 0 讲做对应的小题。做题前先看清样本按行还是按列放、对数用什么底、求和后有没有除以样本数。

<div class="chapter-meta">12 讲｜建议学习 60.5 h｜112 道例题｜151 道自测</div>

可以先动手试试[自由变量](ch00-math-foundations.md#free-variable)、[决策树分组](ch06-decision-trees.md#shop-split)、[PCA 投影](ch08-dimensionality-reduction.md#pca-axis)和 [Sigmoid 的切线](ch11-neural-networks.md#sigmoid-tangent)。每次只改一个条件，先猜结果，再看图上的变化。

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

## 怎样练

1. 第 0、1 讲可交替。第 2 讲先辨训练、验证、测试，否则后面的模型得分难以解释。
2. 做第 3–7 讲时，每种模型画出一张输入、分数、目标及优化表。把线性模型和 SVM 按推导原样写一遍。概率和树模型都从小样本频数算起。
3. 第 8、9 讲先统一样本行列和距离口径。第 10 讲每步标清当前状态、奖励和下一状态。第 11 讲先标节点和权重，再前向、反向、同步更新。
4. 做题时先折起答案。对易错公式在纸上写出变量含义和形状，隔一段时间重新做错题。

这里提供闭卷练习。模拟题型与重点来自课程材料的推断，实际考试方式以教师最新通知为准。原考核说明收录在下方资料索引。

[本课程参考资料与页码索引](sources.md)
