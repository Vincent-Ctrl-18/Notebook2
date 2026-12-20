# 机器学习术语表

按课程顺序查阅中文、英文或缩写。同一概念在多讲出现时，复习它首次被系统讲解的章节，再回到当前题目的符号。

| 容易混淆的词 | 如何辨认 |
| --- | --- |
| Bias | 偏差–方差中的系统偏离，或线性模型和神经元中的常数偏置 |
| Entropy、Cross-entropy | 熵度量一个分布的不确定性，交叉熵用目标分布对另一个分布的负对数打分 |
| MAP | 贝叶斯判类选类别的后验众数；参数估计选参数的后验众数；混合聚类选分量的后验众数 |
| LDA、PCA | LDA 用标签寻找可分方向，PCA 从总体方差寻找主方向 |
| 类别标签、簇标记 | 分类编号对应已知语义，聚类编号可整体重命名 |
| Model-based | 概论指学得参数化预测模型，强化学习指使用环境转移和奖赏模型 |
| Iteration、Epoch | 迭代是一次更新，训练轮表示走过一遍训练集 |

## 0 数学基础提要

[对应章节](ch00-math-foundations.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 向量、矩阵、转置 | Vector, Matrix, Transpose | 把若干数有序排列，按行列组织。转置交换行与列，矩阵乘法看中间尺寸是否一致。 |
| 消元、单位矩阵、齐次线性方程组 | Elimination, Identity Matrix, Homogeneous Linear System | 可逆的行变换保持解集。单位矩阵乘向量保留原值。齐次方程右端全零。 |
| 导数、偏导数、列梯度 | Derivative, Partial Derivative, Column Gradient | 单个参数微调时的局部变化率。固定其余参数求偏导，按参数顺序把它们排成一列。 |
| 秩、自由变量、行最简阶梯形 | Rank, Free Variable, Reduced Row Echelon Form (RREF) | 主元数为秩，非主元列对应自由变量，最简形便于读解。 |
| 线性相关、线性无关、基、维数 | Linear Dependence, Linear Independence, Basis, Dimension | 判断向量是否冗余，独立且张成的向量组是基，基向量数为维数。 |
| 零空间、列空间、行空间 | Null Space, Column Space, Row Space | 分别对应方程的齐次解和列、行向量张成的空间。 |
| 直和、投影、幂等 | Direct Sum, Projection, Idempotence | 直和给出唯一分解，投影取出指定分量。投影一次就已落在目标空间，再投仍是原结果。 |
| 正交投影、斜投影 | Orthogonal Projection, Oblique Projection | 两者可投向同一子空间，残差方向不同。正交投影按垂直方向落下，投影结果离原向量最近。 |
| 齐次方程的解空间、基础解系 | Solution Space, Basis of the Solution Space | 解空间包含全部解，基础解系给出一组能生成全部解的线性无关向量。 |
| 内积、单位向量、投影 | Inner Product, Unit Vector, Projection | 内积刻画方向关系，归一化得到长度 1 的向量，正交投影给出子空间的最近点。 |
| 正交、正交矩阵、酉矩阵、厄米矩阵 | Orthogonality, Orthogonal Matrix, Unitary Matrix, Hermitian Matrix | 实正交矩阵逆等于转置，酉矩阵对应共轭转置，厄米矩阵等于自身共轭转置。 |
| 柯西–施瓦茨不等式、施密特正交化 | Cauchy–Schwarz Inequality, Gram–Schmidt Orthogonalization | 控制内积的绝对值，逐个减投影构造正交基。 |
| 特征值、特征向量、迹、行列式 | Eigenvalue, Eigenvector, Trace, Determinant | 特征方向经变换只缩放，方阵特征值的和为迹、积为行列式。 |
| 相似、对角化、合同 | Similarity, Diagonalization, Congruence | 相似变换换基且保谱，合同变换用于二次型并保惯性。 |
| 二次型、正定、半正定、负定、不定 | Quadratic Form, Positive Definite, Positive Semidefinite, Negative Definite, Indefinite | 看非零方向上二次型的符号，实对称矩阵可用特征值判断。 |
| 矩阵序 | Loewner Order | 以两矩阵之差是否半正定比较大小。 |
| 范数、加权范数、范数等价 | Norm, Weighted Norm, Equivalence of Norms | 度量向量大小，同一有限维空间的范数可用常数倍彼此控制。 |
| 矩阵范数、从属范数、谱范数、谱半径 | Matrix Norm, Induced Norm, Spectral Norm, Spectral Radius | 谱范数是最大奇异值，谱半径是最大特征值模。 |
| 条件数 | Condition Number | 度量矩阵运算对扰动的敏感性。 |
| 梯度、海森矩阵、矩阵求导 | Gradient, Hessian Matrix, Matrix Differentiation | 分别记录一阶、二阶和矩阵变量微分信息。 |
| 最小二乘、残差、正规方程 | Least Squares, Residual, Normal Equations | 使残差平方和最小，最优残差与列空间正交。 |
| QR 分解、LU 分解、上三角矩阵 | QR Factorization, LU Factorization, Upper Triangular Matrix | 以正交加上三角或下三角加上三角分解降低求解难度。 |
| 奇异值分解、奇异值、广义逆 | Singular Value Decomposition (SVD), Singular Value, Moore–Penrose Pseudoinverse | 分解长方阵的输入、输出方向与非负缩放。伪逆对保留的非零奇异值取倒数。 |

## 1 概论

[对应章节](ch01-introduction.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 阈值 | Threshold | 把连续分数变为离散判定时使用的门槛，恰好等于门槛时按题设处理。 |
| 期望 | Expectation | 把每种结果乘上其概率再相加，等概率时才是各结果的简单平均。 |
| 概率分布、相互独立 | Probability Distribution, Mutual Independence | 分布给出各结果集合的概率。独立抽取时，已知前面各次的结果不改变下一次的分布。 |
| 样本、训练数据、特征、属性值、标签 | Sample, Training Data, Feature, Attribute Value, Label | 一条记录由输入属性值构成，监督任务另有真值标签。 |
| 特征空间、标签空间、独热编码、张量 | Feature Space, Label Space, One-hot Encoding, Tensor | 区分输入与输出集合，独热向量只用一个位置表示类别，张量容纳多维数组。 |
| 独立同分布 | Independent and Identically Distributed，i.i.d. | 样本相互独立，且来自同一概率分布。 |
| 训练、拟合、预测、泛化 | Training, Fitting, Prediction, Generalization | 由旧数据选模型，再在新输入上输出并检验表现。 |
| 学习器、目标假设、假设空间 | Learner, Target Hypothesis, Hypothesis Space | 学习器从候选函数集中找近似目标映射。 |
| 分类、回归、聚类 | Classification, Regression, Clustering | 输出分别为预设离散类、连续数值和事后发现的组。 |
| 数据生成、生成模型、判别模型 | Data Generation, Generative Model, Discriminative Model | 生成式描述数据或联合分布，判别式直接给类别条件概率或边界。 |
| 生成对抗网络、变分自编码器、扩散模型 | Generative Adversarial Network (GAN), Variational Autoencoder (VAE), Diffusion Model | 分别借助对抗训练、变分潜变量、逐步去噪生成数据。 |
| 编码器、解码器 | Encoder, Decoder | 前者把输入变成表示，后者由表示重建数据或输出。 |
| 深度学习、大模型、多模态 | Deep Learning, Large Model, Multimodal | 分别指多层表示、大规模参数或训练和跨数据模态建模。 |
| 鸟瞰表示、世界模型、具身智能 | Bird’s-eye View (BEV), World Model, Embodied Intelligence | 从上方统一表示空间，建模世界动态，在环境中感知行动。 |
| 损失函数、代价函数、经验风险、期望风险 | Loss Function, Cost Function, Empirical Risk, Expected Risk | 单样本损失经数据平均得到经验风险，在真实分布下取期望得到期望风险。 |
| 经验风险最小化、结构风险最小化、正则化 | Empirical Risk Minimization (ERM), Structural Risk Minimization (SRM), Regularization | SRM 在拟合之外考量模型复杂度，正则项是常用手段。 |
| 平方损失、铰链损失、指数损失 | Squared Loss, Hinge Loss, Exponential Loss | 分别惩罚残差、间隔不足和带符号得分较小的样本。 |
| 归纳偏置、奥卡姆剃刀 | Inductive Bias, Occam’s Razor | 凭先验偏好在训练等价的假设间取舍，常倾向较简单的模型。 |
| 模型、策略、算法、凸优化 | Model, Strategy, Algorithm, Convex Optimization | 依次明确函数族、选优准则和计算步骤，凸性有利于判断全局最优。 |
| 监督、无监督、半监督、自监督 | Supervised, Unsupervised, Semi-supervised, Self-supervised Learning | 分辨标签是否给定、只给一部分或由输入构造。 |
| 批量学习、在线学习、基于实例、基于模型 | Batch Learning, Online Learning, Instance-based Learning, Model-based Learning | 按数据更新时机和是否保存用于比较的样本两条轴区分。 |
| 数据挖掘、科研第四范式 | Data Mining, Fourth Paradigm | 由数据发现模式，数据密集方法成为科研路径。 |

## 2 模型评估与选择

[对应章节](ch02-model-evaluation.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 训练、验证、测试集 | Training, Validation, Test Set | 用于拟合、选模型和末尾独立评估。 |
| 模型参数、超参数 | Model Parameter, Hyperparameter | 前者从训练优化得到，后者由配置或验证选择。 |
| 最近邻、懒惰学习 | Nearest Neighbor, Lazy Learning | 保留训练参照，到查询时才比较并决策。 |
| 散列、对分、增长函数、中断点、VC 维 | Shatter, Dichotomy, Growth Function, Break Point, Vapnik–Chervonenkis Dimension | 能实现一组点的全部二元标记叫散列，最大可散列点数是 VC 维。 |
| 偏差、方差、噪声、欠拟合、过拟合 | Bias, Variance, Noise, Underfitting, Overfitting | 区分系统偏离、样本变动和不可约误差，对应训练与新数据误差的不同形态。 |
| 学习曲线、验证曲线、早停 | Learning Curve, Validation Curve, Early Stopping | 按样本量或超参数比较表现，早停按验证表现决定更新轮数。 |
| 留出法、分层采样、交叉验证、留一法 | Holdout, Stratified Sampling, Cross-validation, Leave-one-out | 一次切分、保持类别比例、轮流留折和逐点留出的评估方法。 |
| 自助抽样、包外样本、包外估计 | Bootstrap Sampling, Out-of-bag Sample, Out-of-bag Estimate (OOB) | 有放回抽取训练子集，用未被抽中的数据评价。 |
| 混淆矩阵、真正例、假正例、真反例、假反例 | Confusion Matrix, TP, FP, TN, FN | 固定正类后，按预测和真实标签四格计数。 |
| 正确率、错误率、查准率、召回率、特异性 | Accuracy, Error Rate, Precision, Recall (Sensitivity), Specificity | 逐项检查分母是全部、预测正、真实正或真实负。 |
| F 分数、查准率–召回率曲线 | F-score, Precision–Recall Curve (PR Curve) | 调和平均综合 P 和 R，扫阈值得到曲线。 |
| 宏平均、微平均 | Macro-average, Micro-average | 前者先各类得分再平均，后者合并计数后算一次。 |
| ROC、AUC、代价曲线 | Receiver Operating Characteristic, Area Under Curve, Cost Curve | ROC 比较 FPR 与 TPR，AUC 量化排序能力，代价曲线考虑错判后果。 |
| 均方误差、均方根误差、平均绝对误差、决定系数 | Mean Squared Error (MSE), Root Mean Squared Error (RMSE), Mean Absolute Error (MAE), Coefficient of Determination (R²) | 按残差、误差平方或相对均值基准评价回归。 |
| 标准差、标准化 | Standard Deviation, Standardization | 标准差是方差的非负平方根。按训练均值和标准差做标准化时，验证和测试也沿用这一组数。 |
| 统计假设检验、显著性水平 | Hypothesis Test, Significance Level | 在假设和抽样条件下判断差异是否达到拒绝阈值。 |

## 3 线性模型

[对应章节](ch03-linear-models.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 外积 | Outer Product | 一列乘一行得到矩阵。计算类内散度时，对每个中心化向量与自身的外积求和。 |
| 线性模型、线性回归、偏置项 | Linear Model, Linear Regression, Bias Term (Intercept) | 按特征加权再加常数，增广时可在特征尾附 1。 |
| 梯度下降、学习率、牛顿法 | Gradient Descent, Learning Rate, Newton Method | 沿负梯度更新，步长控制变化，牛顿法额外利用二阶曲率。 |
| 岭回归、L1／L2 正则化 | Ridge Regression, L1 / L2 Regularization | 分别以平方参数范数稳定拟合，或以绝对值惩罚鼓励稀疏。 |
| 联系函数、多项式回归、乘积项 | Link Function, Polynomial Regression, Product Term | 变换输出或扩展输入，可以表达原特征空间中的非线性关系。 |
| 判别函数、判决规则、判决面、决策区、超平面、拒识 | Discriminant Function, Decision Rule, Decision Boundary, Decision Region, Hyperplane, Rejection | 先评分再判类，等分条件形成边界，各侧是决策区，可按规则拒绝判类。 |
| 线性可分、凸包、样本规范化 | Linear Separability, Convex Hull, Sample Normalization | 异类凸包分离时可找到线性界，感知器可对负类取反统一约束。 |
| 感知器、阶跃函数、固定增量 | Perceptron, Step Function, Fixed Increment | 符号或阶跃给类别，用错分样本修正权向量。 |
| 几率 | Odds | 正类概率除以负类概率。几率为 4 比 1，正类概率便是五份中的四份。 |
| 残差平方和 | Sum of Squared Errors (SSE) | 固定输入，逐个计算预测与实测之差，平方后相加。梯度问题还要弄清残差的符号约定。 |
| 对数几率、Sigmoid、对数几率回归 | Log-odds, Sigmoid, Logistic Regression | 对数几率为线性函数，经 Sigmoid 转成正类概率。 |
| 自信息、信息熵、交叉熵 | Self-information, Entropy, Cross-entropy | 分别衡量单事件惊异、分布不确定性和用预测分布编码的平均损失。 |
| 二元／多类交叉熵、Softmax、Logit | Binary / Categorical Cross-entropy, Softmax, Logit | 二分类以 Bernoulli 形式写，多类用独热目标和归一化指数概率。 |
| 线性判别分析、Fisher 判据、广义瑞利商 | Linear Discriminant Analysis (LDA), Fisher Criterion, Generalized Rayleigh Quotient | 用类间散度除以类内散度选有监督投影。 |
| 类内、类间、总体散度 | Within-class, Between-class, Total Scatter | 分别度量类内离散、各类中心差异和全体离散。 |
| 拉格朗日函数 | Lagrangian | 把目标和乘子加权的约束合成求驻点的函数。 |

## 4 贝叶斯分类器

[对应章节](ch04-bayesian-classifiers.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 概率密度 | Probability Density | 连续分布的密度在区间上的积分是落在该区间的概率，单点的密度值可以大于 1。 |
| 条件概率 | Conditional Probability | 已给定某事件，就以它为新的范围，在其中计算目标事件的概率。 |
| 先验、似然、类条件概率或密度、证据、后验 | Prior, Likelihood, Class-conditional Probability or Density, Evidence, Posterior | 固定类别看数据的可能性是类条件项，与先验相乘再用证据归一得到后验。 |
| 最小错误率、最大后验、条件风险 | Minimum Error Rate, Maximum a Posteriori (MAP), Conditional Risk | 零一损失下比较后验，任意代价表下对每项动作求后验加权损失。 |
| 似然比检验 | Likelihood-ratio Test | 将两个类条件密度之比与先验和损失决定的阈值比较。 |
| 正态分布、多元高斯、协方差矩阵 | Normal Distribution, Multivariate Gaussian, Covariance Matrix | 均值决定中心，协方差决定方向和尺度，对判别区形状有影响。 |
| 马氏距离、平方马氏距离 | Mahalanobis Distance, Squared Mahalanobis Distance | 用逆协方差加权二次型，马氏距离是其平方根。 |
| 极大似然估计、最大后验估计 | Maximum Likelihood Estimation (MLE), MAP Estimation | 估计模型参数时，MLE 只用似然，MAP 再乘参数的先验。 |
| 朴素贝叶斯、条件独立假设 | Naive Bayes, Conditional Independence Assumption | 在给定类别下将联合似然写成属性条件概率之积。 |
| 伯努利分布、拉普拉斯修正 | Bernoulli Distribution, Laplace Smoothing | 二值随机量用一次成功概率建模，加计数在离散贝叶斯中避免零概率。 |
| 隐变量、完全数据、隐马尔可夫模型 | Latent Variable, Complete Data, Hidden Markov Model (HMM) | 未观测变量与观测量共同组成完全数据，HMM 的状态随序列转移。 |
| 期望最大化、后验责任度、高斯混合模型 | Expectation–Maximization (EM), Posterior Responsibility, Gaussian Mixture Model (GMM) | E 步算隐分量概率，M 步用其作权重更新混合参数。 |

## 5 支持向量机

[对应章节](ch05-support-vector-machines.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 上确界、下确界 | Supremum, Infimum | 分别是最小上界、最大下界。优化中即使取不到最大或最小值也可以讨论它们。 |
| 支持向量机、支持向量、支持面 | Support Vector Machine (SVM), Support Vector, Supporting Hyperplane | 以最大间隔分隔类别，支持向量的约束影响解的位置。 |
| 函数间隔、几何间隔、硬间隔、软间隔 | Functional Margin, Geometric Margin, Hard Margin, Soft Margin | 几何间隔消去参数尺度，硬间隔要求全部满足约束，软间隔允许违约。 |
| 凸二次规划、原始问题、对偶问题 | Convex Quadratic Programming, Primal Problem, Dual Problem | 可在线性约束下直接求权重，也可对拉格朗日乘子求解。 |
| 弱对偶、强对偶、Slater 条件 | Weak Duality, Strong Duality, Slater's Condition | 对最小化原问题，对偶最大值是下界。强对偶时两者最优值相等。这里的 SVM 可用凸性和严格可行点验证该条件。 |
| KKT 条件、互补松弛、盒约束 | Karush–Kuhn–Tucker Conditions (KKT), Complementary Slackness, Box Constraints | 利用乘子与约束的乘积为零判定样本位置，软间隔乘子还有限制区间。 |
| 自由支持向量 | Free Support Vector | 软间隔解中 \(0<\alpha_i<C\) 的样本，松弛为零且函数间隔恰为 1，可以等式回算偏置。 |
| 松弛变量、惩罚参数 C | Slack Variable, Penalty Parameter C | 松弛表示间隔违约量，C 控制违约代价。 |
| 核函数、核技巧、核矩阵 | Kernel Function, Kernel Trick, Kernel Matrix | 用隐式特征空间内积建立对偶与预测，无需直接写高维坐标。 |
| 线性核、多项式核、高斯径向基核、拉普拉斯核 | Linear, Polynomial, Gaussian Radial Basis Function (RBF), Laplacian Kernel | 对照点积、阶数与坐标距离决定的相似性。 |

## 6 决策树

[对应章节](ch06-decision-trees.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 决策树、根节点、内部节点、分支、叶节点 | Decision Tree, Root Node, Internal Node, Branch, Leaf Node | 沿分支条件到预测叶，内部问题组合为一条规则。 |
| 二叉树、多叉树、非参数模型 | Binary Tree, Multiway Tree, Nonparametric Model | 每问分两路或多路，树结构可随数据变化。 |
| 贪心、自顶向下、规则学习 | Greedy, Top-down, Rule Learning | 递归挑当前最佳问题，根至叶的条件相与得到规则。 |
| 纯度、样本熵、条件熵、信息增益 | Purity, Empirical Entropy, Conditional Entropy, Information Gain | 父熵减去按大小加权的子熵，表示一次提问减少的不确定性。 |
| ID3、C4.5、固有值、增益率 | Iterative Dichotomiser 3, C4.5, Intrinsic Value (IV), Gain Ratio | ID3 选最大增益，C4.5 先按增益筛选再除以分支熵。 |
| CART、基尼指数 | Classification and Regression Tree, Gini Index | CART 二分，分类时取两侧加权基尼最小的划分。 |
| 剪枝、前剪枝、后剪枝、代价复杂度损失 | Pruning, Pre-pruning, Post-pruning, Cost-complexity Loss | 前后分别在分裂前和整树长成后做取舍，复杂度项惩罚多余叶子。 |
| 连续属性、缺失值 | Continuous Attribute, Missing Value | 连续值排序取中点试切分，缺失时按已知样本比例修正增益。 |
| 回归树、最小二乘回归树、平方误差和 | Regression Tree, Least-squares Regression Tree, Sum of Squared Errors (SSE) | 叶预测均值，选两支 SSE 之和最小的阈值。 |
| 单变量树、多变量树 | Univariate, Multivariate Decision Tree | 单一坐标测试产生轴平行边界，组合坐标可斜切。 |

## 7 集成学习

[对应章节](ch07-ensemble-learning.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 组合数、二项分布 | Binomial Coefficient, Binomial Distribution | 从多个投票人里选择答对者的位置。相互独立且答对概率相同时，可算恰好答对给定票数的概率。 |
| 集成学习、基学习器、弱学习器 | Ensemble Learning, Base Learner, Weak Learner | 组合多个有一定预测能力的模型，利用各自误差差异。 |
| 同质、异质集成、多专家组合 | Homogeneous, Heterogeneous Ensemble, Multiexpert Combination | 基模型同类或异类，也可让不同专家处理样本区间。 |
| 全局融合、局部选择、多级组合 | Fusion, Selection, Multistage Combination | 同时汇总、按输入选择，或分阶段传递预测。 |
| 提升、自适应提升、重赋权、重采样 | Boosting, Adaptive Boosting (AdaBoost), Re-weighting, Resampling | 顺序训练，依据错分调整样本权重，或按新权重重新抽样。 |
| 提升树、梯度提升树、伪残差 | Boosting Tree, Gradient Boosting Decision Tree (GBDT), Pseudo-residual | 新树拟合当前损失的负梯度，平方损失时就是普通残差。 |
| 轻量梯度提升机 | Light Gradient Boosting Machine (LightGBM) | 课程介绍的高效梯度提升实现之一。 |
| 装袋、欠采样、随机森林 | Bagging, Undersampling, Random Forest (RF) | 装袋并行练自助样本，随机森林在树节点额外抽特征。欠采样减少多数类样本。 |
| 绝对多数、相对多数、加权投票 | Majority, Plurality, Weighted Voting | 比较过半条件、最高票或支持权重总和。 |
| 硬投票、软投票 | Hard Voting, Soft Voting | 前者汇总类别票，后者汇总类概率。 |
| 堆叠、折外预测 | Stacking, Out-of-fold Prediction (OOF) | 用基模型对未训练折的预测生成二级学习数据。 |
| 分歧度、多样性、联立表 | Ambiguity, Diversity, Contingency Table | 考察基模型是否同样犯错，可按各自对错建立四格表。 |
| 不合度量、相关系数、Q 统计量、κ 统计量 | Disagreement Measure, Correlation Coefficient, Q-statistic, Kappa Statistic | 以四格计数比较两个分类器的共同对错及偶然一致性。 |
| 随机子空间、纠错输出编码、负相关学习 | Random Subspace, Error-correcting Output Codes (ECOC), Negative Correlation Learning | 分别通过变化特征、目标编码或训练约束增加差异。 |

## 8 降维与度量学习

[对应章节](ch08-dimensionality-reduction.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 协方差、协方差矩阵 | Covariance, Covariance Matrix | 两个变量各自离均值的偏移相乘后取期望，排成矩阵的对角项就是方差。 |
| 降维、特征选择、特征提取 | Dimensionality Reduction, Feature Selection, Feature Extraction | 选原特征的子集，或将原坐标变换成新表示。 |
| 可分性判据、散度、维数灾难 | Separability Criterion, Divergence, Curse of Dimensionality | 用类别统计差异判断特征，高维数据可能稀疏且难以可靠估计距离。 |
| K-L 变换、自相关矩阵 | Karhunen–Loève Transform, Autocorrelation Matrix | 按本节的约定先对特征二阶矩做特征分解，分清是否中心化。 |
| 主成分分析、主成分、方差贡献率 | Principal Component Analysis (PCA), Principal Component, Explained Variance Ratio | 中心化后选最大特征值方向，贡献率是相应方差占比。 |
| 最近重构准则、线性自编码器 | Minimum Reconstruction Error, Linear Autoencoder | 保留低维表示后尽量恢复原向量，线性平方损失与主子空间相关。 |
| 因子负荷、特征谱 | Factor Loading, Eigenvalue Spectrum | 描述原变量与主成分的联系，可用特征值谱选择保留维度。 |
| 核主成分分析、核中心化 | Kernel PCA (KPCA), Kernel Centering | 在隐式映射空间居中，再对核矩阵求主方向。 |
| 流形、测地距离、等距映射 | Manifold, Geodesic Distance, Isomap | 低维曲面上的距离用邻接图最短路径逼近，再做低维嵌入。 |
| 局部线性嵌入、多维标定 | Locally Linear Embedding (LLE), Multidimensional Scaling (MDS) | LLE 保持局部重构关系，MDS 尽量保存给定距离。 |
| 双中心化、Gram 矩阵、距离度量学习 | Double Centering, Gram Matrix, Distance Metric Learning | 由平方距离恢复居中内积，或由数据学习匹配任务的距离。 |

## 9 聚类

[对应章节](ch09-clustering.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 密度估计、异常检测 | Density Estimation, Anomaly Detection | 估计典型样本聚集处，或识别偏离典型模式的点。 |
| 簇、硬聚类、簇标记 | Cluster, Hard Clustering, Cluster Assignment | 普通硬聚类将样本互斥地放进簇，编号可一致重命名。 |
| 外部指标、内部指标 | External Index, Internal Index | 前者需参考划分，后者用簇内和簇间的距离评价。 |
| 杰卡德系数、福尔克斯–马洛斯指数、兰德指数 | Jaccard Coefficient (JC), Fowlkes–Mallows Index (FMI), Rand Index (RI) | 根据预测、参照两份划分的样本对同簇表计算。 |
| 簇内平均距离、簇直径、簇间最小距离、中心距离 | Average Intracluster Distance, Cluster Diameter, Minimum Intercluster Distance, Centroid Distance | 区分簇内平均、簇内最远、跨簇最近和均值之间的距离。 |
| DB 指数、邓恩指数 | Davies–Bouldin Index (DBI), Dunn Index (DI) | DBI 求各簇最差对手的平均代价，DI 用最小跨簇距离除以最大簇直径。 |
| 距离度量、非负性、同一性、对称性、三角不等式 | Distance Metric, Nonnegativity, Identity of Indiscernibles, Symmetry, Triangle Inequality | 比较距离函数是否为度量的四项条件，这里把三角不等式称直递性。 |
| 闵可夫斯基、曼哈顿、欧氏距离 | Minkowski, Manhattan, Euclidean Distance | 分别用 p 阶范数、绝对值和与平方和开方，亦见第2讲。 |
| 连续、离散、有序、无序 | Continuous, Discrete, Ordinal, Nominal | 可取值的稀密程度与是否有自然次序属于两项性质。 |
| 值差度量、混合属性距离、加权距离 | Value Difference Metric (VDM), MinkovDM, Weighted Distance | 用簇比例差比较无序值，也可与加权数值距离组合。 |
| 相似性度量、非度量距离 | Similarity Measure, Non-metric Distance | 距离越大常越不相似，但合用的距离函数可能违反三角不等式。 |
| 队列 | Queue | 从队尾加入，从队首取出。密度聚类中将已发现而未处理的点按次序保留。 |
| 原型聚类、原型、质心、k 均值 | Prototype-based Clustering, Prototype, Centroid, k-means | 以代表描述簇，k 均值交替找最近质心并更新簇均值。 |
| 局部最优、肘部法 | Local Optimum, Elbow Method | 初始化不同可能收敛于不同解，从误差随簇数变平的位置挑候选。 |
| 理想相似度矩阵、邻近度矩阵 | Ideal Similarity Matrix, Proximity Matrix | 前者由同簇关系构造，后者由样本距离或相似度构造。 |
| 学习向量量化 | Learning Vector Quantization (LVQ) | 由真标签决定最近原型向样本靠拢或离开。 |
| 隐类别、最大后验指派 | Latent Component Label, Maximum a Posteriori Assignment | 混合模型先估计分量概率，再按责任度最大的分量给硬簇。 |
| DBSCAN、ε 邻域、核心对象、边界点、噪声点 | Density-Based Spatial Clustering of Applications with Noise, Epsilon Neighborhood, Core Object, Border Point, Noise Point | 先用 MinPts 筛核心，扩张可吸收边界，剩余点标噪声。 |
| 密度直达、可达、相连 | Directly Density-reachable, Density-reachable, Density-connected | 依次指一步、沿链和有共同可达起点。 |
| 层次聚类、凝聚、分裂、树状图 | Hierarchical Clustering, Agglomerative, Divisive, Dendrogram | 自底向上合并或自顶向下切分，按树高读取多尺度划分。 |
| 单链、全链、组平均、链化效应 | Single Linkage, Complete Linkage, Average Linkage, Chaining Effect | 按最近、最远或平均点距定合并，单链易沿桥点串联。 |
| AGNES、社团发现、GN | Agglomerative Nesting, Community Detection, Girvan–Newman | AGNES 贪心合并近簇，社团发现将节点按连接凝聚，GN 自顶向下分裂图。 |

## 10 强化学习

[对应章节](ch10-reinforcement-learning.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 强化学习、智能体、环境、状态、动作 | Reinforcement Learning (RL), Agent, Environment, State, Action | 智能体按当前所见状态行动，环境更新状态并返回奖赏。 |
| 奖赏、回报、折扣累计奖赏 | Reward, Return, Discounted Return | 单步信号与整条轨迹的累计目标有别，折扣减弱远期信号。 |
| 探索、利用、信用分配 | Exploration, Exploitation, Credit Assignment | 在尝试未知动作和选择已知强动作间取舍，并把延迟奖赏归因到早期动作。 |
| 策略、最优策略、ε-贪心 | Policy, Optimal Policy, Epsilon-greedy | 策略给状态下的动作选择方式，ε-贪心以较小概率探索。 |
| K-摇臂赌博机、置信上界 | K-armed Bandit, Upper Confidence Bound (UCB) | 在无状态转移的重复选择中估计动作平均奖赏，UCB 给不确定动作奖励。 |
| 马尔可夫性、马尔可夫决策过程 | Markov Property, Markov Decision Process (MDP) | 状态概括下一步所需历史，MDP 明确动作、转移与奖赏。 |
| 状态价值、动作价值、Bellman 方程 | State Value, Action Value, Bellman Equation | 把当前奖赏和折扣后续价值联系起来，最优方程还要选最大动作。 |
| 有模型学习、动态规划、策略迭代、价值迭代 | Model-based Learning, Dynamic Programming, Policy Iteration, Value Iteration | 利用已知转移模型做价值递推，交替评估改进或直接迭代最优价值。 |
| 免模型学习、蒙特卡罗、时序差分 | Model-free Learning, Monte Carlo (MC), Temporal Difference (TD) | 用交互样本，MC 等回合回报，TD 用一步后价值估计。 |
| 同策略、异策略、行为策略、目标策略 | On-policy, Off-policy, Behavior Policy, Target Policy | 产生数据和被评估的策略相同或不同。 |
| 重要性采样 | Importance Sampling | 用目标策略与行为策略的概率比调整采样分布。 |
| Sarsa、Q 学习 | State–Action–Reward–State–Action, Q-learning | TD 目标分别用实际下一动作和最大下一动作价值。 |
| 表格值函数、值函数近似 | Tabular Value Function, Value Function Approximation | 逐状态存值或用共享参数在大空间预测价值。 |
| 模仿学习、行为克隆、逆强化学习 | Imitation Learning, Behavior Cloning, Inverse Reinforcement Learning (IRL) | 直接模仿示范动作，或先反推示范背后的奖赏函数。 |
| 完全观测、部分观测 | Fully Observed, Partially Observed | 智能体能直接看到足够状态信息，或只看到不完全的观测。 |
| 价值型、策略型、演员–评论员 | Value-based, Policy-based, Actor–critic | 直接估价值、参数化策略或用二者配合。 |
| 监督微调、基于人类反馈的强化学习、奖励模型 | Supervised Fine-tuning (SFT), Reinforcement Learning from Human Feedback (RLHF), Reward Model | 先用示范拟合，再把人偏好映射为优化信号。 |
| 词元 | Token | 文本分割后的一个单元。逐步生成时，每次选下一个词元就是一次动作。 |
| 有帮助、真实、无害 | Helpfulness, Honesty, Harmlessness | 本节列出的偏好评估取向。 |
| 近端策略优化、广义优势估计、KL 散度 | Proximal Policy Optimization (PPO), Generalized Advantage Estimation (GAE), Kullback–Leibler Divergence | 限制策略步幅，估动作相对基准的增益，度量分布偏离。 |

## 11 神经网络

[对应章节](ch11-neural-networks.md)

| 中文 | 英文或缩写 | 闭卷识别要点 |
| --- | --- | --- |
| 链式法则 | Chain Rule | 沿一条依赖路径连乘各段的局部导数。同一个量经多条路径影响损失时，把贡献相加。 |
| 树突、细胞体、轴突、突触 | Dendrite, Cell Body, Axon, Synapse | 这里用生物神经元的输入、整合、输出及连接作类比。 |
| 人工神经元、连接权重、净输入 | Artificial Neuron, Weight, Net Input | 对输入线性组合并加偏置后，交给激活函数。 |
| 激活函数、Sigmoid、双曲正切 | Activation Function, Logistic Sigmoid, Hyperbolic Tangent (Tanh) | 激活带来非线性，Sigmoid 输出 0 至 1，Tanh 输出 −1 至 1。 |
| 线性整流、漏线性整流、最大输出单元 | Rectified Linear Unit (ReLU), Leaky ReLU, Maxout | 负区输出零或小斜率，Maxout 取多个仿射量的最大值。 |
| 输入层、隐藏层、输出层 | Input Layer, Hidden Layer, Output Layer | 按层传递特征、中间表示与任务输出。 |
| 前馈神经网络、多层感知机 | Feedforward Neural Network, Multilayer Perceptron (MLP) | 信息沿层前传，非线性隐藏层扩展表示能力。 |
| 异或 | Exclusive OR (XOR) | 两个二值输入不相同时输出 1。单个仿射阈值单元不能分开正方形两条对角线上的两组点。 |
| 赫布学习、Delta 规则 | Hebbian Learning, Delta Rule | 前者按共同活动修改权重，后者按预测误差及梯度修正。 |
| 反向传播、误差信号 | Backpropagation (BP), Error Signal | 利用输出误差沿网络逆向传递，得到各层梯度。 |
| 计算图、自动微分 | Computation Graph, Automatic Differentiation | 表达运算依赖并复用局部导数计算完整梯度。 |
| 批量、随机、小批量梯度下降 | Batch, Stochastic (SGD), Mini-batch Gradient Descent | 每次用全数据、单个样本或样本批估计梯度。 |
| 批大小、迭代、训练轮 | Batch Size, Iteration, Epoch | 每次更新的样本量、一步参数更新、遍历一轮训练集。 |
| 梯度消失、梯度爆炸 | Vanishing Gradient, Exploding Gradient | 连乘导致前层梯度过小或过大。 |
| 梯度裁剪、归一化、权重初始化 | Gradient Clipping, Normalization, Weight Initialization | 分别约束大梯度、调整数据或激活尺度、选择初始参数。 |
| 动量、指数加权平均、RMSProp、Adam | Momentum, Exponentially Weighted Average, RMSProp, Adaptive Moment Estimation | 利用历史梯度平滑方向，或按一阶与二阶矩调整步长。 |
| 随机失活、标签平滑、权重衰减 | Dropout, Label Smoothing, Weight Decay | 训练时随机屏蔽单元、减弱硬目标或抑制过大权重。 |
