# FIRST、FOLLOW 与 LL(1) 分析表

默认文法来自 [第5章例题 5.6、5.9](../compilers/ch05-top-down-parsing.md)。每行写一个左部，候选用 `|` 分隔，`ε` 表示空串。左部声明非终结符，开始符号留空时取第一个左部。输入前先按第 5 章的步骤删除从开始符号无法到达的产生式。可写 `T′` 或 `T'`。右部的相邻终结符用空格分开，例如 `a b` 表示两个终结符，`ab` 表示一个。

<section id="ll1">
  <form>
    <p><label>开始符号 <input name="start" value="E"></label></p>
    <p><label>文法<br><textarea name="grammar" rows="6" cols="36" required>E → T E′
E′ → + T E′ | ε
T → F T′
T′ → * F T′ | ε
F → ( E ) | i</textarea></label></p>
    <p><label><input name="trace" type="checkbox" checked> 分析输入串</label>
       <label>输入串 <input name="word" value="i*i"></label></p>
    <button class="md-button md-button--primary" type="submit">计算分析表</button>
  </form>
  <p>输入串可用空格明确分词。末尾 <code>#</code> 可省略。留空时分析空串。</p>
  <p data-summary role="status"></p>
  <div class="steps" data-result></div>
</section>
<script src="../assets/tools/ll1.js" defer></script>
