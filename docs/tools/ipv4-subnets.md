# IPv4 子网与 CIDR 计算器

用点分十进制输入 IPv4 地址，斜线后写前缀长度。逐步查阅掩码运算、地址分块和路由匹配的结果。

## 网络号、广播和可用地址

<form class="admonition note" data-ipv4-tool="subnet">
  <p><label>地址和前缀 <input name="cidr" value="172.16.2.160/26" size="24" spellcheck="false" style="max-width: 100%; border: 1px solid currentColor"></label></p>
  <p><button type="submit" class="md-button md-button--primary">计算地址范围</button></p>
  <p role="status"></p>
  <div class="ipv4-results"></div>
</form>

## 等长子网划分

<form class="admonition note" data-ipv4-tool="split">
  <p><label>父网段 <input name="cidr" value="202.114.96.0/19" size="24" spellcheck="false" style="max-width: 100%; border: 1px solid currentColor"></label></p>
  <p><label>新前缀长度 <input name="prefix" value="24" size="4" inputmode="numeric" style="border: 1px solid currentColor"></label>
    <label>起始编号 <input name="start" value="1" size="12" inputmode="numeric" style="border: 1px solid currentColor"></label></p>
  <p><button type="submit" class="md-button md-button--primary">划分等长子网</button></p>
  <p role="status"></p>
  <div class="ipv4-results"></div>
</form>

## 按主机数分配变长子网

<form class="admonition note" data-ipv4-tool="vlsm">
  <p><label>父网段 <input name="cidr" value="206.0.68.0/22" size="24" spellcheck="false" style="max-width: 100%; border: 1px solid currentColor"></label></p>
  <p><label>主机需求（以逗号分隔） <input name="hosts" value="400, 200, 100, 100" size="24" style="max-width: 100%; border: 1px solid currentColor"></label></p>
  <p><button type="submit" class="md-button md-button--primary">分配子网</button></p>
  <p role="status"></p>
  <div class="ipv4-results"></div>
</form>

## 路由聚合

聚合同一下一跳的前缀。每行可填一个 CIDR，也可用短横线连接范围的起止地址。

<form class="admonition note" data-ipv4-tool="aggregate">
  <p><label for="ipv4-prefixes">待聚合的前缀或区间</label><br>
    <textarea id="ipv4-prefixes" name="prefixes" rows="3" cols="40" spellcheck="false" style="max-width: 100%; border: 1px solid currentColor">202.114.96.0 - 202.114.127.255</textarea></p>
  <p><button type="submit" class="md-button md-button--primary">聚合前缀</button></p>
  <p role="status"></p>
  <div class="ipv4-results"></div>
</form>

## 最长前缀匹配

每行先写前缀，再写下一跳或出接口，中间用空格分开。默认路由写为 <code>0.0.0.0/0</code>。

<form class="admonition note" data-ipv4-tool="lookup">
  <p><label>目的地址 <input name="destination" value="200.23.24.170" size="22" spellcheck="false" style="border: 1px solid currentColor"></label></p>
  <p><label for="ipv4-routes">转发表</label><br>
    <textarea id="ipv4-routes" name="routes" rows="5" cols="40" spellcheck="false" style="max-width: 100%; border: 1px solid currentColor">200.23.16.0/21 0
200.23.24.0/24 1
200.23.24.0/21 2
0.0.0.0/0 3</textarea></p>
  <p><button type="submit" class="md-button md-button--primary">逐项匹配</button></p>
  <p role="status"></p>
  <div class="ipv4-results"></div>
</form>

[回到网络层的 IPv4 地址与转发例题](../networks/ch05-network-layer.md)

<script src="../assets/tools/ipv4-subnets.js" defer></script>
