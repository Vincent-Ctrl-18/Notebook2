# 决策树划分计算器

输入**一个候选划分**的频数，每行是「分支 标签 频数」，用空格或逗号隔开。同一分支、同一标签的多行会合并。频数可以是非负小数，方便练加权样本。默认是第 6 讲购物样本按年龄划分。

<form class="notebook-tool" id="tree-split-form">
  <label for="tree-split-rows">分支、类别与频数</label>
  <textarea id="tree-split-rows" rows="7" required spellcheck="false">青年 买 128
青年 不买 256
中年 买 256
老年 买 257
老年 不买 127</textarea>
  <button class="md-button md-button--primary" type="submit">计算划分指标</button>
  <p id="tree-split-status" role="status"></p>
  <div id="tree-split-results"></div>
</form>
<script src="../assets/tools/tree-split.js" defer></script>

结果先列父节点和各分支的类别频数、权重、熵和基尼，再把子节点加权求和。信息增益是父熵减子熵，增益率再除以分支大小的熵。CART 做二叉划分时，把某个属性值记为一个分支，其余值合并到另一个分支，比较加权基尼。

[返回决策树正文](../ml/ch06-decision-trees.md)
