# 计算机网络

浏览器刚显示出这段话，下面的图却还没出现。可能是浏览器还没请求图片，也可能是图片已经传了一半，某一段数据尚未到达。要分清是哪种情况，得知道页面怎样找对象，传输层怎样排字节，路由器和交换机怎样把数据送过来。第一次学可以从[第 1 章的封装过程](ch01-introduction.md#net01-hello)开始，先把这一路连起来。

<div class="chapter-meta">9 章 10 页｜建议学习 50 h｜118 道例题｜149 道自测</div>
- [考前速查](cheatsheet.md) · 默写公式、重画时序和对照易混协议
- [术语表](glossary.md) · 按章查含义、英文和缩写
- [历年真题分析](exam-analysis.md) · 看已核对的期末卷、闭卷子样本与逐题归类口径
- [100 分闭卷模拟卷](mock-exam.md) · 做完后展开详解和评分点

## 学习路线

```mermaid
flowchart TB
    START["第 1 章：分层、封装和性能"] --> LINK["第 2–4 章：比特、帧与局域网"]
    LINK --> IP["第 5 章：跨网络寻址、选路与转发"]
    IP --> TRANS["第 6 章：将数据交给进程，可靠地发送"]
    TRANS --> APP["第 7 章：名字、网页、邮件与文件"]
    APP --> SAFE["第 8 章：认证、加密、攻防识别"]
    IP --> MODERN["第 9 章：物联网、SDN 和新体系"]
    SAFE --> MODERN
```

## 先跟着一张图片走一遍

假定你在学校用笔记本访问一个远端网站，页面中有一张尚未缓存的插图。这里先按普通 HTTP、TCP 和 IPv4 讨论。每走一步，只追问一件事。

1. **网页和图片要分开取吗？** 浏览器读到 HTML 里的引用后，才知道要请求哪个图片对象。若它来自另一个域名，先看[谁能回答这个名字](ch07-application-layer.md#net07-zone)，再看[为什么实际送图的可能是另一个站点](ch07-application-layer.md#net07-cdn)。
2. **远端服务器不在教学楼里，电脑第一帧交给谁？** 先用掩码判断目的地是否在本地。去外网就先交给网关。[沿无线连线找接收者](ch04-mac.md#net04-sta)，再对照[两个局域网之间的 MAC 和 IP](ch05-network-layer.md#net05-arp)。
3. **排队或丢失发生在哪里？** [在路由器上分清四种时延](ch01-introduction.md#net01-queue)，再看[空闲出口为什么也可能拿不到包](ch05b-routing-ipv6.md#net05b-hol)。如果某一跳使用可靠链路协议，可以[选一帧让它丢失，比较两种恢复过程](ch03-data-link-layer.md#net03-retries)。
4. **图的数据已经抵达一部分，浏览器能读多少？** [把 TCP 接收缓存里的字节排回原位](ch06-transport-layer.md#tcp-window-scale)。先到的后半段可能暂时交不出去。前一个步骤的链路确认只管一跳，TCP 的确认由通信端点处理，两套编号也不同。

读到后面再给这个情景换一个条件。把静态插图改成视频，便要看[吞吐量波动和播放器的选择](ch09-modern-networks.md#net09-abr)。把传输方式改成 HTTPS，还要追问[服务器的证书能证明什么](ch08-network-security.md#net08-cert)。

## 章节与建议学时

学时包含阅读、复算和自测。重要度参考 12 份确证来源的期末卷及其分值，题次以原题号去重。同一章的不同知识点可能在同一题中出现，知识点题次不直接求和相加。

| 章 | 建议学时 | 重要度 | 已核对的期末卷题次 | 学完能做什么 |
|---|---:|---|---:|---|
| [1 引言](ch01-introduction.md) | 4 h | ★★★☆☆ | 36 | 判定层次和服务，计算发送、传播与流水时延 |
| [2 物理层](ch02-physical-layer.md) | 5 h | ★★★☆☆ | 29 | 换算误码与信噪比，判断波特率、编码和复用 |
| [3 数据链路层](ch03-data-link-layer.md) | 6 h | ★★★☆☆ | 25 | 画成帧、CRC、停等、回退 N 帧和选择重传 |
| [4 MAC 子层](ch04-mac.md) | 7 h | ★★★★★ | 70 | 算以太网最短帧长，跟踪交换表、VLAN 与无线介质访问 |
| [5 网络层（上）](ch05-network-layer.md) | 5.5 h | ★★★★★ | 125（全章） | 按表做 Dijkstra、距离向量、子网划分和 IPv4 分片 |
| [5 网络层（下）](ch05b-routing-ipv6.md) | 3.5 h | ★★★★★ | 同上 | 区分 RIP、OSPF、BGP，并追踪 IPv6 与 MPLS 转发 |
| [6 传输层](ch06-transport-layer.md) | 7 h | ★★★★☆ | 42 | 按字节填 Seq、Ack，算 TCP 计时、接收窗口和拥塞窗口 |
| [7 应用层](ch07-application-layer.md) | 6 h | ★★★★☆ | 40 | 画 DNS、HTTP、邮件与 FTP 的消息时序 |
| [8 网络安全](ch08-network-security.md) | 3 h | ★★☆☆☆ | 5 | 判定需要的安全属性，读懂签名、证书和安全通道 |
| [9 新型网络与技术](ch09-modern-networks.md) | 3 h | ★☆☆☆☆ | 0 | 用表追踪 NDN、SDN 等新技术，选择网络测量方法 |
| 合计 | 50 h | | | |

## 图里哪一步容易卡住

第一次读一张图时，可以先遮住下面的讲解，用手指沿着线找到下一个位置，再核对预测。表里的两列各给一道读图任务，适合学完一章后脱离答案试一遍。

| 章 | 找出图里标的对象 | 改一个条件再判断 |
| --- | --- | --- |
| 1 | [三户人家在哪里共用光纤](ch01-introduction.md#net01-pon) | [多经过一台交换机，哪些首部会跟着走](ch01-introduction.md#net01-hello) |
| 2 | [一根网线里哪两根导线成对](ch02-physical-layer.md#net02-pairs) | [星座图从 4 点变成 16 点，每个码元多带几位](ch02-physical-layer.md#net02-qam) |
| 3 | [少读一个长度会从哪儿开始错位](ch03-data-link-layer.md#net03-byte-count) | [切换丢失的帧，逐步比较 GBN 和 SR](ch03-data-link-layer.md#net03-retries) |
| 4 | [网桥丢弃的究竟是哪个副本](ch04-mac.md#net04-bridge) | [两组用户改用同一根干道，广播范围怎么定](ch04-mac.md#net04-trunk) |
| 5 上 | [三台路由器之间藏着几个子网](ch05-network-layer.md#net05-subnets) | [一个系拆成两个实验室，哪些地址要留出来](ch05-network-layer.md#net05-campus) |
| 5 下 | [区分区域边界和自治系统边界](ch05b-routing-ipv6.md#net05b-areas) | [中途只认 IPv6，要给哪个包再加一层头](ch05b-routing-ipv6.md#net05b-tunnel) |
| 6 | [同一个 80 端口如何认出三条连接](ch06-transport-layer.md#net06-demux) | [一条路径先送完，应用能否先拿到这部分](ch06-transport-layer.md#net06-paths) |
| 7 | [发件人关机后，信还可能停在哪里](ch07-application-layer.md#net07-mail) | [起播晚一点，哪几个分组能赶上播放](ch07-application-layer.md#net07-play) |
| 8 | [椭圆曲线上的交点为什么还要取反](ch08-network-security.md#net08-ec) | [收到带签名的加密邮件，第一步用谁的密钥](ch08-network-security.md#net08-mail) |
| 9 | [网络控制器和交换机各做什么](ch09-modern-networks.md#net09-sdn) | [第二个请求晚一点到，查哪张表](ch09-modern-networks.md#net09-ndn) |

手边有 A 班课件时，可以从[课件原图索引](sources.md#original-figures)按页码回到讲解。读英文教材时，可按[教材图号、印刷页和 PDF 页](sources.md#textbook-figures)查找。

## 怎样使用本笔记

1. 打开章首导航，先看前置知识。边读定义边想“谁处理哪个对象”和“处理后交给谁”。
2. 例题先读题面，自己写下一步表格，最后再点开“解答”。时延题标明 bit、B、s、ms，查表题保留命中依据。
3. 合上笔记做全章自测。把错步记到 [考前速查](cheatsheet.md) 的相应小节。题解在每道题内，交卷思路用完整句写清协议的适用条件。
4. 章节学完后再用 [模拟卷](mock-exam.md) 一次完成闭卷练习，对照评分点补齐中间过程。遇到较早年份的卷子，用 [超纲题表](exam-analysis.md) 核对范围。

## 范围和题型

学习与模拟按闭卷练习组织。有关版本、考试信息和原材料标记的解释集中列在下方资料索引。

历史样本出现选择、判断、填空、计算、简答和综合应用。四份卷首明确标注闭卷的期末卷中，简答和综合应用合计平均 50.75 分。简答练比较条件与因果，综合题练把地址、帧、路由表和传输时序放在一个流程里解释。具体题型与分值以实际考试安排为准。

[本课程参考资料与页码索引](sources.md)
