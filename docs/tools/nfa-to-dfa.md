# NFA → DFA 子集构造

默认数据来自 [第3章例题 3.5](../compilers/ch03-finite-automata.md)。状态和字母用空格或逗号分隔。每行输入一组转移，如 `A ε → B C`，表示从 A 经空弧到 B 或 C。无对应转移时，省略该行。

<section id="nfa-to-dfa">
  <form>
    <p><label>状态集 <input name="states" value="S A B C D Z" required></label></p>
    <p><label>字母表 <input name="alphabet" value="a b"></label></p>
    <p><label>初态 <input name="starts" value="S" required></label>
       <label>终态 <input name="finals" value="Z"></label></p>
    <p><label>转移<br><textarea name="transitions" rows="8" cols="35">S ε → A
A ε → B C
C ε → A
A a → D
D a → A
C a → C
C b → C
B b → Z</textarea></label></p>
    <button class="md-button md-button--primary" type="submit">构造 DFA</button>
  </form>
  <p data-summary role="status"></p>
  <div class="steps" data-result></div>
</section>
<script src="../assets/tools/nfa-to-dfa.js" defer></script>
