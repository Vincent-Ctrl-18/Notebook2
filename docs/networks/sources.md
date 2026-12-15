---
search:
  exclude: true
---

# 计算机网络参考资料

课程范围按计算机网络 A 班 PPT 3.2 文件夹内的九份 PDF 核对。第 1–7 章的文件版本为 3.2，第 8、9 章在同一文件夹中标为 2.1。课件 p. 从封面开始数 PDF 物理页。第 1 章 p.7 解释红字与右下角范围标记，p.6 写有机考的课程安排。练习按闭卷准备，[真题统计](exam-analysis.md)另行说明样本和归类办法。

## 教材插图对照 { #textbook-figures }

采用 James F. Kurose 与 Keith W. Ross 的 *Computer Networking: A Top-Down Approach* 第 8 版。教材从应用层向下讲，章号与本课件不同。下表按本课程的先后排列，左列直接跳到讲解。每条都列出书上印的页码和本地英文 PDF 的物理页，便于按手边版本查找。

| 课程与读图问题 | 教材图号 | 印刷页 | PDF 页 |
| --- | --- | ---: | ---: |
| [第 1 章 · 光纤到户与分光器](ch01-introduction.md#net01-pon) | 1.7 | 16 | 44 |
| [第 5 章上 · 优先级调度的到达与服务顺序](ch05-network-layer.md#net05-priority) | 4.14 | 327 | 355 |
| [第 5 章上 · 路由器和子网的边界](ch05-network-layer.md#net05-subnets) | 4.20 | 337 | 365 |
| [第 5 章下 · 输入队列发生队头阻塞](ch05b-routing-ipv6.md#net05b-hol) | 4.8 | 321 | 349 |
| [第 6 章 · 按 TCP 四元组分用](ch06-transport-layer.md#net06-demux) | 3.5 | 193 | 221 |
| [第 6 章 · 实测 RTT 和平滑估计](ch06-transport-layer.md#net06-samples) | 3.32 | 238 | 266 |
| [第 6 章 · 两个 TCP 连接与带宽均分](ch06-transport-layer.md#net06-aimd) | 3.57 | 278 | 306 |
| [第 7 章 · 客户服务器与对等架构](ch07-application-layer.md#net07-roles) | 2.2 | 85 | 113 |
| [第 7 章 · 邮件待发送队列和用户邮箱](ch07-application-layer.md#net07-mail) | 2.14 | 117 | 145 |
| [第 7 章 · 播放器获取清单和视频分段](ch07-application-layer.md#net07-dash) | 2.26 | 150 | 178 |
| [第 7 章 · 通过 DNS 选择内容服务器](ch07-application-layer.md#net07-cdn) | 2.25 | 148 | 176 |
| [第 8 章 · 认证机构签发公钥证书](ch08-network-security.md#net08-cert) | 8.14 | 634 | 662 |
| [第 8 章 · 把签名与加密用于同一封信](ch08-network-security.md#net08-mail) | 8.21 | 642 | 670 |

课堂原图的具体 PDF 页码写在各图下。第 7 章的域与区、FTP 连接图还沿用课件所注的谢希仁《计算机网络》来源。教材配图后的拓展阅读帮助理解同一原理，练习仍采用本课程的记号、参数和算法步骤。

## 课件原图与读图步骤 { #original-figures }

按 A 班课件的章号和 PDF 页序查图。括号内是从封面数起的页码。点图名可以回到原图和读图步骤，第 5 章上下两篇沿用同一个文件的页码。

| 章 | 课件里的图（PDF 页） |
| --- | --- |
| 1 | [胖树的三层交换机](ch01-introduction.md#net01-fat-tree)（25） · [SDU、PDU 与封装](ch01-introduction.md#net01-envelope)（73） · [hello 的逐跳首部](ch01-introduction.md#net01-hello)（87） · [路由器排队](ch01-introduction.md#net01-queue)（97） |
| 2 | [双绞线屏蔽层](ch02-physical-layer.md#net02-pairs)（16） · [电波的多条路径](ch02-physical-layer.md#net02-paths)（32） · [谐波与方波](ch02-physical-layer.md#net02-spectrum)（60） · [PCM 的三个步骤](ch02-physical-layer.md#net02-pcm)（75） · [星座图与比特数](ch02-physical-layer.md#net02-qam)（91） · [固定时隙](ch02-physical-layer.md#net02-slots)（121） · [FDM 与 OFDM](ch02-physical-layer.md#net02-ofdm)（131） |
| 3 | [字节计数出错](ch03-data-link-layer.md#net03-byte-count)（16） · [数据丢失与确认丢失](ch03-data-link-layer.md#net03-stop-wait)（73） · [REJ 触发的重传](ch03-data-link-layer.md#net03-hdlc)（123） · [PPPoE 封装](ch03-data-link-layer.md#net03-pppoe)（155） |
| 4 | [预约位图](ch04-mac.md#net04-reservation)（41） · [网卡与主机](ch04-mac.md#net04-adapter)（68） · [服务集间的转发](ch04-mac.md#net04-sta)（124） · [OFDMA 分配频率](ch04-mac.md#net04-ru)（142） · [蓝牙微微网](ch04-mac.md#net04-bluetooth)（153） · [集线器与网桥](ch04-mac.md#net04-bridge)（179） · [VLAN 干道](ch04-mac.md#net04-trunk)（225） |
| 5 上 | [广播分组复制](ch05-network-layer.md#net05-broadcast)（60） · [负载与吞吐量](ch05-network-layer.md#net05-load)（79） · [校园子网划分](ch05-network-layer.md#net05-campus)（129） · [跨网段的 ARP](ch05-network-layer.md#net05-arp)（145） · [NAPT 端口转换](ch05-network-layer.md#net05-napt)（148） |
| 5 下 | [OSPF 与骨干区域](ch05b-routing-ipv6.md#net05b-areas)（166） · [MPLS 标签](ch05b-routing-ipv6.md#net05b-label)（191） · [隧道封装](ch05b-routing-ipv6.md#net05b-tunnel)（215） · [VLAN 间路由](ch05b-routing-ipv6.md#net05b-vlan)（240） · [移动后的分组交付](ch05b-routing-ipv6.md#net05b-mobile)（261） |
| 6 | [TCP 字节流](ch06-transport-layer.md#net06-stream)（89） · [关闭连接的状态](ch06-transport-layer.md#net06-close)（143） · [带宽时延积与排队](ch06-transport-layer.md#net06-bdp)（170） · [多路径乱序与交付](ch06-transport-layer.md#net06-paths)（203） |
| 7 | [DNS 的域与区](ch07-application-layer.md#net07-zone)（34） · [Web 缓存](ch07-application-layer.md#net07-cache)（126） · [播放缓冲](ch07-application-layer.md#net07-play)（144） · [FTP 的两条连接](ch07-application-layer.md#net07-ftp)（178） |
| 8 | [Feistel 的子密钥顺序](ch08-network-security.md#net08-feistel)（47） · [椭圆曲线加法](ch08-network-security.md#net08-ec)（78） · [BB84 测量基](ch08-network-security.md#net08-bb84)（193） · [物联网分层](ch08-network-security.md#net08-iot)（197） |
| 9 | [射频标签与传感器](ch09-modern-networks.md#net09-tags)（12） · [TSN 实时设备](ch09-modern-networks.md#net09-tsn)（24） · [SDN 三层架构](ch09-modern-networks.md#net09-sdn)（47） · [B4 数据中心互联](ch09-modern-networks.md#net09-b4)（55） · [视频码率调整](ch09-modern-networks.md#net09-abr)（62） · [图神经网络与性能预测](ch09-modern-networks.md#net09-predict)（74） · [四种对等网络](ch09-modern-networks.md#net09-peers)（83） |

## 第1章 引言 { #ch01-introduction }

[返回本章](ch01-introduction.md) · 课件：<code>ch1_引言_v3.2.pdf</code>（共 123 页）

- <span id="ch01-introduction-r1">[1]</span> 1.1 网络的概念 · 📄 课件 ch1 p.11–15
- <span id="ch01-introduction-r2">[2]</span> 1.2 网络分类 · 📄 课件 ch1 p.16–48
- <span id="ch01-introduction-r3">[3]</span> 1.3 网络实例 · 📄 课件 ch1 p.49–58
- <span id="ch01-introduction-r4">[4]</span> 1.4 协议与分层结构 · 📄 课件 ch1 p.59–75
- <span id="ch01-introduction-r5">[5]</span> 1.5 参考模型 · 📄 课件 ch1 p.76–93
- <span id="ch01-introduction-r6">[6]</span> 1.6 计算机网络度量单位 · 📄 课件 ch1 p.94–101
- <span id="ch01-introduction-r7">[7]</span> 1.7 标准化组织 · 📄 课件 ch1 p.102–111
- <span id="ch01-introduction-r8">[8]</span> 1.8 互联网发展史与启示 · 📄 课件 ch1 p.112–123

原正文逐项定位：p.9、p.31，5、p.29、p.46、p.50、p.58、p.61、p.62、p.70、p.72–74、p.73、p.67、p.84、p.87、p.88–93、p.97、p.99、p.107、p.109、p.113–115、p.118、p.121、p.11–12、p.61–62、p.75、82、86–87、p.104、106、109、p.1、p.6、p.3–4、p.66、71、p.96–97、p.4。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.67。** 找到发送端第四层的 $H_t$ 和接收端第四层的 $H_t$。左边加进去的头一直包在下一层的头里面，右边向上走到第四层才取掉它。用手指沿左右两条竖向箭头各走一遍。

</details>


## 第2章 物理层 { #ch02-physical-layer }

[返回本章](ch02-physical-layer.md) · 课件：<code>ch2_物理层_v3.2.pdf</code>（共 132 页）

- <span id="ch02-physical-layer-r1">[1]</span> 2.1 物理层基本概念 · 📄 课件 ch2 p.3–12
- <span id="ch02-physical-layer-r2">[2]</span> 2.2 传输介质 · 📄 课件 ch2 p.13–44
- <span id="ch02-physical-layer-r3">[3]</span> 2.3 数据通信基础 · 📄 课件 ch2 p.45–97
- <span id="ch02-physical-layer-r4">[4]</span> 2.4 无线与卫星通信 · 📄 课件 ch2 p.98–108
- <span id="ch02-physical-layer-r5">[5]</span> 2.5 多路复用技术 · 📄 课件 ch2 p.109–132

原正文逐项定位：p.2、p.17、p.26、p.39、p.44、p.30、p.54、p.50、p.56、p.59、p.57、p.58、p.60、p.61、p.63、p.64、p.66、p.72、p.75、p.81、p.82、p.85、p.83、p.87、p.90、p.94、p.96、p.97、p.62、90、94–95、p.101、p.103、p.104、p.105–107、p.108、p.112、p.119、p.120、p.121、p.122、p.123、p.124、p.126、p.127、p.129、p.131、p.5–9、p.14–25、40–44、p.49–54、73–75、88–91、p.62、90、94、p.63–64、p.70–72、p.74–75、p.80–82、p.84–85、p.86–87、p.92–96、p.111–112、p.113–115、121–122、p.125–129、p.123、130–132、p.1、p.3、p.5。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.75。** PDF 的第 75 页页脚印着 81。沿第一条绿色竖虚线看，PAM 的样本值是 2.6，下方 PCM 脉冲落在 2.5。原样本离 2.5 的距离是 0.1，离 3.5 是 0.9，所以选 2.5。第二个样本 4.3 超出最高级 3.5，按题面码表把前两个量化等级读成 `10`、`11`，连接为 `1011`。

资料可能为曼彻斯特的跳变方向分配相反的 0、1。本课用 p.81 的低→高为 0。题干若另外指定方向，按题干作图。

**码型和单位。** p.85 的 B8ZS 英文误写为“9-Zero”，实际按 8 个零替换。p.83 另有 B6ZS 的六零示意。p.94 的码元速率单位写为“Bd/s”，码元每秒的单位应记为 Bd。

</details>

**以太网线路编码。** 课件 ch2 p.86–87 介绍分组编码及 MLT-3，ch4 p.78 与 p.81 给出介质和码型。ch4 p.81 将 1000BASE-T 的介质写为“两对 UTP”，该物理层实际在四对双绞线上同时使用 4D-PAM5。[ITU-T G.8262/Y.1362 的以太网接口表](https://www.itu.int/rec/dologin_pub.asp?id=T-REC-G.8262-201811-S%21%21PDF-E&lang=e&type=items#page=33)列出各物理层码型，[UBC 千兆以太网讲义 p.4](https://people.ece.ubc.ca/~edc/3525.jan2017/lectures/lec12.pdf#page=4)按 IEEE 802.3 第 40 条说明四对线如何共同编码。[Cisco 100BASE-TX/FX 接口资料](https://www.cisco.com/c/en/us/td/docs/interfaces_modules/port_adapters/install_upgrade/ethernet/pa-2fe_tx-fx_install_config/pa_2fetx/3474ovr.html)给出 100BASE-TX 的 4B/5B、扰码和 MLT-3，以及 100BASE-FX 的 NRZI。


## 第3章 数据链路层 { #ch03-data-link-layer }

[返回本章](ch03-data-link-layer.md) · 课件：<code>ch3_数据链路层_v3.2.pdf</code>（共 162 页）

- <span id="ch03-data-link-layer-r1">[1]</span> 3.1 数据链路层的设计问题 · 📄 课件 ch3 p.4–29
- <span id="ch03-data-link-layer-r2">[2]</span> 3.2 差错检测和纠正 · 📄 课件 ch3 p.31–59
- <span id="ch03-data-link-layer-r3">[3]</span> 3.3 基本的数据链路层协议 · 📄 课件 ch3 p.61–77
- <span id="ch03-data-link-layer-r4">[4]</span> 3.4 滑动窗口协议 · 📄 课件 ch3 p.79–108
- <span id="ch03-data-link-layer-r5">[5]</span> 3.5 数据链路协议实例 · 📄 课件 ch3 p.110–161

原正文逐项定位：p.2、p.162、p.15、p.19、p.23、p.27、p.38、p.39、p.41、p.42、p.44–50、p.46、p.50、p.53、p.53–59、p.57、p.58–59、p.64–65、p.66–68、p.69–73、p.72、p.73、p.75、p.74、p.76–77、p.82–83、p.84–85、p.92–93、p.88–90、p.94–96、p.100–102、p.104–108、p.106–108、p.89、p.101、p.93、p.101、p.97、p.104–105、p.114–117、p.119、p.120、p.122、p.123、p.129、p.132、p.134、p.141、p.156、p.157–161、p.2、p.1、4、p.1、p.3。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.75。** 图上沿着 A 的时间线找两次 `DATA` 发送的起点，这两个点之间是分母 $t_T$。例题 3.7 从第一次开始发算起，1 ms 时送完数据，271 ms 时末比特到 B，541 ms 时确认回 A。把 541 ms 整段涂出来，只有开头 1 ms 在发数据，所以分子是 1 ms。

p.46 两幅编号格给出了每一位，按 $15\to1$ 读发送格是 `101100101011001`。图中央箭头上的串与编号格不一致，按编号格、校验结果和本题注明的位序书写。多位错误可能产生恰似单比特错误的综合症，纠正结论依赖单错前提。

</details>

**PPP 的透明成帧。** [RFC 1661](https://www.rfc-editor.org/rfc/rfc1661.html)给出 PPP 协议组成与链路阶段。[RFC 1662 §4、§5](https://www.rfc-editor.org/rfc/rfc1662.html#section-4)区分以字节和以比特为单位的成帧。异步链路和按字节同步的链路采用字节填充，按比特同步的链路采用比特填充。

**PPPoE 的报文代码与封装。** 课件 p.156 将 PADO 与 PADT 都列在 `0x07` 行。[RFC 2516 §5.2、§5.5、§6](https://www.rfc-editor.org/rfc/rfc2516.html#section-5)给出 PADO 为 `0x07`，PADT 为 `0xA7`。PPP 会话报文使用 `0x8864`，PADT 使用发现阶段的以太类型 `0x8863`。会话报文的 PPP 载荷从协议字段开始，以太网负责外层成帧。


## 第4章 介质访问子层 { #ch04-mac }

[返回本章](ch04-mac.md) · 课件：<code>ch4_MAC子层_v3.2.pdf</code>（共 226 页）

- <span id="ch04-mac-r1">[1]</span> 4.1 信道分配问题 · 📄 课件 ch4 p.3–13
- <span id="ch04-mac-r2">[2]</span> 4.2 多路访问协议 · 📄 课件 ch4 p.15–47
- <span id="ch04-mac-r3">[3]</span> 4.3 以太网 · 📄 课件 ch4 p.49–91
- <span id="ch04-mac-r4">[4]</span> 4.4 无线局域网 · 📄 课件 ch4 p.93–150
- <span id="ch04-mac-r5">[5]</span> 4.5 蓝牙与 DOCSIS · 📄 课件 ch4 p.152–166
- <span id="ch04-mac-r6">[6]</span> 4.6 数据链路层交换 · 📄 课件 ch4 p.168–226

原正文逐项定位：p.12、p.21、p.22、p.39、p.33、36、p.61、p.64、p.73、p.72、p.81、p.94、p.109、p.113、p.114、p.123、p.120、p.124、p.128、p.136、p.162、p.171、p.173、179、p.173、p.179、p.203、p.202、p.201、p.204、p.206、p.208、p.209–210、p.225、p.3–4、p.2–4、p.5。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.61。** 从上图左端 A 的 \(t=0\) 开始，沿红线追到 B 在 \(t=\tau\) 侦测冲突的位置。另沿棕线，从 B 在 \(t=\tau-\delta\) 开始发追到 A 在 \(t=2\tau-\delta\) 检测到冲突。图中的 \(\delta\) 表示 B 比 A 的信号抵达早了多久开始发，越接近 0，A 越接近等满两个单程才知道撞了。式子左边 \(L_{\min}/R\) 是 A 持续发送的时间，把它设到至少 \(2\tau\) 才覆盖最迟的检测时刻。

**读课件 p.173、179。** p.173 蓝色地址表的 `MAC_A → 1` 来自收到 A 的源地址，当前目的 B 的端口仍未知。对照本题第 3 行和 p.179 的 B→A，先把 B↦1 记入表，再查已有的 A↦1，发现进来的端口与查出的端口同为 1，于是端口 2 收不到网桥转发的这帧。

快速以太网以 100BASE-T4 的 8B6T 或 100BASE-TX/FX 的 4B/5B 等编码在相应介质上送信号，100BASE-TX 还用 MLT-3。千兆的 SX/LX/CX 可用 8B/10B，1000BASE-T 使用 4D-PAM5。IEEE 802.3z 对应千兆光纤及短程铜介质方案，千兆双绞线 1000BASE-T 对应 802.3ab。课件 p.81 以 802.3ab 为标题项举出多个千兆介质，记忆时将各介质与版本分开。设备协商到半双工对全双工的配置不一致时，双方的碰撞与帧错误现象会变得异常。

**勘误 · p.120、123。** p.120 把 QoS 控制画为 4 字节，常规 QoS 控制字段为 2 字节，其他控制字段另计。p.123 表中 `To DS=From DS=1` 的地址 3 和地址 4 对调，应依次为 DA、SA。可对照 IEEE Std 802.11-2007 §7.1 与表 7-7，以及 Linux 帧解析函数 `ieee80211_get_DA`、`ieee80211_get_SA`。

**比较约定 · p.198、202。** p.202 用本地端口 ID 简化等开销的根端口比较。根据 p.198 的 BPDU 字段，完整比较在本地端口 ID 之前还依次检查发送桥 ID 和发送端口 ID。参见 Cisco《Configuring Spanning Tree Protocol》的选根端口部分。

**术语区分 · p.208。** 课件 Disabled 行给出的“普通帧可通”对应仅关闭 STP、接口仍工作的配置。端口自身禁用或未起用时不会转发。阻塞角色应读作既非指定端口也非根端口，和 p.205、207 的判定一致。

</details>


## 第5章 网络层（上） { #ch05-network-layer }

[返回本章](ch05-network-layer.md) · 课件：<code>ch5_网络层_v3.2.pdf</code>（共 261 页，本篇 p.1–157）

- <span id="ch05-network-layer-r1">[1]</span> 5.1 网络层服务 · 📄 课件 ch5 p.5–26
- <span id="ch05-network-layer-r2">[2]</span> 5.2 路由算法 · 📄 课件 ch5 p.28–77
- <span id="ch05-network-layer-r3">[3]</span> 5.3 网络层流量管理 · 📄 课件 ch5 p.79–94
- <span id="ch05-network-layer-r4">[4]</span> 5.4 服务质量 · 📄 课件 ch5 p.96–101
- <span id="ch05-network-layer-r5">[5]</span> 5.5 软件定义网络 · 📄 课件 ch5 p.103–113
- <span id="ch05-network-layer-r6">[6]</span> 5.6 Internet 网际协议 · 📄 课件 ch5 p.115–157

原正文逐项定位：p.2、p.27、p.12、18、p.25、p.32、46、p.46、p.31、p.32、p.34–36、p.33、p.37–40、p.40、p.59、p.65、p.88、p.90、p.89、p.109、p.110、p.119、p.146、p.126、p.129、p.130、p.132、p.136–137、p.142、p.145、p.148、p.157、p.131、p.3、p.4。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.119。** 看第二片左端，上方原数据的字节号是 1400，第二片下方标出的偏移是 \(1400/8=175\)。从字段还原位置时，先将 175 乘回 8，再用数据长度 1400 推出最后一字节 \(1400+1400-1=2799\)。重切第一片时，1c 虽结束于 1399，原数据还到 3799，所以它的 MF 和 1a、1b 一样写 1。

**交付条件 · p.136–138。** 课件举了 DHCP 应答单播到客户端 MAC 的情况。是否先发给中继取决于 `giaddr`。直达客户端时，再依据客户端当前地址与广播标志决定单播或广播。详见 [RFC 2131 §4.1](https://www.rfc-editor.org/rfc/rfc2131.html#section-4.1)。

</details>


## 第5章 网络层（下） { #ch05b-routing-ipv6 }

[返回本章](ch05b-routing-ipv6.md) · 课件：<code>ch5_网络层_v3.2.pdf</code>（共 261 页，本篇 p.158–261）

- <span id="ch05b-routing-ipv6-r1">[1]</span> 5.7 Internet 路由协议 · 📄 课件 ch5 p.159–196
- <span id="ch05b-routing-ipv6-r2">[2]</span> 5.8 路由器工作原理 · 📄 课件 ch5 p.198–204
- <span id="ch05b-routing-ipv6-r3">[3]</span> 5.9 IPv6 技术 · 📄 课件 ch5 p.206–233
- <span id="ch05b-routing-ipv6-r4">[4]</span> 5.10 三层交换与 VPN · 📄 课件 ch5 p.235–258
- <span id="ch05b-routing-ipv6-r5">[5]</span> 5.11 移动 IP 网络 · 📄 课件 ch5 p.260–261

原正文逐项定位：p.2、p.3、p.161、p.167、p.164、p.171、p.34、p.173、p.174、p.179–181、p.188、p.185、p.191、p.192、p.200、p.207–209、p.207、p.209、p.212、p.211、p.217、p.227–231、p.230、p.253、p.261、p.1、p.218、p.4。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.164。** 从第 5 支 DD 回复往下看。右边 B 的请求清单已经处理完，先进入 Full。左边 A 还缺一条，沿第 6 支 LSR 箭头发出请求，第 7 支 LSU 才带回完整内容。A 收到最后一条后也进入 Full，再沿第 8 支箭头用 LSAck 确认。区分「摘要里看出了差异」和「完整记录已经写进本地库」，就知道 DD 之后为什么还有三类报文。

**读课件 p.207–209。** p.207 图最上方一横行是 \(4+8+20=32\) bit，第二横行是 \(16+8+8=32\) bit，再加两个 128 bit 的地址，一共 \(320/8=40\) B。第二横行左侧的「有效载荷长度」数的是这 40 B 之后的全部内容，因此扩展头的 8 B 和上层的 1252 B 都要计入。和 MTU 比较时再把 40 B 加回来。p.209 指出中途路由器遇到这类超长包时，由源端按路径限制调整，途中不分片。

</details>


## 第6章 传输层 { #ch06-transport-layer }

[返回本章](ch06-transport-layer.md) · 课件：<code>ch6_传输层_v3.2.pdf</code>（共 217 页）

- <span id="ch06-transport-layer-r1">[1]</span> 6.1 传输服务 · 📄 课件 ch6 p.4–40
- <span id="ch06-transport-layer-r2">[2]</span> 6.2 传输协议的要素 · 📄 课件 ch6 p.42–65
- <span id="ch06-transport-layer-r3">[3]</span> 6.3 传输层拥塞控制 · 📄 课件 ch6 p.67–78
- <span id="ch06-transport-layer-r4">[4]</span> 6.4 无连接传输 UDP · 📄 课件 ch6 p.80–86
- <span id="ch06-transport-layer-r5">[5]</span> 6.5 面向连接的传输 TCP · 📄 课件 ch6 p.88–145
- <span id="ch06-transport-layer-r6">[6]</span> 6.6 TCP 拥塞控制 · 📄 课件 ch6 p.147–160
- <span id="ch06-transport-layer-r7">[7]</span> 6.7 拥塞控制的发展 · 📄 课件 ch6 p.162–194
- <span id="ch06-transport-layer-r8">[8]</span> 6.8 传输层协议的发展 · 📄 课件 ch6 p.196–216

原正文逐项定位：p.2、p.217、p.3、p.11–12、p.13、p.53–56、p.70、p.83、p.85、p.84–85、ch6 p.94、p.95、ch6 p.95、p.106、p.108、p.116、ch6 p.116、p.110–111、p.126、p.133、p.141、ch6 p.138、p.139、ch6 p.142、p.143、p.142、p.144–145、p.155、p.154、p.158、p.159、p.165–166、p.176、p.168–169、p.175–176、p.184、p.199–204、p.204、p.211、p.216、p.210、p.54、p.2、p.4–5。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 ch6 p.94 的字节格。** 从上方 TCP A 红框最左一格开始数，它就是第 1 个字节，走 $L-1$ 格才到本段末尾。再往右走一格，对应下方 TCP B 红框右边的浅绿色格。B 回包时把这格的编号填入确认号。

**对照课件 ch6 p.95 右侧中间的回显箭头。** 箭头从 Host B 指向 Host A，`Seq=79` 标的是 B 发出的 `C`，`Ack=43` 报的是 B 在反方向等 A 的 43 号字节。同一个回包可以一边发送本端数据，一边确认对端数据。

课件示意用标记 ACK 的比例 $F$ 解释拥塞程度，公式末项印成了 $\alpha F$。以课件记号写加权平均为 $\alpha_{\rm new}=(1-g)\alpha_{\rm old}+gF$，其中 $g$ 是新观测的权重。正式统计量是反馈中新确认字节的 ECN 标记比例。[RFC 8257 §3.3](https://www.rfc-editor.org/rfc/rfc8257.html#section-3.3)

**量纲 · p.168–169。** 课件用“拥塞窗口大于 BtlBw”描述排队，将数据量和速率放在同一比较中。应把在途量和 BDP 比较，或把发送速率和 `BtlBw` 比较。

</details>


### 协议标准索引 { #ch06-protocol-standards }

- **6.1 Socket。** 课件 p.11–12 用 `LISTEN` 表示被动等待，p.28–37 给出 Socket 调用。`listen` 将套接字设为监听状态，`accept` 取出一条待接收的连接并返回新的已连接描述符，原套接字可继续监听。[`accept(2)` 接口说明](https://man7.org/linux/man-pages/man2/accept.2.html)
- **6.4 IPv4 的 UDP 校验和。** 若计算结果为全零则在线路上发送全一，报头写全零表示省略校验和。[RFC 768](https://www.rfc-editor.org/rfc/rfc768.html)
- **6.5 TCP 的窗口缩放与默认 MSS。** SYN 和 SYN+ACK 的窗口字段以原值解读，比例因子只用于协商后的普通段。未收到对端 MSS 选项时，默认发送 MSS 在 IPv4 取 536 B，在 IPv6 取 1220 B。实际段长度还受路径可用大小等条件限制。[RFC 7323 §2](https://www.rfc-editor.org/rfc/rfc7323.html#section-2)、[RFC 9293 §3.7.1](https://www.rfc-editor.org/rfc/rfc9293.html#section-3.7.1)
- **6.5 重复 ACK 与重传计时。** 经典重复 ACK 判据包括仍有在途数据、ACK 无载荷、SYN 和 FIN 未置位、确认号等于已收到的最大确认号且通告窗口相同。计算重传超时时，标准先用旧的平滑 RTT 更新偏差，再更新平滑 RTT。重传造成确认归属不明确时，Karn 算法舍弃这个 RTT 样本。[RFC 5681 §2](https://www.rfc-editor.org/rfc/rfc5681.html#section-2)、[RFC 6298 §2–3](https://www.rfc-editor.org/rfc/rfc6298.html#section-2)
- **6.6 整轮题的窗口与门限。** 课件 p.152–155 给出 $ssthresh=cwnd/2$，没有规定奇数 MSS 折半后取整。课件状态图的转移条件写作 $cwnd>ssthresh$，正文整轮例题约定轮首达到门限即线性增长。标准允许 $cwnd=ssthresh$ 时用慢启动或拥塞避免。在某段首次重传超时或触发经典快速重传时，标准以在途而未确认的数据量 $\mathrm{FlightSize}$ 设定新门限的上限 $\max(\mathrm{FlightSize}/2,2\,\mathrm{SMSS})$，其中 $\mathrm{SMSS}$ 是发送端最大段大小。计时器多次超时导致同一段再次重传时，沿用已经调整的门限。[RFC 5681 §3.1–3.2](https://www.rfc-editor.org/rfc/rfc5681.html#section-3.1)
- **6.7 CUBIC。** 三次曲线以减窗前的窗口为转折位置，接近该位置时增长平缓，越过后重新加快。[RFC 9438 §3.1](https://www.rfc-editor.org/rfc/rfc9438.html#section-3.1)
- **6.7 DCCP。** 发起方可用 ACK 或捎带数据的 DATAACK 确认 RESPONSE。服务端可以用 CLOSEREQ 通知客户端发起关闭，CLOSE 由对端用 RESET 确认。[RFC 4340 §8.1、§8.3](https://www.rfc-editor.org/rfc/rfc4340.html#section-8.1)
- **6.8 QUIC。** 标准分别维护 Initial、Handshake 和 Application Data 包号空间，包号在各自空间内递增且不重复。长首部与短首部的字段和适用包类型分别定义。[RFC 9000 §12.3](https://www.rfc-editor.org/rfc/rfc9000.html#section-12.3)、[RFC 9000 §17](https://www.rfc-editor.org/rfc/rfc9000.html#section-17)

## 第7章 应用层 { #ch07-application-layer }

[返回本章](ch07-application-layer.md) · 课件：<code>ch7_应用层_v3.2.pdf</code>（共 197 页）

- <span id="ch07-application-layer-r1">[1]</span> 7.1 应用层概述 · 📄 课件 ch7 p.4–20
- <span id="ch07-application-layer-r2">[2]</span> 7.2 域名系统 · 📄 课件 ch7 p.21–52
- <span id="ch07-application-layer-r3">[3]</span> 7.3 电子邮件 · 📄 课件 ch7 p.53–84
- <span id="ch07-application-layer-r4">[4]</span> 7.4 WWW · 📄 课件 ch7 p.85–136
- <span id="ch07-application-layer-r5">[5]</span> 7.5 流式音频和视频（自学） · 📄 课件 ch7 p.137–154
- <span id="ch07-application-layer-r6">[6]</span> 7.6 内容分发（自学） · 📄 课件 ch7 p.155–171
- <span id="ch07-application-layer-r7">[7]</span> 7.7 其他应用层协议 · 📄 课件 ch7 p.172–197

原正文逐项定位：p.2、p.2–3、p.17、p.19–20、p.30、p.31、p.34、p.44、p.45–46、p.45、p.46、p.47、p.52、p.61–62、p.65、p.66–68、p.72、p.76–78、p.82、p.88、p.101、103、p.103、p.106、p.112、p.121、p.100、p.126–127、p.127、p.129、p.131、p.142、p.166–168、p.171、p.169、p.180、p.184、p.189、191、p.196、p.4–20、p.32–43、p.46、50–52、p.47–49、p.60–74、84、p.60、75–83、p.99–103、p.104–110、128–135、p.111–119、p.125–127、p.149、151–168、p.177–180、p.181–184、p.189–197、p.173–175、p.3、p.4、p.5。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.45–46。** 对比两页的第 ③ 支箭头。p.45 里根服务器收到请求后向 `dns.com` 继续问，最终在第 ⑦ 步把地址交回本地服务器。p.46 里根服务器在第 ③ 步就回本地，这次回的是 `dns.com` 的转介，第 ④ 步由本地服务器自己去问 `dns.com`。沿箭头认出下一次查询是谁发的，就能区分两种过程。

**勘误 · p.47。** “常用的资源类型”表将邮件交换记录代码误印为 `MXMX`。应为 `MX`（Mail Exchanger）。

**邮件协议 · p.73–82。** 推送、拉取的区分以发起者为准。SMTP 的角色见 [RFC 5321 §2.1](https://www.rfc-editor.org/rfc/rfc5321.html#section-2.1)，客户端提交与服务器间中继的区分见 [RFC 6409 §3.1](https://www.rfc-editor.org/rfc/rfc6409.html#section-3.1)。取件与文件夹访问分别参见 [RFC 1939 §3–6](https://www.rfc-editor.org/rfc/rfc1939.html#section-3) 和 [RFC 9051 §6](https://www.rfc-editor.org/rfc/rfc9051.html#section-6)。

**读课件 p.127。** 找到图下方机构网中的「本地 Web 缓存代理」，以及它与公网之间标为 15 Mb/s 的接入链路。按每秒 15 次请求算，平均 6 次在机构内命中，另外 9 次要过这条接入链路。用对象大小乘，后者是 9 Mb/s。算平均延迟时，两组都要花本地的 0.01 s，而公网的 2 s 只给未命中的 60%，故 \(0.01+0.6\times2=1.21\) s。

**BitTorrent · p.169–171。** p.170 讲选择罕见分片及按上传贡献互惠。通信消息、分片校验和经典上传调度的示例见 [BEP 3](https://www.bittorrent.org/beps/bep_0003.html)。

</details>


## 第8章 网络安全 { #ch08-network-security }

[返回本章](ch08-network-security.md) · 课件：<code>ch8_网络安全_v2.1.pdf</code>（共 219 页）

- <span id="ch08-network-security-r1">[1]</span> 8.1 网络安全基础 · 📄 课件 ch8 p.3–7
- <span id="ch08-network-security-r2">[2]</span> 8.2 网络攻击与威胁 · 📄 课件 ch8 p.8–41
- <span id="ch08-network-security-r3">[3]</span> 8.3 安全机制与手段 · 📄 课件 ch8 p.42–105
- <span id="ch08-network-security-r4">[4]</span> 8.4 电子邮件安全 · 📄 课件 ch8 p.106–114
- <span id="ch08-network-security-r5">[5]</span> 8.5 Web 安全 · 📄 课件 ch8 p.115–121
- <span id="ch08-network-security-r6">[6]</span> 8.6 通信安全 · 📄 课件 ch8 p.122–160
- <span id="ch08-network-security-r7">[7]</span> 8.7 系统与运行安全 · 📄 课件 ch8 p.161–187
- <span id="ch08-network-security-r8">[8]</span> 8.8 安全技术前沿与未来发展 · 📄 课件 ch8 p.188–219

原正文逐项定位：p.1、p.2、p.5、p.6、p.11、p.19、p.24–25、p.31、p.32、p.33、p.34、p.36–38、p.45、p.52–53、p.56、p.57–59、p.58、p.60、p.61、p.65、p.66、p.69、p.68、70–75、p.80、p.81、p.85、p.83、p.84、p.88、p.93、p.96、p.90、p.91–92、p.99、p.100、p.98、100、p.98、p.102–103、p.104–105、p.107–109、p.108、p.109、p.111–112、p.113–114、p.116、p.126、137、p.124、p.125、p.127–132、p.128、p.129、p.132、p.133、p.134、p.135、p.136、p.138、p.142、p.143、p.144、p.148、p.149、p.150、p.151、p.152、p.153、160、p.154–159、p.157、p.164、p.165、p.166–169、p.170、p.175、p.176、p.177、p.179、p.182–183、p.180、p.181、p.186、p.187、p.191、p.193、p.196、p.197–198、p.199、p.200–205、p.206–207、p.208–210、p.211、p.212、p.213、p.214、p.188、p.217、p.218–219、p.1–2、p.13、p.15、p.3。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.98、100。** p.98 右侧证书框中的「公钥」属于证书主体，底部签名由签发机构用自己的私钥生成。核验证书时，用可信签发机构的公钥检查签名，再核对证书中的名称和用途。p.100 下半部分展示的是取得公钥后的另一项检查。用对端公钥保护本次新产生的挑战值，只有能用对应私钥取出该值的对端，才能在应答中带回它。收到应答的一方把带回的值与自己刚发出的值逐一核对。

**邮件安全的历史算法 · p.107–114。** PGP 示例用 SHA-1、MD5、RSA、DSS、IDEA、3DES、AES、DH 等区分不同算法角色。S/MIME 示例包含 SHA-1、MD5、DSS、DH、RSA、3DES、RC2/40、AES。按协议角色理解这些例子。

**IPsec · p.138–144。** p.138 列出 IKE 的历史组件和算法示例，包括 Oakley、SKEME、ISAKMP、DES/3DES、MD5。p.140 将转发路径上的所有路由器都写作 IPsec 部署节点，按标准应由安全关联的端点执行 IPsec，中间路由器按外部 IP 首部转发。p.144 展示启用保密性及完整性的 ESP 隧道。端点与模式的部署约束见 [RFC 4301 §4.1](https://www.rfc-editor.org/rfc/rfc4301.html#section-4.1)。AH 布局和可变字段处理见 [RFC 4302 §3.1、§3.3.3](https://www.rfc-editor.org/rfc/rfc4302.html#section-3.1)，ESP 格式和服务组合见 [RFC 4303 §2、§3.1](https://www.rfc-editor.org/rfc/rfc4303.html#section-2)。

**勘误 · p.152。** WPA3 条目标题将对等实体同时认证的缩写误印为 `SEA`。应为 `SAE`（Simultaneous Authentication of Equals），与同页交互图的标记一致。

**物联网历史数据 · p.199。** 本页的连接数及市场规模图记录了当时的预测。两图的基期、目标年份和统计对象不同。

**现场风险评估案例 · p.218–219。** 两页“常规系统现场风险评估工作拆解”图用于展示步骤和分工，图中的工期属于案例条件。

</details>


## 第9章 新型网络与技术 { #ch09-modern-networks }

[返回本章](ch09-modern-networks.md) · 课件：<code>ch9_新型网络与技术_v2.1.pdf</code>（共 120 页）

- <span id="ch09-modern-networks-r1">[1]</span> 9.1 物联网 · 📄 课件 ch9 p.2–15
- <span id="ch09-modern-networks-r2">[2]</span> 9.2 工业互联网 · 📄 课件 ch9 p.16–26
- <span id="ch09-modern-networks-r3">[3]</span> 9.3 命名数据网络 NDN · 📄 课件 ch9 p.27–39
- <span id="ch09-modern-networks-r4">[4]</span> 9.4 软件定义网络 SDN · 📄 课件 ch9 p.40–56
- <span id="ch09-modern-networks-r5">[5]</span> 9.5 网络与机器学习 · 📄 课件 ch9 p.57–77
- <span id="ch09-modern-networks-r6">[6]</span> 9.6 区块链与区块链网络 · 📄 课件 ch9 p.78–90
- <span id="ch09-modern-networks-r7">[7]</span> 9.7 网络测量新技术 · 📄 课件 ch9 p.91–120

原正文逐项定位：p.41、p.58、p.3–5、p.14、p.20、p.21、p.22、p.26、p.31、p.34、p.36、p.39、p.46–48、p.49、p.51、p.52、p.53、p.54、p.55、p.56、p.59、p.57–60、p.65–71、p.66、p.67、p.68、p.69–71、p.76、p.77、p.80、p.81、p.82、p.83、p.85、p.89、p.86–87、p.88、p.86、p.87、p.90、p.92、p.93、p.94–95、p.96–109、p.101、p.97、p.99、p.109、p.105、p.110–112、p.113–120、p.116、p.117–118、p.117、p.118、p.108。

<details class="archived-source" markdown="block">
<summary>原参考资料的图表定位与差异</summary>

**读课件 p.51。** 取 h5→h4 这一个包，先在 S3 的表里将源 `10.3.0.5` 对上 `10.3.*.*`、目的 `10.2.0.4` 对上 `10.2.*.*`，走 S3 的 3 号口。沿拓扑上的这条线来到 S1 的 1 号口，S1 才能命中带 `ingress port 1` 的规则。再沿 S1 的 4 号口到 S2 的 2 号口，最后以完整目的地址命中 h4 那一行的 `forward(4)`。

**案例与版本 · p.16–26、54–56、92–95、113–120。** 工业互联网架构视图引用工业互联网产业联盟（Alliance of Industrial Internet，AII）的《工业互联网体系架构（版本 2.0）》。Floodlight、Mininet 和 OVS 的系统环境与版本对应课件实验。IPv6 地址数、百兆宽带接入比及顶级域名用量图是历史统计。Handle 部分所列“9+1”根节点、中国前缀 86、543 台服务器、33 个一级前缀和 154 个二级前缀属于当时的架构说明和观测样本。以太坊 NodeFinder 测量引用 IMC 2018。对照 p.117–118 的网络规模或活跃度数据时需先确认所用样本和时间区间。

</details>

## 速查与术语的资料定位

- cheatsheet：p.46、66–71、94–100。
- cheatsheet：p.99。
- cheatsheet：p.62、70–96、109–132。
- cheatsheet：p.17–24、39–50、69–108、125–161。
- cheatsheet：p.92–93、p.88–90。
- cheatsheet：p.20–25、31–39、58–75、93–150、168–226。
- cheatsheet：p.28–77、115–157、p.159–261。
- cheatsheet：p.80–145、147–194。
- cheatsheet：p.21–52、53–84、85–136、172–197。
- cheatsheet：p.42–114、122–160、174–187。
- cheatsheet：p.2–26、34–36、46–56、57–77、78–120。
