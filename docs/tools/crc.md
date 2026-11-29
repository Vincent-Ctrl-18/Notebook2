# CRC 模 2 除法计算器

生成时把数据右补零，校验时直接输入完整码字。每一行从高位开始处理一个窗口，显示异或或跳过后的结果。

<form id="crc-form" class="admonition note">
  <p>
    <label for="crc-mode">操作</label>
    <select id="crc-mode" name="mode" style="border: 1px solid currentColor">
      <option value="encode">生成发送码字</option>
      <option value="verify">校验接收码字</option>
    </select>
  </p>
  <p>
    <label for="crc-input">原始数据或完整码字</label>
    <input id="crc-input" name="input" value="1010001101" size="28" spellcheck="false" style="max-width: 100%; border: 1px solid currentColor">
  </p>
  <p>
    <label for="crc-generator">生成式</label>
    <input id="crc-generator" name="generator" value="110101" placeholder="1011 或 x^3+x+1" size="23" spellcheck="false" style="max-width: 100%; border: 1px solid currentColor">
  </p>
  <p><button type="submit" class="md-button md-button--primary">计算</button></p>
  <p id="crc-status" role="status"></p>
</form>

<div id="crc-output" class="steps" style="overflow-x: auto"></div>

[回到数据链路层的 CRC 例题](../networks/ch03-data-link-layer.md)

<script src="../assets/tools/crc.js" defer></script>
