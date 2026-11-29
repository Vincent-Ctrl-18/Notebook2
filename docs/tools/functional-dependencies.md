# 属性闭包、候选码与最小函数依赖集

输入关系的属性全集和函数依赖，选择要计算的项目。默认数据来自第 6 章例题 6.8。

<section aria-label="函数依赖计算">
  <form id="fd-form">
    <p>
      <label for="fd-operation"><strong>计算项目</strong></label><br>
      <select id="fd-operation" class="md-input">
        <option value="closure">属性闭包</option>
        <option value="keys">全部候选码</option>
        <option value="cover">最小函数依赖集</option>
      </select>
    </p>
    <p>
      <label for="fd-universe"><strong>属性全集 U</strong></label><br>
      <input id="fd-universe" class="md-input" type="text" value="ABCDEI" aria-describedby="fd-universe-help" required spellcheck="false">
      <br><small id="fd-universe-help">单个大写字母可连写，如 ABCDEI。多字符名称用空格或逗号分隔，如 学号, 课程号, 成绩。仅有一个多字母大写名称时可写成 {ID}。</small>
    </p>
    <p>
      <label for="fd-rules"><strong>函数依赖 F</strong></label><br>
      <textarea id="fd-rules" class="md-input" rows="5" cols="40" style="max-width: 100%;" aria-describedby="fd-rules-help" spellcheck="false">A → D
E → C
CD → I
AB → E
BI → E</textarea>
      <br><small id="fd-rules-help">一行一条，也可用分号分隔。箭头可用 → 或 -&gt;。空依赖集留空，空属性集写 ∅。</small>
    </p>
    <p>
      <label for="fd-seed"><strong>闭包种子 X</strong></label><br>
      <input id="fd-seed" class="md-input" type="text" value="AE" aria-describedby="fd-seed-help" spellcheck="false">
      <br><small id="fd-seed-help">只在计算属性闭包时使用。留空按 ∅ 计算。</small>
    </p>
    <button type="submit" class="md-button md-button--primary">计算</button>
  </form>
  <p id="fd-error" role="alert"></p>
  <strong id="fd-status" role="status"></strong>
  <div id="fd-output" class="steps"></div>
</section>

<script src="../assets/tools/functional-dependencies.js" defer></script>

闭包表每行采用一条能增加属性的依赖。候选码先分 L、R、LR、NLR 类，再由小到大试选种子。含已有候选码的超集直接跳过。最小集依次拆右部、缩左部、查整条冗余。依赖检查顺序可影响最后得到的等价最小集。[第6章 关系数据理论](../databases/ch06-relational-design-theory.md)
