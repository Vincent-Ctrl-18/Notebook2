# Cache 动手实验

同样一串请求，只改相联度就可能改变命中次数。先猜 0x00 和 0x08 会不会互相挤掉，再按「下一次访问」核对。地址用十进制或 <code>0x</code> 十六进制，以逗号或空格分开。

<form class="cache-lab" data-cache-lab>
  <div class="cache-lab-inputs">
    <label>数据容量（B）
      <select name="capacity"><option value="8">8</option><option value="16">16</option><option value="32">32</option><option value="64">64</option></select>
    </label>
    <label>块长（B）
      <select name="block"><option value="2">2</option><option value="4" selected>4</option><option value="8">8</option><option value="16">16</option></select>
    </label>
    <label>每组路数
      <select name="ways"><option value="1">1（直接映射）</option><option value="2">2</option><option value="4">4</option></select>
    </label>
  </div>
  <label for="cache-lab-addresses">访问地址</label>
  <input id="cache-lab-addresses" name="addresses" value="0x00, 0x08, 0x00, 0x08, 0x04" spellcheck="false" maxlength="400" required>
  <div class="cache-lab-actions">
    <button class="md-button md-button--primary" type="submit">开始新一轮</button>
    <button class="md-button" type="button" data-cache-prev disabled>上一次访问</button>
    <button class="md-button" type="button" data-cache-next disabled>下一次访问</button>
  </div>
  <p role="status" data-cache-status>模型按组内最近最久未用（LRU）替换，只模拟读取。</p>
  <div class="cache-lab-trace" data-cache-trace></div>
</form>

## 两轮对比

1. 先用默认的 8 B、4 B 块和一路开始。前四次访问的两个块一直争同一个组，第五次使用另一个组。五次都缺失。
2. 保持地址和容量，改成两路再开始。两个块可以同时留在组内，第三、第四次命中。最后请求新块，组内最久没用的块 0 被换出。
3. 「组内块」按从旧到新显示。尝试把第五个地址改为 0x02，看看它是否需要新块，以及块内偏移是否会改变命中。

想复算每个字段，回到[存储层次](ch05-memory-hierarchy.md)。
