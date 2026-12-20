# 计算机网络术语表

按章节找术语，也可在站点搜索中直接输入英文缩写。遇到同一个缩写有几种含义，先看题目讨论的是哪一层或哪类协议。

| 易混缩写 | 按语境辨认 |
| --- | --- |
| MAC | [第4章](ch04-mac.md) 的介质访问控制 ／ [第8章](ch08-network-security.md) 的消息认证码 |
| FEC | [第3章](ch03-data-link-layer.md) 的前向纠错 ／ [第5章下](ch05b-routing-ipv6.md) 的转发等价类 |
| LSP | [第5章上](ch05-network-layer.md) 的链路状态分组 ／ [第5章下](ch05b-routing-ipv6.md) 的标签交换路径 |
| BER | [第2章](ch02-physical-layer.md) 的误比特率 ／ [第7章](ch07-application-layer.md) 的基本编码规则 |
| STP | [第2章](ch02-physical-layer.md) 的屏蔽双绞线 ／ [第4章](ch04-mac.md) 的生成树协议 |
| ACL | [第4章](ch04-mac.md) 蓝牙的异步无连接链路 ／ [第8章](ch08-network-security.md) 的访问控制列表 |
| TTL | [第5章上](ch05-network-layer.md) IP 的逐跳限制 ／ [第7章](ch07-application-layer.md) DNS 记录的缓存存活时间 |
| AS | [第5章](ch05-network-layer.md) 的自治系统 ／ [第8章](ch08-network-security.md) 无线接入中的认证服务器 |
| SID | [第5章下](ch05b-routing-ipv6.md) 的段标识符 ／ [第7章](ch07-application-layer.md) Web 的会话标识 |
| FTP | [第2章](ch02-physical-layer.md#net02-pairs) 金属箔屏蔽双绞线的标记 ／ [第7章](ch07-application-layer.md#net07-ftp) 文件传输协议 |
| ABR | [第5章下](ch05b-routing-ipv6.md#net05b-areas) OSPF 区域边界路由器 ／ [第9章](ch09-modern-networks.md#net09-abr) 自适应码率 |
| HOL | [第5章下](ch05b-routing-ipv6.md#net05b-hol) 输入队首挡住后续分组 ／ [第6章](ch06-transport-layer.md#tcp-window-scale) 字节流缺口挡住按序交付 |

## 1 引言

[读本节对应的章节](ch01-introduction.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 计算机网络 | Computer Network | 由互联节点和通信链路组成。协议让各端按共同规则交换数据。 |
| 路由器 | Router | 按三层转发表选择下一跳或出接口。 |
| 跳 | Hop | 沿一条链路到达下一台相邻设备。画路径时区分链路数和中间路由器数。 |
| 个域网 | Personal Area Network，PAN | 个人附近的设备互连。比 LAN 覆盖范围小。 |
| 局域网 | Local Area Network，LAN | 局部范围的网络。地理分类与拓扑分类是不同维度。 另见 [4](ch04-mac.md)。 |
| 接入网 | Access Network | 把终端接到运营侧或机构侧网络。 另见 [4](ch04-mac.md)。 |
| 骨干网 | Backbone | 承载多个接入网汇聚的跨区域数据。 |
| 虚拟专用网 | Virtual Private Network，VPN | 借共享网络建立逻辑私有通信。是否加密看具体机制。 另见 [5 下](ch05b-routing-ipv6.md)、[8](ch08-network-security.md)。 |
| 光纤到户 | Fiber to the Home，FTTH | 光纤延伸至用户家中。与光纤到楼区分。 |
| 局端光线路终端 | Optical Line Terminal，OLT | PON 的局端设备。用户侧设备可称 ONU 或 ONT。 |
| 无源光网络 | Passive Optical Network，PON | 光分配网络中间可用无源分光。PON 一条光路可服务多用户。 |
| 无源分光器 | Passive Optical Splitter | 将局端的一条光路分至多户，图中在局端 OLT 和用户侧 ONT 之间。[看连接](ch01-introduction.md#net01-pon)。 |
| 数字用户线 | Digital Subscriber Line，DSL | 利用既有铜质电话线接入。局端 DSLAM 汇聚多条线。 |
| 分组 | Packet | 网络层传递的基本单元。交换方式题还可泛指被交换的数据单元。 |
| 载荷 | Payload | 这一次封装所承载的内容。上一层加好的首部也可能落在本层载荷里。 |
| 字节 | Byte，B | 一字节为八比特。网络上传输的速率常按每秒多少比特标明。 |
| 包转发率 | Packets per Second，PPS | 每秒能转发的包数。包越小，同样线速所需的转发率越高。 |
| 网络协议 | Network Protocol | 同层对等实体交换消息的规则，常考语法、语义、时序。 另见 [6](ch06-transport-layer.md)、[7](ch07-application-layer.md)。 |
| 服务访问点 | Service Access Point，SAP | 上层使用相邻下层服务的逻辑位置。 |
| 网络体系结构 | Network Architecture | 网络分层以及各层协议组成的整体。 |
| 协议栈 | Protocol Stack | 按层安排的一组协议。看题面区分架构与具体实现。 |
| 面向连接服务 | Connection-Oriented Service | 通信前建连接并维护相关状态，结束后释放。 |
| 无连接服务 | Connectionless Service | 每个数据单元可按自身地址独立交付。 |
| 服务数据单元 | Service Data Unit，SDU | 下层从上层接收、准备借本层协议传送的数据。 |
| 协议控制信息 | Protocol Control Information，PCI | 本层为同层对等方增加的控制信息。 |
| 协议数据单元 | Protocol Data Unit，PDU | 本层对等实体交换的单元。常写 PDU = SDU + PCI，例子包括数据链路层的帧和 TCP 的段。 |
| 接口控制信息 | Interface Control Information，ICI | 跨层接口交换的本地控制信息。 |
| 接口数据单元 | Interface Data Unit，IDU | 经相邻层接口交付的服务单元。由 SDU 与接口控制信息构成。 |
| 报文段 | Segment | TCP 的传输单位。序号标其中数据首字节。 |
| 解封装 | De-encapsulation | 接收方按层去除相应控制信息再向上交付。 |
| 数据链路层 | Data Link Layer，DLL | 用链路服务管理相邻节点之间的帧传送。 |
| 网络层 | Network Layer | 提供跨网络的分组传送，课程在第 5 章区分路由计算和逐包转发。 |
| 传输层 | Transport Layer | 为两端的应用进程提供逻辑通信。 另见 [6](ch06-transport-layer.md)。 |
| 应用层 | Application Layer | 规定应用进程之间能交换什么消息和怎样交互。 另见 [9](ch09-modern-networks.md)。 |
| 传输控制协议 | Transmission Control Protocol，TCP | 可靠、有序的字节流，需维护连接、流量和拥塞状态。 另见 [6](ch06-transport-layer.md)。 |
| 网际协议 | Internet Protocol，IP | 负责分组跨网络转发。传统 IP 提供尽力交付。 另见 [5](ch05-network-layer.md)。 |
| 端口 | Port | 主机中识别传输通信端点的数字。TCP、UDP 的端口空间独立。 另见 [6](ch06-transport-layer.md)、[7](ch07-application-layer.md)。 |
| 处理时延 | Processing Delay | 检查报文和查表选路等处理所用时间。 |
| 排队时延 | Queueing Delay | 数据在设备中等待资源的时间，随负载变化。 |
| 发送时延 | Transmission Delay | 把 L 个比特推上速率 R 的链路所需 L/R。 |
| 传播时延 | Propagation Delay | 信号走过距离 d 所需 d/v，v 是传播速度。 |
| 互操作性 | Interoperability | 不同系统遵循约定后能共同工作。 |
| 开放系统互连参考模型 | Open Systems Interconnection，OSI | 七层模型。先找各层位置，再比较五层和 TCP/IP 模型。 |
| 请求意见稿 | Request for Comments，RFC | 互联网规范和技术说明的文档系列，使用编号引用。 |
| 互联网工程任务组 | Internet Engineering Task Force，IETF | 互联网技术标准制定的重要组织。 |
| 阿帕网 | Advanced Research Projects Agency Network，ARPANET | 早期分组交换网络的历史案例。 |
| 美国国家科学基金会网 | National Science Foundation Network，NSFNET | 互联网发展历史中的科研骨干。 |
| 电路交换 | Circuit Switching | 先建立专用路径或预留资源，再传送数据。 |
| 报文交换 | Message Switching | 把整份报文作为存储转发单位。 |
| 分组交换 | Packet Switching | 切成较小分组后逐跳交换，允许不同流共享链路。 |
| 端到端时延 | End-to-End Delay | 把路径上的处理、排队、发送和传播时延按题设相加。 |
| 吞吐量 | Throughput | 单位时间实际交付的数据量。稳定路径可能受最慢环节约束。 |
| 协议分层 | Protocol Layering | 区分本层提供的服务、接口和同层的协议规则。 |
| 客户端与服务器 | Client and Server | 服务请求者和服务提供者是通信角色。 |
| 网络拓扑 | Network Topology | 节点及链路的连接形态，如星、总线、环、树和网状。 |
| 点对点业务 | Point-to-Point Service | 通信的两个端点直接或经路径建立一对一关系。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 星型 | Star |
| 总线型 | Bus |
| 环型 | Ring |
| 树型 | Tree |
| 网状 | Mesh |
| 城域网 | Metropolitan Area Network，MAN |
| 广域网 | Wide Area Network，WAN |
| 数据中心网 | Data Center Network，DCN |
| 企业网 | Enterprise Network |
| 有源光网络 | Active Optical Network，AON |
| 光网络单元 | Optical Network Unit，ONU |
| 光网络终端 | Optical Network Terminal，ONT |
| 数字用户线接入复用器 | DSL Access Multiplexer，DSLAM |
| 光纤同轴混合网 | Hybrid Fiber-Coaxial，HFC　另见 [4](ch04-mac.md)。 |
| 胖树 | Fat Tree |
| 首部 | header　另见 [7](ch07-application-layer.md)。 |
| 互联网交换点 | Internet Exchange Point，IXP |
| 比特 | Bit |
| 互联网层 | Internet Layer |
| 会话层 | Session Layer |
| 表示层 | Presentation Layer |
| 国际标准化组织 | International Organization for Standardization，ISO |
| 国际电信联盟 | International Telecommunication Union，ITU　另见 [9](ch09-modern-networks.md)。 |
| 电气电子工程师学会 | Institute of Electrical and Electronics Engineers，IEEE |
| Wi-Fi 联盟 | Wi-Fi Alliance |
| 万维网联盟 | World Wide Web Consortium，W3C |
| 中国通信标准化协会 | China Communications Standards Association，CCSA |
| 工作组 | Working Group，WG |
| 互联网研究任务组 | Internet Research Task Force，IRTF |
| 互联网协会 | Internet Society，ISOC |
| 互联网体系结构委员会 | Internet Architecture Board，IAB |
| 互联网工程指导小组 | Internet Engineering Steering Group，IESG |
| 开源社区 | Open Source Community |
| 中国下一代互联网示范工程 | China's Next Generation Internet，CNGI |
| 中国教育和科研计算机网 | China Education and Research Network，CERNET |

## 2 物理层

[读本节对应的章节](ch02-physical-layer.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 数据终端设备 | Data Terminal Equipment，DTE | 通信的用户侧终端设备。 |
| 数据电路终结设备 | Data Circuit-terminating Equipment，DCE | 位于终端与线路之间，适配信号与控制连接。 |
| 机械特性 | mechanical characteristics | 接头、针数、尺寸和锁扣等物理属性。 |
| 电气特性 | electrical characteristics | 线上的电平、阻抗和速率等电气条件。 |
| 功能特性 | functional characteristics | 各个针脚或信号线具体做什么。 |
| 过程特性 | procedural characteristics | 接口事件按怎样的顺序发生。 |
| 导引型介质 | guided | 信号随固体介质形成的路径传播，光纤属于这一类。 |
| 非导引型介质 | unguided | 信号经自由空间传播，例如无线微波。 |
| 双绞线 | twisted pair | 两根绝缘铜线绕绞以减小外部干扰。 |
| 差分接收 | Differential Reception | 接收器判断两根导线上的信号之差，两根线受到相同影响时差值不变。 |
| 近端串扰 | Near-End Crosstalk，NEXT | 一对线的发送信号干扰同端另一对线的接收。 |
| 箔屏蔽双绞线 | Foiled Twisted Pair，FTP | 用金属箔屏蔽线对。图中 SFTP 还组合了编织屏蔽层。[看线缆断面](ch02-physical-layer.md#net02-pairs)。 |
| 光纤 | optical fiber | 以光在纤芯内传播，区分多模路径与单模路径。 |
| 衰减 | attenuation | 信号能量沿途变弱。 |
| 色散 | dispersion | 不同传播成分到达不同时使脉冲展宽。 |
| 多径 | multipath | 信号走不同路径，可能引起时散及幅度起伏。 |
| 数据 | data | 用规则表示的数值或符号。 |
| 信号 | signal | 物理参量随时间变化，承载待传数据。 |
| 信道 | channel | 信号的传输通路。题目可按频带、噪声或传输方向描述。 |
| 频带宽度 | bandwidth | 频率上、下限之差，单位 Hz。网络里也用带宽指速率，单位 bit/s。 |
| 码元 | symbol | 一个规定的信号状态及其占用的时间格。相邻时间格可以采用相同状态。 |
| 波特率 | baud rate | 每秒传送的码元数，单位 Bd。一一映射到固定长度的二进制串时，乘每码元所含位数得到比特率。 |
| 香农上限 | Shannon | 带限加性白高斯噪声模型的容量 W log₂(1+S/N)，分贝先转换成线性功率比。 |
| 信噪比 | Signal-to-Noise Ratio，SNR | 接收信号功率与噪声功率之比，线性 1000 对应 30 dB。 |
| 单工 | simplex | 只允许一个方向传数据。 |
| 半双工 | half-duplex | 两个方向可以交替发送。 另见 [4](ch04-mac.md)。 |
| 全双工 | full-duplex | 两个方向可以同时发送。 另见 [4](ch04-mac.md)、[6](ch06-transport-layer.md)。 |
| 位同步 | bit synchronization | 确定接收器在每一位的什么时候读数。 |
| 基带传输 | baseband transmission | 直接在原信号频谱范围内传送线路信号。 |
| 频带传输 | passband transmission | 借载波调制搬移频谱。 |
| 脉冲编码调制 | Pulse Code Modulation，PCM | 从采样、量化到编码，数据率等于每秒样本乘每样本位数。 |
| 采样 | sampling | 按指定时间间隔取模拟信号的样本。 |
| 量化 | quantization | 把样本幅度对应到有限的量化等级。 |
| 曼彻斯特码 | Manchester code | 每位中点必跳，A 班课程低→高代表 0。每个比特分为两个电平间隔。另见 [4](ch04-mac.md)。 |
| 差分曼彻斯特码 | Differential Manchester code | 中点必跳供定时，位开始跳变表示 0。 |
| 传号交替反转码 | Alternate Mark Inversion，AMI | 0 为零电平，1 的脉冲正负交替。 |
| 双极性八零替换 | Bipolar with Eight-Zero Substitution，B8ZS | 用含违例的规定模式替换八个连续零。 |
| 高密度双极性三零码 | High-Density Bipolar of order 3，HDB3 | 遇四个连续零，按前一违例后常规脉冲数的奇偶选择替换。 |
| 三阶基带编码 | Multi-Level Transmit-3，MLT-3 | 0 保持，1 沿 0、正、0、负循环推进。 |
| 幅移键控 | Amplitude Shift Keying，ASK | 让幅度状态表示码元。 |
| 频移键控 | Frequency Shift Keying，FSK | 让频率状态表示码元。 |
| 相移键控 | Phase Shift Keying，PSK | 让相位状态表示码元。 |
| 正交幅度调制 | Quadrature Amplitude Modulation，QAM | 用正交分量组成多个状态。16QAM 每码元携带 4 bit。 |
| 星座图 | Constellation Diagram | 每个允许的载波状态对应平面上一个点。看点数判断每码元可带的位数。[对照三幅星座图](ch02-physical-layer.md#net02-qam)。 |
| 同相分量 | In-phase Component，I | 图中横坐标，表示在参考载波方向上的分量。 |
| 正交分量 | Quadrature Component，Q | 图中纵坐标，所用载波和同相载波相差四分之一个周期。 |
| 误比特率 | Bit Error Rate，BER | 错误比特数除以总比特数。多进制要与误码元率分开。 另见 [3](ch03-data-link-layer.md)。 |
| 地球静止轨道 | geostationary orbit，GEO | 赤道顺行圆轨道，卫星相对地面方向固定。 |
| 频分复用 | Frequency Division Multiplexing，FDM | 同一时间给各路不同频带。间隔题按相邻信道对数计算。 另见 [4](ch04-mac.md)。 |
| 时分复用 | Time Division Multiplexing，TDM | 多路在时间上轮流使用给定频带。 另见 [4](ch04-mac.md)。 |
| 时隙 | time slot | 重复帧中的时间位置。固定复用时可凭位置认用户。 |
| 统计时分复用 | Statistical Time Division Multiplexing，STDM | 按需分配时隙，需携带用户标识。 |
| 波分复用 | Wavelength Division Multiplexing，WDM | 在一根光纤里用多个波长同时传输。 |
| 码分多址 | Code Division Multiple Access，CDMA | 用正交码片分开同时间、同频率的信号。内积 +1、−1、0 分别为发 1、发 0、未发。 |
| 正交频分复用 | Orthogonal Frequency Division Multiplexing，OFDM | 用正交子载波并行传输，子载波频谱可部分重叠。 另见 [4](ch04-mac.md)。 |
| 空分复用 | Space Division Multiplexing，SDM | 同一频带在不同空间或波束上复用。 |
| 奈魁斯特上限（奈氏准则） | Nyquist Limit | 理想无噪低通信道的 2W log₂V。与采样定理区分。 |
| 采样定理 | Sampling Theorem | 这里用 2F 表最高频率 F 的限带信号所需理想采样频率。 |
| 比特率 | Bit Rate | 每秒传送的比特数，单位 bit/s。须说明所数的是编码前的数据位还是编码后的线路位。 |
| 数/模转换 | Digital-to-Analog Conversion，D/A | 由数字表示恢复或产生模拟信号。 |
| 传号差分码 | NRZ-Mark，NRZ(M) | 遇 1 起点翻转，遇 0 保持。 |
| 空号差分码 | NRZ-Space，NRZ(S) | 遇 0 起点翻转，遇 1 保持。 |
| 分组线路编码 | nBmB Block Coding | 将 n 位数据映射成 m 位码组，效率 n/m，如 4B/5B。 |
| 四维五电平脉冲幅度调制 | Four-dimensional five-level pulse amplitude modulation，4D-PAM5 | 1000BASE-T 同时使用四对双绞线，每对采用五电平，四对线同一时刻的状态共同编码。 |
| 双极性六零替换 | Bipolar with Six-Zero Substitution，B6ZS | 课程三元码图中的另一零替换示意。 |
| E1 数字载波 | E1 | 每帧 32 槽、每槽 8 bit、每秒 8000 帧，线路率 2.048 Mb/s。 |
| T1 数字载波 | T1 | 每帧含 24 路和帧同步，共 193 bit，1.544 Mb/s。 |
| 同步传送信号 | Synchronous Transport Signal，STS | SONET 的电信号级别。STS-1 对应 51.84 Mb/s。 |
| 光载波 | Optical Carrier，OC | SONET 光信号等级。OC-3 对应 STM-1。 |
| 同步传递模块 | Synchronous Transfer Module，STM | SDH 等级。STM-1 对应 155.52 Mb/s。 |
| 绝对带宽、有效带宽 | Absolute Bandwidth ／  Effective Bandwidth | 前者看整个频谱区间，后者强调主要能量所在频带。 |
| 直流分量 | Direct-Current Component，DC | 波形的时间平均，对应零频。 |
| 临界角 | Critical Angle | 由高折射率一侧向低折射率一侧入射时的全反射边界。 |
| 误码元率 | Symbol Error Rate，SER | 错误码元数除以总码元数。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 物理层 | Physical Layer　另见 [1](ch01-introduction.md)。 |
| 点到点 | point-to-point |
| 无线个人区域网 | Wireless Personal Area Network，WPAN |
| 传输介质 | transmission medium |
| 非屏蔽双绞线 | Unshielded Twisted Pair，UTP |
| 屏蔽双绞线 | Shielded Twisted Pair，STP |
| 同轴电缆 | coaxial cable |
| 全反射 | total internal reflection |
| 多模突变光纤 | step-index multimode |
| 多模渐变光纤 | graded-index multimode |
| 单模光纤 | single-mode |
| 发光二极管 | Light-Emitting Diode，LED |
| 电力载波 | power line communication |
| 短波 | shortwave |
| 地波 | ground wave |
| 天波 | sky wave |
| 码间干扰 | intersymbol interference |
| 快衰落 | fast fading |
| 慢衰落 | slow fading |
| 散射通信 | scatter communication |
| 地面微波 | terrestrial microwave |
| 空间光通信 | free-space optical communication |
| 脉位调制 | Pulse Position Modulation，PPM |
| 可见光通信 | Visible Light Communication，VLC |
| 噪声 | noise |
| 模拟信号 | analog signal |
| 数字信号 | digital signal |
| 模/数转换 | analog-to-digital conversion，A/D |
| 信源编码 | source coding |
| 信道编码 | channel coding |
| 傅立叶分析 | Fourier analysis |
| 谐波 | harmonic |
| 频谱 | spectrum |
| 分贝 | decibel，dB |
| 单事件信息量 | self-information |
| 点到多点 | point-to-multipoint |
| 字符同步 | character synchronization |
| 帧同步 | frame synchronization |
| 异步传输 | asynchronous transmission |
| 同步传输 | synchronous transmission |
| 脉冲幅度调制 | Pulse Amplitude Modulation，PAM |
| 编码 | encoding |
| 数字基带信号 | digital baseband signal |
| 单极性非归零 | unipolar Non-Return-to-Zero，NRZ |
| 双极性非归零 | polar NRZ |
| 单极性归零 | unipolar Return-to-Zero，RZ |
| 双极性归零 | polar RZ |
| 三元码 | ternary line code |
| 伪三进制码 | pseudoternary |
| 违例脉冲 | violation pulse |
| 变化型非归零 | Non-Return-to-Zero Inverted，NRZI |
| 调制 | modulation |
| 解调 | demodulation |
| 调制解调器 | modulator-demodulator，MODEM |
| 二进制相移键控 | Binary Phase Shift Keying，BPSK |
| 四相相移键控 | Quadrature Phase Shift Keying，QPSK |
| 传输损伤 | transmission impairment |
| 误码 | error |
| 抖动 | jitter　另见 [7](ch07-application-layer.md)。 |
| 漂移 | wander |
| 滑动 | slip |
| 时延 | delay |
| 无线通信 | wireless communication |
| 中继 | relay |
| 上行链路 | uplink |
| 下行链路 | downlink |
| 地球同步轨道 | geosynchronous orbit |
| 低地球轨道 | Low Earth Orbit，LEO |
| 复用 | multiplexing　另见 [6](ch06-transport-layer.md)。 |
| 分用 | demultiplexing　另见 [6](ch06-transport-layer.md)。 |
| 保护间隔 | guard band |
| 时分复用帧 | TDM frame |
| 等时 | isochronous |
| 同步光纤网 | Synchronous Optical Network，SONET |
| 同步数字系列 | Synchronous Digital Hierarchy，SDH |
| 光传送网 | Optical Transport Network，OTN |
| 码片 | chip |
| 正交性 | orthogonal |
| 规格化内积 | normalized inner product |
| 扩频 | spread spectrum |
| 直接序列扩频 | Direct Sequence Spread Spectrum，DSSS |
| 跳频扩频 | Frequency Hopping Spread Spectrum，FHSS |
| 快速傅立叶变换 | Fast Fourier Transform，FFT |
| 空分多址 | Space Division Multiple Access，SDMA |

## 3 数据链路层

[读本节对应的章节](ch03-data-link-layer.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 帧 | frame | 数据链路层的传输单元。HTTP/2 也用同名术语指其应用层二进制分帧单元。 另见 [1](ch01-introduction.md)、[7](ch07-application-layer.md)。 |
| 链路 | Link | 相邻节点之间的传输线路。 |
| 数据链路 | Data Link | 在链路上加通信协议等形成逻辑数据链路。 |
| 成帧 | Framing | 标出帧边界。定界字节或比特若出现在数据中，需按规则处理。 |
| 差错控制 | Error Control | 检测、纠正或通过重传处理差错。 |
| 流量控制 | Flow Control | 限制快发送端，防止接收端缓存耗尽。 另见 [5](ch05-network-layer.md)、[6](ch06-transport-layer.md)。 |
| 透明传输 | Transparency | 用户数据中的任意模式可以正确传递。 |
| 字节填充定界 | Byte Stuffing | 在特殊字节前加转义字节，接收端还原。 |
| 比特填充定界 | Bit Stuffing | HDLC 型发送数据内遇连续五个 1 插入 0，接收时还原。 |
| 序号 | Sequence Number，SEQ | 用序号区分新、重复、失序的数据。 另见 [6](ch06-transport-layer.md)。 |
| 纠错码 | Error-Correcting Code | 用额外信息允许接收端直接纠正一定范围的错误。 |
| 海明距离 | Hamming Distance | 两个等长码字不同的位置数。最小距离决定检错纠错能力。 |
| 校验和 | Checksum | 对数据按约定求和，供接收端检错。 |
| 循环冗余校验 | Cyclic Redundancy Check，CRC | 按模 2 多项式除法求余数，CRC 不做借位或进位。 |
| 生成多项式 | Generator Polynomial | CRC 除数对应的二进制多项式。其次数是冗余位数。 |
| 帧检验序列 | Frame Check Sequence，FCS | 放入帧中供检错的序列。CRC 是一种生成办法。 |
| 突发错误 | Burst Error | 首尾错误所在的跨度，不能只数翻转的位。 |
| 海明码 | Hamming Code | 用校验位的组合定位错误。普通海明码可纠正单比特差错。 |
| 里德–所罗门码 | Reed–Solomon Code，RS | 在符号层面编码与纠错，适合有集中错误的场合。 |
| 停等 | Stop-and-Wait | 每发一帧等确认再发下一帧。 |
| 自动重传请求 | Automatic Repeat reQuest，ARQ | 用确认、定时器与重传补救丢失或损坏。 |
| 流水线 | pipelining | 后一个动作可在前一个还未完成时发出。HTTP/1.1 流水线的响应仍须有序。 另见 [7](ch07-application-layer.md)。 |
| 滑动窗口 | Sliding Window | 维护允许发送与接收的序号范围。 |
| 捎带确认 | Piggybacking | 双向通信时把确认搭在反向数据上。 |
| 回退 N 帧 | Go-Back-N，GBN | 接收端按序，超时通常重传从最早未确认帧起的一段。 另见 [6](ch06-transport-layer.md)。 |
| 选择重传 | Selective Repeat，SR | 缓存可接受的失序帧，选择性重传缺失项。 另见 [6](ch06-transport-layer.md)。 |
| 累计确认 | Cumulative Acknowledgement | 一次确认覆盖此前一段连续数据。ACK 号含义按协议题设判断。 另见 [6](ch06-transport-layer.md)。 |
| 高级数据链路控制 | High-Level Data Link Control，HDLC | 本节的同步位导向链路协议，帧标志可配合比特填充。 |
| 点对点协议 | Point-to-Point Protocol，PPP | 在点到点链路封装网络层分组，配合 LCP 和 NCP。PPP 在异步字节链路上用字节填充，在比特同步链路上用比特填充。 |
| 最大传输单元 | Maximum Transmission Unit，MTU | 链路层能承载的最大上层数据单元。IP 分片题应扣除每片首部。 另见 [5](ch05-network-layer.md)、[5 下](ch05b-routing-ipv6.md)。 |
| 封装 | Encapsulation | 本层把上层数据放入本层数据单元并增加控制信息。 另见 [1](ch01-introduction.md)、[5 下](ch05b-routing-ipv6.md)。 |
| 链路控制协议 | Link Control Protocol，LCP | PPP 用来建立、配置、维持或结束数据链路。 |
| 挑战握手认证协议 | Challenge Handshake Authentication Protocol，CHAP | 由挑战与响应核验身份。课程与 PAP 对比。 |
| 以太网上的 PPP | PPP over Ethernet，PPPoE | 在同一二层域通过发现阶段确定对端 MAC 和会话 ID，随后单播 PPP 报文。 |
| PPPoE 发现与终止消息 | PADI / PADO / PADR / PADS / PADT | 依次辨认启动、提供、请求、会话确认与终止。 |
| 窗口利用率 | Window Utilization | 前向线路被数据帧占用的时间比例。无损且确认能跟上时，以发送一窗所需时长除以首帧开始到确认可用的时长，并截在 100%。 |
| 否定确认 | Negative Acknowledgment，NAK | 通知未正确收到或需要重传，具体行为按协议。 |
| 差错检出与纠正 | Error Detection and Correction | 区分只发现差错、直接定位纠正以及依靠重传。 |
| 点到点协议鉴别 | PPP Authentication | 这里将 PAP 的凭证交换与 CHAP 的挑战应答对比。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 通路 | Path |
| 网络适配器（网卡） | Network Adapter ／ Network Interface Controller，NIC |
| 点到点信道 | Point-to-Point Channel |
| 广播信道 | Broadcast Channel |
| 逻辑链路控制 | Logical Link Control，LLC　另见 [4](ch04-mac.md)。 |
| 介质访问控制（媒体接入控制） | Medium Access Control，MAC　另见 [4](ch04-mac.md)。 |
| 无确认的无连接服务 | Unacknowledged Connectionless |
| 有确认的无连接服务 | Acknowledged Connectionless |
| 有确认的面向连接服务 | Acknowledged Connection-Oriented |
| 帧定界 | Frame Delimiting |
| 字节计数 | Byte Count |
| 旗标 | Flag |
| 物理层编码违例 | Physical Layer Coding Violations |
| 前导码 | Preamble |
| 确认 | Acknowledgement，ACK　另见 [6](ch06-transport-layer.md)。 |
| 定时器 | Timer |
| 接收缓冲区 | Receive Buffer |
| 基于反馈 | Feedback-Based |
| 基于速率 | Rate-Based |
| 检错码 | Error-Detecting Code |
| 前向纠错 | Forward Error Correction，FEC |
| 码字 | Codeword |
| 码率 | Code Rate |
| 奇偶校验 | Parity Check |
| 综合症 | Syndrome |
| 有限域 | Finite Field |
| 乌托邦式单工 | Utopian Simplex |
| 哑帧 | Dummy Frame |
| 肯定确认与重传 | Positive Acknowledgement with Retransmission，PAR |
| 长肥网络 | Long Fat Network，LFN　另见 [6](ch06-transport-layer.md)。 |
| 逐帧确认 | Individual ACK |
| 延迟确认 | Delayed Acknowledgement |
| 主站 | Primary Station |
| 从站 | Secondary Station |
| 复合站 | Combined Station |
| 正常响应方式 | Normal Response Mode，NRM |
| 异步响应方式 | Asynchronous Response Mode，ARM |
| 异步平衡方式 | Asynchronous Balanced Mode，ABM |
| 信息帧 | Information Frame，I |
| 监督帧 | Supervisory Frame，S |
| 无编号帧 | Unnumbered Frame，U |
| 网络控制协议 | Network Control Protocol，NCP |
| 异步控制字符映射 | Async-Control-Character-Map，ACCM |
| 口令认证协议 | Password Authentication Protocol，PAP |
| IP 控制协议 | IP Control Protocol，IPCP |
| PPPoE 会话标识 | PPPoE Session ID |
| 以太类型 | EtherType |

## 4 MAC 子层

[读本节对应的章节](ch04-mac.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 集线器 | Hub | 在物理层重复输入信号，仍共享碰撞环境。 |
| 载波侦听多路访问 | Carrier Sense Multiple Access，CSMA | 听到信道状态再决定尝试发送，传播时延仍可能造成冲突。 |
| 载波侦听多路访问及冲突检测 | Carrier Sense Multiple Access with Collision Detection，CSMA/CD | 先听后发，发送期间检测冲突并退避。应用于传统共享式半双工以太网。 |
| 以太网 | Ethernet | 常见局域网协议族，从经典半双工演进到交换式全双工。 |
| 帧开始定界符 | Start Frame Delimiter，SFD | 标出以太网帧起点，和用于同步的前导码分开记。 |
| 混杂模式 | Promiscuous Mode | 把已到达该网卡的更多帧交软件。交换机不会因此把其他端口所有流量送来。 另见 [8](ch08-network-security.md)。 |
| 无线局域网 | Wireless Local Area Network，WLAN | 使用无线信道组成的局域网，存在隐藏站点等共享介质问题。 另见 [1](ch01-introduction.md)。 |
| 载波侦听多路访问及冲突避免 | Carrier Sense Multiple Access with Collision Avoidance，CSMA/CA | 无线常用的竞争发送，依靠退避、确认及可选 RTS/CTS 来减少碰撞。 |
| 竞争窗口 | Contention Window，CW | 随机后退的时间槽候选范围。 |
| 请求发送 | Request to Send，RTS | 预约传输的短控制帧，与 CTS、NAV 搭配理解。 |
| 清除发送 | Clear to Send，CTS | 允许发送的短控制帧，其他站可据持续时间推迟竞争。 |
| 网络分配向量 | Network Allocation Vector，NAV | 用预约剩余时间作虚拟载波侦听。 |
| 接收者地址 | Receiver Address，RA | 当前无线跳的接收设备地址。与最终目的 DA 区分。 |
| 发送者地址 | Transmitter Address，TA | 当前无线跳的发送设备地址。与端到端的源 SA 区分。 |
| 冲突域 | Collision Domain | 可能发生共享介质碰撞的一组接口。 |
| 交换机 | Switch | 学习源地址，按目的地址过滤或转发。 |
| 透明网桥 | Transparent Bridge | 设备间按 MAC 转发，对端主机无须为其改变二层帧形式。 |
| 泛洪 | Flooding | 在符合条件的多个端口复制发出。通常排除入端口。 |
| 生成树协议 | Spanning Tree Protocol，STP | 选根与端口，阻塞逻辑环路，使冗余拓扑仍可无环转发。 |
| 虚拟局域网 | Virtual Local Area Network，VLAN | 在物理设备上划分逻辑广播域。跨域通信需三层转发。 |
| 标记协议标识符 | Tag Protocol Identifier，TPID | 802.1Q 标签中表示标签协议类型的字段，常见值 0x8100。 |
| 标记控制信息 | Tag Control Information，TCI | 含 PCP、DEI、VID 等标签控制字段。 |
| 端口默认 VLAN ID | Port VLAN ID，PVID | 入端无标签帧按端口默认的 VLAN ID 归类。 |
| 干道端口 | Trunk Port | 让一条端口链路承载多个 VLAN，按端口配置标记。 |
| MAC 地址 | Media Access Control Address | 局域网接口的链路层地址。交换机学习来源、查目的。 |
| 广播域 | Broadcast Domain | 一份二层广播可扩散到的接口集合，VLAN 可划分广播域。 |
| 以太网计时槽 | Ethernet Slot Time | 经典半双工覆盖最坏的来回传播。最短帧传送时间应足够长。 |
| 纯 ALOHA 与分隙 ALOHA | Pure ALOHA ／  Slotted ALOHA | 归一化易碰撞区分别为 2 和 1 个帧时，吞吐峰值不同。 |
| 分布式协调功能 | Distributed Coordination Function，DCF | 课程无线竞争接入中的基本分布式组织方式。 |
| 点协调功能 | Point Coordination Function，PCF | 无线接入由中心协调者轮询等方式调度。 |
| 短、点协调和分布式帧间间隔 | SIFS / PIFS / DIFS | 间隔用于表达优先次序。ACK 等立即响应等待的时间较短。 |
| 多用户多输入多输出 | Multi-User Multiple-Input Multiple-Output，MU-MIMO | 可借多个空间流同时服务多用户。 |
| 基本服务集标识符、服务集标识符 | Basic Service Set Identifier，BSSID ／  Service Set Identifier，SSID | 前者标识具体基本服务集，后者常是查找的网络名。 |
| 交换机地址表 | MAC Address Table | 保留源地址与入口等映射，未知单播可泛洪。 |
| 丢弃资格指示 | Drop Eligible Indicator，DEI | 802.1Q 标记中的丢弃资格指示字段。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 接入点 | Access Point，AP　另见 [1](ch01-introduction.md)、[8](ch08-network-security.md)。 |
| 随机访问 | Random Access |
| 受控访问 | Controlled Access |
| 有限竞争 | Limited Contention |
| 强化信号 | Jam |
| 位图预约 | Bitmap Reservation |
| 二进制倒计数 | Binary Countdown |
| 令牌 | Token |
| 自适应树搜索 | Adaptive Tree Walk |
| 中继器 | Repeater |
| 填充 | Padding |
| 单播 | Unicast　另见 [5](ch05-network-layer.md)。 |
| 广播 | Broadcast　另见 [5](ch05-network-layer.md)。 |
| 组播 | Multicast　另见 [5](ch05-network-layer.md)。 |
| 组织唯一标识符 | Organizationally Unique Identifier，OUI |
| 二进制指数后退 | Binary Exponential Backoff |
| 最小帧间隔 | Interframe Gap |
| 快速链路脉冲 | Fast Link Pulse，FLP |
| 载波延伸 | Carrier Extension |
| 分组突发 | Packet Bursting |
| 巨型帧 | Jumbo Frame |
| 工业、科学和医疗频段 | Industrial, Scientific and Medical，ISM |
| 站点 | Station，STA　另见 [8](ch08-network-security.md)。 |
| 基本服务集 | Basic Service Set，BSS |
| 分布式系统 | Distribution System，DS |
| 扩展服务集 | Extended Service Set，ESS |
| 自组织网络 | Ad hoc |
| 独立基本服务集 | Independent BSS，IBSS |
| 介质相关物理子层 | Physical Medium Dependent，PMD |
| 物理层会聚协议 | Physical Layer Convergence Procedure，PLCP |
| 隐藏站点 | Hidden Station |
| 暴露站点 | Exposed Station |
| 帧间隙 | Interframe Space，IFS |
| 持续时间 | Duration |
| 增强型分布式信道访问 | Enhanced Distributed Channel Access，EDCA，802.11e |
| 接入类别 | Access Category，AC |
| 发送机会 | Transmission Opportunity，TXOP |
| 块确认 | Block ACK |
| 关联标识符 | Association Identifier，AID |
| 目的地址 | Destination Address，DA |
| 源地址 | Source Address，SA |
| 流量指示图 | Traffic Indication Map，TIM |
| 交付流量指示消息 | Delivery TIM，DTIM |
| 正交频分多址 | Orthogonal Frequency-Division Multiple Access，OFDMA |
| 资源单元 | Resource Unit，RU |
| 多输入多输出 | Multiple Input Multiple Output，MIMO |
| 空闲信道评估 | Clear Channel Assessment，CCA |
| 目标唤醒时间 | Target Wake Time，TWT |
| 蓝牙 | Bluetooth |
| 微微网 | Piconet |
| 散射网 | Scatternet |
| 时分多路访问 | Time Division Multiple Access，TDMA |
| 逻辑链路控制与适配协议 | Logical Link Control and Adaptation Protocol，L2CAP |
| 同步面向连接链路 | Synchronous Connection-Oriented，SCO |
| 异步无连接链路 | Asynchronous Connectionless，ACL |
| 有线电缆数据服务接口规范 | Data Over Cable Service Interface Specification，DOCSIS |
| 电缆调制解调器终端系统 | Cable Modem Termination System，CMTS |
| 电缆调制解调器 | Cable Modem，CM |
| 微时槽 | Minislot |
| 网桥 | Bridge |
| 老化 | Aging |
| 过滤 | Filtering |
| 微分段 | Microsegmentation |
| 存储转发 | Store and Forward |
| 直通 | Cut-through |
| 无碎片 | Fragment-free |
| 广播风暴 | Broadcast Storm |
| 桥协议数据单元 | Bridge Protocol Data Unit，BPDU |
| 桥标识符 | Bridge ID，BID |
| 根桥 | Root Bridge |
| 根端口 | Root Port |
| 指定端口 | Designated Port |
| 快速生成树协议 | Rapid Spanning Tree Protocol，RSTP，IEEE 802.1w |
| 丢弃状态 | Discarding |
| 优先级代码点 | Priority Code Point，PCP |
| 接入端口 | Access Port |

## 5 上｜网络层服务、选路与 IPv4

[读本节对应的章节](ch05-network-layer.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 网络地址转换 | Network Address Translation，NAT | 改写内外地址。NAPT 可同时改端口。 另见 [1](ch01-introduction.md)。 |
| 转发 | Forwarding | 处理一份已到达的帧或分组并选出接口、动作。不同层查表键不同。 另见 [4](ch04-mac.md)。 |
| 尽力而为 | Best Effort | 网络尽可能传递分组，丢失、乱序、时延等由业务需求和上层机制处理。 |
| 路由选择 | Routing | 根据拓扑和策略计算路径，产出转发表所需信息。 |
| 控制面 | Control Plane | 计算与维护转发所用的规则和状态。 另见 [9](ch09-modern-networks.md)。 |
| 数据面 | Data Plane | 逐包查表并执行转发等动作。 另见 [9](ch09-modern-networks.md)。 |
| 数据报 | Datagram | 带目标地址、可逐包独立转发的网络层单元。 |
| 虚电路 | Virtual Circuit，VC | 通信前建立逐跳状态，沿途按入接口和标签查出接口及新标签。 |
| 汇集树 | Sink Tree | 对同一目的汇合的最优路径树，平局需一致选取下一跳。 |
| 距离向量 | Distance Vector，DV | 用本地到邻居的代价加邻居通告，再取最小。 |
| 收敛 | Convergence | 路由信息随着更新趋于稳定、对可达性取得一致结果。 |
| 计数到无穷 | Count to Infinity | 链路失效后的陈旧距离互相误导，度量一轮轮上升。 |
| 链路状态 | Link State，LS | 先维护拓扑状态，再用 Dijkstra 等算法本地求路径。 |
| 自治系统 | Autonomous System，AS | 在共同行政管理和路由策略下运行的一组网络。 另见 [5 下](ch05b-routing-ipv6.md)、[9](ch09-modern-networks.md)。 |
| 选播 | Anycast | 同一地址可由多个实例提供，路由选中其中一个。 |
| 逆向路径转发 | Reverse Path Forwarding，RPF | 比较报文入接口和指向源的逆路路径，可用于约束广播或组播转发。 |
| 互联网组管理协议 | Internet Group Management Protocol，IGMP | IPv4 主机与本地组播路由器之间报告组成员关系。 |
| 协议无关组播稀疏模式 | Protocol Independent Multicast Sparse Mode，PIM-SM | 建立跨路由器组播传输树，可依靠汇聚点等机制。 |
| 准入控制 | Admission Control | 先判断资源够不够，再决定是否接纳新流。 |
| 漏桶 | Leaky Bucket | 在固定输出速率下排队，桶满时按题设处理新到数据。 |
| 令牌桶 | Token Bucket | 以 r 补令、最多积 b。有库存时可允许短时突发。 |
| 随机早期检测 | Random Early Detection，RED | 用平均队列长度判断是否提前丢弃或标记。 |
| 显式拥塞通知 | Explicit Congestion Notification，ECN | 网络节点标记拥塞。端点反馈并调整发送。 另见 [6](ch06-transport-layer.md)。 |
| 服务质量 | Quality of Service，QoS | 对带宽、时延、丢失等给出质量目标。 |
| 非抢占式优先级调度 | Non-preemptive Priority Scheduling | 先把当前包发完，再从等待者中选最高优先级的包。[按时刻读队列](ch05-network-layer.md#net05-priority)。 |
| 综合服务 | Integrated Services，IntServ | 按流说明需求与资源预留，RSVP 为例。 |
| 区分服务 | Differentiated Services，DiffServ | 按流量类别规定转发行为，状态通常不必逐条流维护。 |
| 软件定义网络 | Software-Defined Networking，SDN | 将形成规则的控制逻辑和执行规则的数据面分离。 另见 [9](ch09-modern-networks.md)。 |
| 开放流 | OpenFlow | 控制器与转发设备之间的一类南向协议。流表按字段匹配和执行。 |
| 网际协议第 4 版 | Internet Protocol Version 4，IPv4 | 32 位地址。总长含首部，分片偏移以 8 B 为单位。 |
| 生存时间 | Time To Live，TTL | 每路由跳减 1。到 0 通常丢弃并反馈。 另见 [7](ch07-application-layer.md)。 |
| 子网掩码 | Subnet Mask | 前缀位为 1、主机位为 0。地址和掩码按位与得到网络号。 |
| 按位与 | Bitwise AND | 逐对比较同一位置的二进制位，只有两值都是 1 才得 1。 |
| 代价 | Cost | 路由算法用来比较走法的度量。本章最短路题将各段代价相加。 |
| 无类域间路由 | Classless Inter-Domain Routing，CIDR | 用 /n 显式表示前 n 个前缀位，可进一步划分、查表或聚合。 |
| 路由聚合 | Route Aggregation | 连续且对齐的块可用更短前缀覆盖，须核对转发语义。 |
| 最长前缀匹配 | Longest Prefix Match，LPM | 先判断哪些条目匹配，再选前缀最长的那一项。 |
| 动态主机配置协议 | Dynamic Host Configuration Protocol，DHCP | 用 Discover、Offer、Request、ACK 协商地址等，UDP 服务器 67、客户端 68。 |
| 默认网关 | Default Gateway | 没有更具体路线时，主机交给这个本地路由器接口继续转发。 |
| 私有地址 | Private IP Address | 可以在彼此独立的内网分别分配，不能直接在公网路由。 |
| 公网地址 | Public IP Address | 按全球统一协调的分配方式取得，可用于公网路由。 |
| 地址解析协议 | Address Resolution Protocol，ARP | 把本链路的 IPv4 下一跳解析为 MAC，跨网先查网关的 MAC。 另见 [8](ch08-network-security.md)。 |
| 网络地址与端口转换 | Network Address and Port Translation，NAPT | 内外地址和端口映射。去程通常改源，回包按映射改目的。 |
| 互联网控制报文协议 | Internet Control Message Protocol，ICMP | IP 层的差错与诊断反馈。Ping 是回送，TTL 耗尽常见类型 11。 |
| 路径跟踪 | Traceroute | 逐次提高 TTL 或 Hop Limit，从差错回复辨识路径中的跳。 |
| 可变长子网掩码 | Variable Length Subnet Mask，VLSM | 按不同主机规模分配不同前缀长度，先放大块并对齐边界。 |
| 网络地址和定向广播地址 | Network Address ／  Directed Broadcast Address | 普通 IPv4 LAN 子网主机位分别全 0 与全 1。 |
| 不分片与更多分片 | Don't Fragment，DF ／  More Fragments，MF | DF 限制路由分片。MF 指原报文是否还有后续数据。 |
| 片偏移 | Fragment Offset | IPv4 以 8 B 为单位记录相对原始载荷起点的距离。 |
| 首部长度 | Internet Header Length，IHL | IPv4 按 4 B 计，IHL=5 表示 20 B。 |
| 路径最大传输单元 | Path Maximum Transmission Unit，Path MTU | 沿路径可通过的 IP 包上限受最小链路 MTU 约束。 |
| 默认路由 | Default Route | 可匹配所有地址，以 /0 表示，在 LPM 下最不具体。 |
| 下一跳 | Next Hop | 逐跳转发要交付的邻近设备或接口。 |
| 最短路径算法 | Dijkstra's Algorithm | 选定最小暂定值并松弛邻居，前继回溯后确定第一跳。 |
| 流分类匹配 | Match-Action Processing | 匹配指定首部或入口等条件，按匹配和优先级执行动作。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 静态路由 | Static Routing |
| 动态路由 | Dynamic Routing |
| 优化原则 | Optimality Principle |
| 贝尔曼–福特 | Bellman–Ford |
| 链路状态分组 | Link State Packet，LSP |
| 可靠泛洪 | Reliable Flooding |
| 层次路由 | Hierarchical Routing |
| 域内网关协议 | Interior Gateway Protocol，IGP |
| 外部网关协议 | Exterior Gateway Protocol，EGP |
| 汇聚点 | Rendezvous Point，RP |
| 组播主干 | Multicast Backbone，MBone |
| 拥塞 | Congestion |
| 负载脱落 | Load Shedding |
| 抑制包 | Choke Packet |
| 逐跳后压 | Hop-by-Hop Choke Packet |
| 优先级调度 | Priority Scheduling |
| 公平排队 | Fair Queueing，FQ |
| 加权公平排队 | Weighted Fair Queueing，WFQ |
| 资源预留协议 | Resource Reservation Protocol，RSVP |
| 区分服务码点 | Differentiated Services Code Point，DSCP |
| 每跳行为 | Per-Hop Behavior，PHB |
| 流表 | Flow Table　另见 [9](ch09-modern-networks.md)。 |
| 可重配置匹配表 | Reconfigurable Match Table，RMT |
| 超网 | Supernet |

## 5 下｜路由协议与 IPv6

[读本节对应的章节](ch05b-routing-ipv6.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 开放最短路径优先协议 | Open Shortest Path First，OSPF | 域内链路状态协议，IP 协议号 89。按区域同步 LSDB 后跑 SPF。 |
| 路由信息协议 | Routing Information Protocol，RIP | 域内距离向量，UDP 520。通告经邻居加 1，16 表不可达。 |
| 边界网关协议 | Border Gateway Protocol，BGP | 域间路径向量协议，TCP 179。考虑经营策略和 AS 路径。 |
| 链路状态数据库 | Link-State Database，LSDB | 本区域拓扑和状态信息，不等同于邻居表或转发表。 |
| 链路状态通告 | Link-State Advertisement，LSA | 传播链路或相应路由信息的状态通告。 |
| 区域边界路由器 | Area Border Router，ABR | 连接 OSPF 的多个区域，典型有骨干区域一侧。 |
| 自治系统边界路由器 | Autonomous System Boundary Router，ASBR | 将外部路由引入 OSPF。可与 ABR 是同一台设备。 |
| 水平分割 | Split Horizon | 避免从学习接口向同一侧正常通告该条路。 |
| 毒性反转 | Poisoned Reverse | 向学习该路的邻居把度量通告为不可达。 |
| 路径向量 | Path Vector | 通告沿途经过的 AS 等路径属性，供策略比较及环路检查。 |
| 多协议标签交换 | Multiprotocol Label Switching，MPLS | 入口压入标签，域内按本地映射交换，出口可弹出标签。 |
| 转发等价类 | Forwarding Equivalence Class，FEC | 按相同转发行为归为一类的分组，可以是同前缀或同业务类。 |
| 标签交换路径 | Label Switched Path，LSP | 一个分组在标签交换域经过的路径。与链路状态分组同缩写。 |
| 路由信息库 | Routing Information Base，RIB | 路由控制面维护的路由信息。 |
| 转发信息库 | Forwarding Information Base，FIB | 数据面逐包查询的转发信息，通常由选中的路由形成。 另见 [9](ch09-modern-networks.md)。 |
| 网际协议第 6 版 | Internet Protocol Version 6，IPv6 | 128 位地址，基本首部固定 40 B，普通路由器不执行途中分片。 |
| 下一个首部 | Next Header | IPv6 指向后继扩展首部或最终承载的上层协议。 |
| 跳数限制 | Hop Limit | IPv6 的逐跳限制，功能对应 IPv4 转发语境中的 TTL。 |
| 十六进制 | Hexadecimal | 每个数字占 4 bit，a 到 f 依次代表十进制的 10 到 15。 |
| 无状态地址自动配置 | Stateless Address Autoconfiguration，SLAAC | 按 RA 前缀形成本机地址，按需检测地址重复。 |
| 邻居发现 | Neighbor Discovery，ND | 用 ICMPv6 消息发现本地路由器、获取邻居链路地址等。 |
| 路由器请求 | Router Solicitation，RS | 主机问路由器以加快收到配置通知。 |
| 路由器通告 | Router Advertisement，RA | 路由器发出前缀与配置标志等信息。 |
| 邻居请求 | Neighbor Solicitation，NS | 向目标节点询问邻居信息、探测可达或检测重复。 |
| 邻居通告 | Neighbor Advertisement，NA | 回送或通知邻居信息，配合 NS 使用。 |
| 双栈 | Dual Stack | 端点同时支持 IPv4 与 IPv6，与封装穿越异构中段不同。 |
| 隧道 | Tunneling | 加外层首部通过中间网络，端点负责封装与解封装。 另见 [8](ch08-network-security.md)。 |
| 协议翻译 | Translation | 在不同协议族间按需要转换头、地址及校验。 |
| 段路由 | Segment Routing，SR | 把要走的路径或转发行为编码为入口施加的段。 |
| 段标识符 | Segment Identifier，SID | 表示特定段指令。在 SRv6 中为 128 位。 |
| 段路由头 | Segment Routing Header，SRH | 可记录有序 SID 与 Segments Left，按索引推进至后续段。 |
| 归属地址 | Home Address | 移动节点对外保留的长期地址。 |
| 归属代理 | Home Agent | 根据登记记录把去归属地址的包送往当前转交地址。 |
| 转交地址 | Care-of Address，CoA | 标识移动节点当前连接位置供转发定位。 |
| 指定路由器与备份指定路由器 | Designated Router，DR ／  Backup Designated Router，BDR | OSPF 某些共享网段以 DR/BDR 减少邻接交换。 |
| OSPF 数据库描述、请求、更新、确认 | DD / LSR / LSU / LSAck | 先换摘要，再请求缺少通告，经更新与确认同步。 |
| 自治系统路径 | AS_PATH | BGP 的路径属性，收到含本 AS 的路径时可据此识别环路。 |
| 本地偏好 | Local Preference，LOCAL_PREF | 课程 BGP 比较中优先按策略选择，数值高的在该步骤优先。 |
| MPLS 标签栈 | MPLS Label Stack | 可有多层标签，每层 4 B，压入、交换、弹出分开。 |
| 差错控制消息 | ICMP for IPv6，ICMPv6 | IPv6 诊断及邻居发现的消息承载，Packet Too Big 用于反馈 MTU 不足。 |
| 重复地址检测 | Duplicate Address Detection，DAD | IPv6 地址投入使用前验证同链路无其他节点使用。 |
| 扩展首部 | Extension Header | 位于 IPv6 基本头后并计入 Payload Length。 |
| 段路由剩余段数 | Segments Left，SL | 按当前段处理对索引减 1，普通中转不改此进度。 |
| 内部、外部边界网关协议 | Internal BGP，iBGP ／  External BGP，eBGP | 按两端自治系统相同或不同区分邻居会话。 |
| 移动 IP | Mobile IP | 保持归属地址，用归属代理和转交地址定位设备目前连接点。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 最短路径优先 | Shortest Path First，SPF |
| 区域 | Area |
| 内部路由器 | Internal Router，IR |
| BGP 会话 | BGP Session |
| 标签交换路由器 | Label Switching Router，LSR |
| 标签分配协议 | Label Distribution Protocol，LDP |
| 交换 | Swap |
| 弹出 | Pop |
| 交换结构 | Switching Fabric |
| 纵横式交换 | Crossbar |
| 流量类型 | Traffic Class |
| 流标签 | Flow Label |
| 定位部分 | Locator |
| 功能部分 | Function |
| 参数 | Arguments |
| 倒数第二段弹出 | Penultimate Segment Pop，PSP |
| 单臂路由 | Router-on-a-Stick |
| 三层交换 | Layer 3 Switching |
| 虚拟专用拨号网 | Virtual Private Dial Network，VPDN |
| 虚拟专用路由网 | Virtual Private Routed Network，VPRN |
| 归属网络 | Home Network |
| 外地代理 | Foreign Agent |

## 6 传输层

[读本节对应的章节](ch06-transport-layer.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 用户数据报协议 | User Datagram Protocol，UDP | 无连接的数据报，保留消息边界，应用可按自身需要处理损失。 另见 [1](ch01-introduction.md)。 |
| 带宽时延积 | Bandwidth-delay Product，BDP | 带宽乘时间。若使用一个整 RTT，表示相应时间内可在途的数据量。 另见 [3](ch03-data-link-layer.md)。 |
| 套接字 | Socket | 应用使用传输服务的端点。监听和已连接套接字有各自职责。 |
| 描述符 | Descriptor | 进程内用于引用套接字等资源的标识。 |
| 网络字节序 | Network Byte Order | 多字节网络协议数据共同采用的大端表示。 |
| 四元组 | Four-tuple | TCP 连接常按源 IP、源端口、目的 IP、目的端口区分。 |
| 三次握手 | Three-way Handshake | SYN、SYN+ACK、ACK，用来交换并确认双方初始序号。 |
| 拥塞控制 | Congestion Control | 把发送量限制在路径能承担的范围。常与接收端流控对照。 另见 [9](ch09-modern-networks.md)。 |
| 最大–最小公平性 | Max-Min Fairness | 活跃流同比增加，瓶颈满后锁定相关流，再做下一轮。 |
| 伪首部 | Pseudo Header | 供传输校验和使用的网络层信息组合，不作为传输段的一部分发送。 |
| 反码相加 | One's Complement Addition | 低 16 位加回高位进位，最终按规则取反。 |
| 确认号 | Acknowledgment Number | TCP 中 ACK 号为反向下一期待字节。ACK 标志决定字段是否有效。 |
| 最大段长 | Maximum Segment Size，MSS | 每个 TCP 段能携带的应用数据上限，不含首部。 |
| 选择确认 | Selective Acknowledgment，SACK | 在累计确认之外报告已收到的具体非连续区段。 |
| 快速重传 | Fast Retransmit | 经典 TCP 根据第三个符合条件的重复 ACK 补发当前缺失段。 |
| 往返时间 | Round-trip Time，RTT | 信号及其反馈的去回总历时，用于超时及拥塞估计。 另见 [7](ch07-application-layer.md)、[9](ch09-modern-networks.md)。 |
| Karn 算法 | Karn's Algorithm | 重传后的确认存在二义性，取样跳过，超时可退避。 |
| 持续计时器 | Persist Timer | 接收通告为零后安排窗口探测，避免丢失窗口重新打开的通告造成长等。 |
| 糊涂窗口综合症 | Silly Window Syndrome，SWS | 过小的通告或写入造成大量小段。可等足够窗口或合并小写入。 |
| Nagle 算法 | Nagle's Algorithm | 有未确认数据时合并小量写入，等确认或累计够大的数据再发。 |
| 初始序号 | Initial Sequence Number，ISN | TCP 两端各有自己的序号起点，SYN 会占用一个序号。 |
| 最长报文段寿命 | Maximum Segment Lifetime，MSL | 报文段在网络中可停留的最大时长，TIME_WAIT 常用 2MSL。 |
| 半连接 | Half-open Connection | 握手尚未完成时的连接状态。系统需控制对应资源。 另见 [8](ch08-network-security.md)。 |
| SYN 洪泛 | SYN Flood | 半连接资源耗尽风险。防御处置关注队列和完整握手比率。 |
| 慢启动 | Slow Start，SS | 从小窗口起按新 ACK 增长，一整 RTT 约翻倍。 |
| 拥塞避免 | Congestion Avoidance，CA | 经典整轮模型每个 RTT 大致增长 1 MSS。 |
| 加性增与乘性减 | Additive Increase Multiplicative Decrease，AIMD | 逐步增窗试探，拥塞后按比例减小，形成锯齿。 |
| 瓶颈带宽与往返传播时延 | Bottleneck Bandwidth and Round-trip Propagation Time，BBR | 估计路径瓶颈带宽和最小传播 RTT，再通过 BDP 管理在途量。 |
| 汇聚拥塞 | Incast | 大量同步到达的短流在同一汇聚口排队。 |
| 数据报拥塞控制协议 | Datagram Congestion Control Protocol，DCCP | 在不可靠数据报上提供连接管理和可协商的拥塞控制。 |
| 拥塞控制标识 | Congestion Control Identifier，CCID | 区分、协商 DCCP 各方向采用的拥塞控制机制。 |
| 子流 | Subflow | 多路径连接里各自具有传输状态的一条路径。 |
| 耦合拥塞控制 | Coupled Congestion Control | 多路径发送联动调节，以兼顾单流公平与路径容量。 |
| 队头阻塞（队首阻塞） | Head-of-Line Blocking，HOL Blocking | 前部缺失或等待，连带挡住后续数据。对照[路由器输入队列](ch05b-routing-ipv6.md#net05b-hol)和[应用接收的字节流](ch06-transport-layer.md#net06-stream)。 |
| QUIC 传输协议 | QUIC Transport | 基于 UDP，提供安全传输及连接内多流，支持经验证的路径变化。 |
| 连接标识符 | Connection ID | 用标识识别 QUIC 连接，地址或端口改变后可经验证继续。 |
| 包号 | Packet Number | QUIC 重发的数据可使用新的包号，原流内偏移保持。 |
| TCP 连接标志 | SYN / ACK / FIN / RST / PSH / URG | 分别辨认序号同步、ACK 字段有效、结束本方向、复位、推进交付、紧急指针有效。 |
| 接收窗口 | Receive Window，rwnd | 接收端通告可用缓冲，已在途部分占额度。 |
| 窗口比例因子 | Window Scale | 握手期间按方向商定，普通段给出的窗口字段乘 2 的比例因子次方。 |
| 慢启动门限 | Slow Start Threshold，ssthresh | 划分快速增长和线性增长的门限。丢失事件触发重设。 |
| 快速恢复 | Fast Recovery | Reno 在三次重复 ACK 后短时膨胀，收到推进 ACK 后回到门限。 |
| TCP Tahoe 与 Reno | TCP Tahoe ／  TCP Reno | 主要分辨三次重复 ACK 后回慢启动还是先快速恢复。 |
| 重传超时 | Retransmission Timeout，RTO | 课程 E+4D。在重传导致采样不明时结合退避。 |
| 往返时间样本、估计量及偏差 | SampleRTT / EstimatedRTT / DevRTT | 分别为一次测量、平滑平均与平滑偏差。 |
| 等待状态 | TIME_WAIT | 最终 ACK 发出一方通常保留状态 2MSL，处理延迟旧段及重复 FIN。 |
| 三次握手监听和收尾状态 | LISTEN / SYN_SENT / SYN_RCVD / ESTABLISHED / FIN_WAIT / CLOSE_WAIT / LAST_ACK / CLOSED | 用谁刚发出或收到哪类报文定位当前状态。 |
| 基于三次函数的拥塞控制 | CUBIC | 按上次拥塞后的时间探测位于上一工作点附近的窗口。 |
| 数据中心 TCP | Data Center TCP，DCTCP | 按 ECN 标记比例估计拥塞，再自适应地减窗。 |
| 多路径 TCP | Multipath TCP，MPTCP | 连接使用多个 TCP 子流，按整体字节序号重组。 |
| 按段差错恢复 | Loss Recovery | 维护未确认数据，按条件触发快速或超时重传。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 逻辑通信 | Logical Communication |
| 传输协议数据单元 | Transport Protocol Data Unit，TPDU |
| 传输服务原语 | Service Primitive |
| 阻塞 | Blocking |
| 回声 | Echo |
| 传输服务访问点 | Transport Service Access Point，TSAP |
| 网络服务访问点 | Network Service Access Point，NSAP |
| 熟知端口 | Well-known Port |
| 注册端口 | Registered Port |
| 动态或私有端口 | Dynamic or Private Port |
| 连接请求 | Connection Request，CR |
| 两军问题 | Two-army Problem |
| 不对称释放 | Asymmetric Release |
| 对称释放 | Symmetric Release |
| 释放请求 | Disconnect Request，DR |
| 网络能力 | Power |
| 显式反馈 | Explicit Feedback |
| 隐式反馈 | Implicit Feedback |
| 网络辅助拥塞控制 | Network-assisted Congestion Control |
| 端到端拥塞控制 | End-to-end Congestion Control |
| 基序号 | Send Base |
| 退避 | Backoff |
| 窗口探测 | Window Probe |
| 二分增窗 | Binary Increase Congestion Control，BIC |

## 7 应用层

[读本节对应的章节](ch07-application-layer.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 内容分发网络 | Content Delivery Network，CDN | 把内容副本放在不同位置的节点，按位置、负载等选服务点。 另见 [1](ch01-introduction.md)。 |
| 域名系统 | Domain Name System，DNS | 分布数据库与查询协议，常考递归、迭代、权威与缓存。 另见 [1](ch01-introduction.md)。 |
| 超文本传输协议 | HyperText Transfer Protocol，HTTP | 万维网应用传送请求、响应和对象的协议，应用语义无状态。 另见 [1](ch01-introduction.md)。 |
| 文件传输协议 | File Transfer Protocol，FTP | TCP 21 控制连接独立于数据连接。主动数据源端口常为 TCP 20。 另见 [1](ch01-introduction.md)。 |
| 客户/服务器 | Client/Server，C/S | 客户发起，服务器等候服务，两者可在同一物理主机。 |
| 浏览器/服务器 | Browser/Server，B/S | 以浏览器作客户，逻辑上分表现、业务处理、数据三层。 |
| 对等网络 | Peer-to-Peer，P2P | 节点可承担请求者和资源提供方。 另见 [9](ch09-modern-networks.md)。 |
| 循环服务 | iterative service | 服务进行中先处理一个客户，其他请求等待有机会被读。 |
| 并发服务 | concurrent service | 交叠服务不同客户。TCP 模型把监听与已连接套接字分开。 |
| 完整域名 | Fully Qualified Domain Name，FQDN | 从具体节点到根的完整域名，各标签以点分隔，根点书写时常省。 |
| 域 | domain | 一节点及其所有后代构成的子树。 |
| 区 | zone | 由一组权威服务器负责的实际数据范围。委派后可小于域。 |
| 委派 | delegation | 将子树的具体 DNS 数据交给子区，父区保留权威转介。 |
| 权威名字服务器 | authoritative name server | 能凭自己维护的区数据直接作权威回答。 |
| 递归解析器 | recursive resolver | 为用户查找最终结果，可以从缓存回答或继续问上游。 |
| 递归查询 | recursive query | 被问的一方负责给最终结果。 |
| 迭代查询 | iterative query | 被问的上游可返回下一站转介，由查询方继续查。 |
| 资源记录 | Resource Record，RR | 指定名字、类型、有效期和数据的 DNS 记录。 |
| 用户代理 | User Agent，UA | 用户编辑、发送、读信和管理邮箱时操作的程序。 |
| 传输代理 | Message Transfer Agent，MTA | 在邮件服务器之间转投邮件。 |
| 邮件交付代理 | Mail Delivery Agent，MDA | 将来信写入收件人的实际邮箱。 |
| 简单邮件传输协议 | Simple Mail Transfer Protocol，SMTP | 推送邮件，服务器间默认 TCP 25。 |
| 邮件传输信封 | envelope | 投递使用的路由信息，对应 MAIL FROM 与 RCPT TO。 |
| 多用途因特网邮件扩展 | Multipurpose Internet Mail Extensions，MIME | 规定邮件媒体类型、编码和多部分边界，可携带附件。 |
| 第三版邮局协议 | Post Office Protocol version 3，POP3 | 下载邮件的协议，认证、事务、更新三阶段，默认 TCP 110。 |
| 因特网邮件访问协议 | Internet Message Access Protocol，IMAP | 维护服务器端文件夹与邮件状态，默认 TCP 143。 |
| 统一资源定位符 | Uniform Resource Locator，URL | 给出定位资源的方案、主机等信息，常含端口和路径。 |
| 通用网关接口 | Common Gateway Interface，CGI | 规定 Web 服务器如何向外部程序提供请求输入并取得动态内容。 |
| 文档对象模型 | Document Object Model，DOM | 提供页面结构及内容的编程接口，用于更新网页内容。 |
| 无状态 | stateless | 每次 HTTP 请求具备处理该请求所需的协议语义，应用可另维持会话。 |
| 非持久连接 | non-persistent connection | 教学模型每个对象重新建 TCP，串行时至响应开始约 2 RTT。 |
| 持久连接 | persistent connection | 复用已有 TCP 连接，减少后续对象的连接建立开销。 |
| 回车换行 | Carriage Return and Line Feed，CRLF | HTTP/1.x 文本的行结束标记，空行区分首部与主体。 |
| 流 | stream | HTTP/2 的连接内逻辑通道，帧用流标识分组。 |
| 服务器推送 | server push | HTTP/2 可在已有请求上预告并传送有关资源。 |
| 浏览器缓存 | browser cache | 在用户侧保留副本供重用，过期时可按规则验证。 |
| 代理缓存 | proxy cache | 多个用户共用中间节点的缓存，命中能减少接入流量与时延。 |
| 原始服务器 | origin server | 提供权威原始资源的服务器，缓存未命中可能从它获取。 |
| 流媒体 | streaming media | 音视频边传边播，接收缓冲可抵消一部分到达抖动。 |
| 帧内编码帧（I 帧） | intra-coded frame | 单帧内编码，可作为播放和跳转后的解码起点。 |
| 预测帧（P 帧） | predictive frame | 利用先前参考帧及预测差异。 |
| 双向预测帧（B 帧） | bidirectionally predicted frame | 可利用显示顺序前后两侧参考帧。 |
| 实时流协议 | Real Time Streaming Protocol，RTSP | 建立会话与控制播放动作，媒体数据可另由 RTP 传送。 |
| 实时传输协议 | Real-time Transport Protocol，RTP | 携带实时媒体、序号和时间戳，应用据此重组与播放。 |
| 实时传输控制协议 | RTP Control Protocol，RTCP | 为 RTP 提供质量反馈和同步信息。 |
| 动态自适应 HTTP 流 | Dynamic Adaptive Streaming over HTTP，DASH | 清单列出可取的视频片段，客户端按网络与缓冲逐段选码率。 |
| 自适应码率 | Adaptive Bitrate，ABR | 根据吞吐和缓冲动态选择编码质量以权衡清晰度和卡顿。 另见 [9](ch09-modern-networks.md)。 |
| 可分级视频编码 | Scalable Video Coding，SVC | 基本层可独立解码，增强层增加清晰度或帧率。 |
| 服务器群 | server farm | 同一区域部署多台服务器，分担请求与处理负载。 |
| 跟踪器 | tracker | 提供正在交换分片的参与者信息。 |
| 分布式哈希表 | Distributed Hash Table，DHT | 多节点共同维护键到记录的索引，可用于找内容的对等节点。 另见 [9](ch09-modern-networks.md)。 |
| 网络虚拟终端 | Network Virtual Terminal，NVT | 把不同终端的本地字符表示转成共同格式，供 Telnet 传输。 |
| 控制连接 | control connection | 保持 FTP 会话，用来发命令、状态和续传位置。 |
| 数据连接 | data connection | 携带文件或目录数据，按操作建立并关闭。 |
| 主动模式 | Active Mode，PORT | FTP 中服务器主动发起数据连接。 |
| 被动模式 | Passive Mode，PASV | FTP 中客户端主动发起数据连接到服务器公布的端口。 |
| 简单文件传输协议 | Trivial File Transfer Protocol，TFTP | UDP 69 接受初始请求，默认 512 B 每块，块号确认与短块结束。 |
| 简单网络管理协议 | Simple Network Management Protocol，SNMP | 管理者读写代理变量，UDP 161 接请求，UDP 162 通常接通知。 |
| 管理信息库 | Management Information Base，MIB | 定义和组织可通过网络管理协议访问的对象。 |
| 管理信息结构 | Structure of Management Information，SMI | 规定管理对象如何命名、描述数据结构和类型。 |
| 对象标识符 | Object Identifier，OID | 对象树各级编号组成的标识，根编号不写入。 |
| 抽象语法记法一 | Abstract Syntax Notation One，ASN.1 | 描述抽象数据类型。与把值变成字节的编码规则分开。 |
| 基本编码规则 | Basic Encoding Rules，BER | ASN.1 值的一套编码规则，简例常由类型、长度和值组成。 |
| 轮询 | polling | 管理器定期主动问代理。频率影响响应速度和开销。 |
| 陷阱 | trap | 代理检测到事件后主动通知管理端。 |
| DNS 查询记录类型 | A / AAAA / CNAME / MX / NS / PTR / SOA / SRV / TXT | 分别辨认地址、别名、邮件交换、权威服务器、反向名称、区信息、服务位置与文本。 |
| DNS 存活时间 | DNS Time to Live，TTL | 资源记录缓存的剩余时间。与 IP 按跳减少的 TTL 区分。 |
| 国家地区与通用顶级域 | ccTLD / gTLD | 如 .cn 属前者，.com 属后者。 |
| 扩展邮件传输协议 | Extended SMTP，ESMTP | 用 EHLO 协商功能，包括认证、安全传输及内容适配。 |
| 网页邮件 | Webmail | 浏览器到邮件服务用 HTTP 或 HTTPS，服务器间投递仍用 SMTP。 |
| 多部分混合和可替代内容 | multipart/mixed ／  multipart/alternative | 前者同含正文与附件，后者给等效表现形式。 |
| 条件 GET | Conditional GET | 带修改时间或标签验证旧副本，未改时可返回 304。 |
| 实体标签 | Entity Tag，ETag | 对象版本验证材料，可配合 If-None-Match。 |
| 浏览器状态字段 | Cookie / Set-Cookie | 响应发 Set-Cookie，后续请求按范围携带 Cookie。 |
| 会话标识 | Session Identifier，SID | 服务器可据客户端标识找出会话状态。 |
| HTTP 首部压缩 | HPACK | HTTP/2 表示并压缩重复的头字段，便于减小开销。 |
| HTTP/2 二进制帧类型 | HEADERS / DATA / SETTINGS / RST_STREAM / PUSH_PROMISE / GOAWAY | 分别处理首部、主体、参数、流停止、推送与连接收尾。 |
| HTTP 安全通信 | HTTPS | HTTP 在安全传输上运行，通常用 TLS，常用端口 443。 |
| 远程终端协议 | Telnet | TCP 23 的历史远程终端服务，NVT 转换兼容格式。 |
| TFTP 读写请求与确认 | RRQ / WRQ / DATA / ACK / ERROR | 用操作码和块号区分请求、数据、进度和差错。 |
| 内容分发的对等文件交换 | BitTorrent | 交换分片并用跟踪器或 DHT 查找其他对等点。 |
| 最稀缺分片优先 | Rarest First | 在当前邻居中仍有来源的缺失分片里，优先请求持有者最少的。 |
| 互惠 | Tit-for-Tat | 下载节点优先给近期向自己传得快且需要自己分片的对等点分配上传机会。 |
| 异步局部网页更新 | Asynchronous JavaScript and XML，AJAX | 异步取数据，利用 DOM 局部改动展示。 |
| HTTP 方法与状态码 | GET / HEAD / POST / PUT / DELETE ／  HTTP Status Code | 方法表示请求动作。三位状态首位辨认响应类别。 |
| MPEG 音视频编码 | Moving Picture Experts Group，MPEG | 课程使用 I/P/B 帧及画面间预测说明压缩。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 消息 | message　另见 [1](ch01-introduction.md)。 |
| 推送 | push　另见 [5](ch05-network-layer.md)。 |
| 应用层协议 | application-layer protocol |
| 应用程序 | application |
| 应用进程 | application process |
| 域名标签 | label |
| 顶级域名 | Top-Level Domain，TLD |
| 根名字服务器 | Root Name Server |
| 顶级域名字服务器 | TLD name server |
| 本地域名服务器 | local DNS server |
| 域内邮箱名 | local-part |
| 域名 | domain name |
| 最后传递 | final delivery |
| 正文 | body |
| 万维网 | World Wide Web，WWW |
| URL 方案 | scheme |
| 超文本标记语言 | HyperText Markup Language，HTML |
| 层叠样式表 | Cascading Style Sheets，CSS |
| 可扩展标记语言 | Extensible Markup Language，XML |
| 实体主体 | entity body |
| 首部压缩 | header compression |
| 点播 | on-demand streaming |
| 直播 | live streaming |
| 实时交互 | real-time interaction |
| 图像组 | Group of Pictures，GOP |
| 网页实时通信 | Web Real-Time Communication，WebRTC |
| 媒体清单 | manifest |
| 断点续传 | resume transfer |
| 配置管理 | Configuration Management |
| 故障管理 | Fault Management |
| 性能管理 | Performance Management |
| 计费管理 | Accounting Management |
| 安全管理 | Security Management |
| 管理器 | manager |
| 被管设备与对象 | managed device/object |
| 代理 | agent |
| 变量绑定 | variable binding |

## 8 网络安全

[读本节对应的章节](ch08-network-security.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 保密性 | Confidentiality | 对未授权者保护消息内容。 |
| 完整性 | Integrity | 让篡改可检测并维护数据与操作的正确。 |
| 可用性 | Availability | 服务和数据能在需要时被合法用户使用。 |
| 可认证性 | Authenticity | 可核实实体身份或消息来源。 |
| 不可抵赖性 | Nonrepudiation | 有证据支持事后追溯行为的责任方。 |
| 安全机制经济性 | Economy of Mechanism | 安全机制保持简洁便于核验。 |
| 默认拒绝（课程作“默认不安全”） | Fail-Safe Defaults | 权限由明确的允许规则授予，未获批准时拒绝。 |
| 完备检查 | Complete Mediation | 在每次访问的实际边界执行必要检查。 |
| 可接受性 | Psychological Acceptability | 安全流程应让用户能够持续正确使用。 |
| 最小公度 | Least Common Mechanism | 尽量减少不同用户共享的机制，降低相互影响。 |
| 最小授权 | Least Privilege | 只授予当事人或进程履行职责所需权限。 |
| 特权分离 | Separation of Privilege | 要求独立条件或角色共同授权高风险操作。 |
| 高级持续性威胁 | Advanced Persistent Threat，APT | 长期、组织化的定向安全威胁。防御需跨系统监测与恢复。 |
| 窃听 | Eavesdropping | 未获许可观察通信内容或通信关系。 |
| 嗅探 | Sniffing | 观察实际可见的网络流量，运维条件下可用于授权诊断。 |
| 中间人 | Man-in-the-Middle，MITM | 中间第三方介入原双方的通信，防护重点包含端点身份验证。 |
| 拒绝服务 | Denial of Service，DoS | 让合法访问因资源或系统故障而得不到服务。 |
| 分布式拒绝服务 | Distributed Denial of Service，DDoS | 分布式来源造成的拒绝服务，缓解通常需上下游联动。 |
| 反射与放大 | Reflection and Amplification | 源身份未核实的情况下异常响应被导向其他节点，响应量还可能放大。 |
| 对称密码 | Symmetric Cipher | 加解密端共享秘密，适合大批量数据处理。 |
| 数据加密标准 | Data Encryption Standard，DES | 历史对称分组算法，记 Feistel 结构与块长。今天学习其原理。 |
| 高级加密标准 | Advanced Encryption Standard，AES | 128 bit 分组，对应 128/192/256 bit 密钥，按字节轮变换。 |
| S 盒 | Substitution Box | 由给定规则或表做非线性代换。 |
| 公钥密码 | Public-Key Cryptography | 使用相关的公开与保密密钥对。应区分加解密和签名验证。 |
| 快速模幂 | Square-and-Multiply | 按指数的二进制逐级平方并乘选中项，再依模取余。 |
| 椭圆曲线密码 | Elliptic Curve Cryptography，ECC | 在选定椭圆曲线点上定义运算，倍点与标量乘须在指定域中计算。 |
| 无穷远点 | Point at Infinity | 点群的加法单位元。 |
| 椭圆曲线离散对数问题 | Elliptic Curve Discrete Logarithm Problem，ECDLP | 给定基点及其某个倍点，求标量的困难问题。 |
| 密码散列 | Cryptographic Hash | 把数据映射为摘要，在文件完整性、消息认证等设计中使用。 |
| 消息认证码 | Message Authentication Code，MAC | 用共享秘密生成、校验消息的认证值，与第 4 章介质访问控制同缩写。 |
| 数字签名 | Digital Signature | 私钥签名、公钥验证，验证者须能信任对应公钥。 |
| 公钥证书 | Public-Key Certificate，PKC | 把身份和公钥等通过认证机构签名关联。 |
| 抗第二原像 | Second-Preimage Resistance | 给定原消息，难找到摘要一样的第二条消息。 |
| 抗碰撞 | Collision Resistance | 难找到任意两条同摘要的不同消息。 |
| 抗原像 | Preimage Resistance | 给定摘要，难找到能产生它的输入。 |
| 带密钥散列消息认证码 | Hash-Based Message Authentication Code，HMAC | 共享密钥与散列按特定结构组成消息认证码。 |
| 公钥基础设施 | Public Key Infrastructure，PKI | 证书签发、验证、分发及撤销等信任机制的组合。 |
| 认证机构 | Certification Authority，CA | 签发证书的受信方，信任由证书链与根锚建立。 |
| 证书撤销列表 | Certificate Revocation List，CRL | 列出有效期内已被撤销的证书，验证时还要检查其他条件。 |
| 混合加密 | Hybrid Encryption | 用公钥机制保护会话密钥，以对称机制保护消息。 |
| 优良保密协议 | Pretty Good Privacy，PGP | 为电子邮件等提供加密、签名与公钥信任机制。 |
| 安全多功能互联网邮件扩展 | Secure/Multipurpose Internet Mail Extensions，S/MIME | 用 MIME 和证书相关机制保护电子邮件。 |
| SQL 注入 | SQL Injection | 产生于输入和查询结构边界失守。参数绑定并配合访问控制。 |
| 跨站脚本 | Cross-Site Scripting，XSS | 应用把不可信内容交浏览器当活动内容执行。按使用语境输出编码。 |
| 内容安全策略 | Content Security Policy，CSP | 页面声明允许的内容来源、嵌入关系等，提供分层防御。 |
| 点击劫持 | Clickjacking | 误把界面上的点击导向别的操作。控制页面嵌入权限。 |
| 传输层安全协议 | Transport Layer Security，TLS | 在网络通信中提供加密、身份认证和完整性等保护。 |
| 密钥派生函数 | Key Derivation Function，KDF | 从已协商秘密和上下文等材料导出所需密钥。 |
| 带关联数据的认证加密 | Authenticated Encryption with Associated Data，AEAD | 同时处理密文认证、加密及需绑定但不加密的关联数据。 |
| IP 安全协议体系 | Internet Protocol Security，IPsec | 网络层上的一组保护协议，可结合安全关联使用。 |
| 鉴别首部 | Authentication Header，AH | 提供认证与完整性等，不对载荷加密。 |
| 封装安全有效载荷 | Encapsulating Security Payload，ESP | 可保护所封装数据的机密性和完整性，按所选机制决定能力。 |
| 安全关联 | Security Association，SA | 表达一个方向的保护算法、密钥和参数。 |
| 传输模式 | Transport Mode | IPsec 保留原 IP 头在外，保护相应的上层或载荷部分。 |
| 隧道模式 | Tunnel Mode | 将原 IP 数据报作为新的封装处理，再用外层地址转发。 |
| 对等实体同时认证 | Simultaneous Authentication of Equals，SAE | WPA3 个人模式中用于基于密码的相互认证式协商。 |
| 机会性无线加密 | Opportunistic Wireless Encryption，OWE | 为开放无线接入提供链路加密，与网络身份认证是不同目的。 |
| 防火墙 | Firewall，FW | 在划定边界依流量规则执行允许或拒绝。 |
| 访问控制列表 | Access Control List，ACL | 按来源、目的、协议、端口、方向等表达访问条件。 |
| 状态检测 | Stateful Inspection | 结合连接上下文判定数据是否符合策略。 |
| 入侵检测系统 | Intrusion Detection System，IDS | 收集事件以发现和告警，旁路部署通常不直接承载业务流。 |
| 网络型入侵检测系统 | Network IDS，NIDS | 观察网络流量和相关事件。 |
| 主机型入侵检测系统 | Host IDS，HIDS | 观察主机日志、文件、进程等事件。 |
| 误用检测 | Misuse Detection | 用已知威胁模式匹配已有规则，可能漏掉新模式。 |
| 异常检测 | Anomaly Detection | 对比正常基线发现异常偏差，可能误判新的正常行为。 |
| 误报 | False Positive | 把正常事件判为异常。 |
| 漏报 | False Negative | 未检出实际发生的异常。 |
| 入侵防御系统 | Intrusion Prevention System，IPS | 常在通信路径上根据策略及时阻断可疑流量。 |
| Web 应用防火墙 | Web Application Firewall，WAF | 检查 HTTP 应用语义并执行相应的保护策略。 |
| 沙盒 | Sandbox | 限制程序可接触资源和能做的操作。 |
| 蜜罐 | Honeypot | 诱导可疑交互并收集授权观察记录，需与真实业务隔离。 |
| 量子密钥分发 | Quantum Key Distribution，QKD | 利用量子态及相应经典通信形成共有密钥材料。 |
| 应急响应 | Incident Response | 发现事件后确认影响、遏制、修复、恢复并复盘。 |
| 风险评估 | Risk Assessment | 结合资产、威胁、弱点和影响确定保护优先级。 |
| Feistel 网络 | Feistel Network | 用轮函数改一半数据并交换。逆序轮密钥可解密。 |
| 电码本、密码分组链接、计数器模式 | ECB / CBC / CTR | 分组密码的不同组织方式。题中说明是否有链式依赖或计数器。 |
| RSA 公钥密码 | Rivest–Shamir–Adleman，RSA | 先求 n、φ(n) 及逆元，再按场景做模幂。 |
| 迪菲–赫尔曼密钥协商 | Diffie–Hellman，D-H | 从交换公开量构造共同秘密，认证另处理。 |
| 减少半连接占用的验证机制 | SYN Cookies | 回复带可验证信息，握手验证后再分配较完整状态。 |
| 安全哈希算法 | Secure Hash Algorithm，SHA | 密码散列算法族，应结合安全目标及具体算法判断。 |
| 国密常见算法 | SM1 / SM2 / SM3 / SM4 / SM7 / SM9 / ZUC | 按对称分组、椭圆曲线、散列、标识密码或流密码辨析用途。 |
| 成对主密钥、成对临时密钥 | Pairwise Master Key，PMK ／  Pairwise Transient Key，PTK | 分别为无线认证密钥材料及从相关材料派生的会话密钥。 |
| 有线等效保密、Wi-Fi 保护接入 | WEP / WPA / WPA2 / WPA3 | 按代际、认证方式和数据保护机制区分。WEP 为历史方案。 |
| 临时密钥完整性协议 | Temporal Key Integrity Protocol，TKIP | WPA 时代的过渡保护机制。 |
| 计数器模式与消息认证码协议 | Counter Mode with CBC-MAC Protocol，CCMP | 本节以 AES-CCMP 说明 WPA2 的数据保护。 |
| 临时随机量 | Nonce | 提供新鲜性，帮助把验证绑定到本次会话。 |
| TLS 早期数据 | TLS Early Data，0-RTT | 已满足条件的恢复连接可提交早期数据，应用需考虑重放风险。 |
| 量子分发的基筛选 | BB84 Basis Sifting | 对照双方选基并保留一致位置，后续还要检测和处理误差。 |
| 无线接入认证 | IEEE 802.1X | 本节区分终端、接入点和认证服务器的职责。 |
| 防火墙处理框架 | Netfilter / iptables | 区分内核处理框架和配置界面，按本机输入与转发选检查点。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 可控性 | Controllability |
| 开放设计 | Open Design |
| 欺骗 | Spoofing |
| 震网 | Stuxnet |
| 明文 | Plaintext |
| 密钥 | Key |
| 密文 | Ciphertext |
| 混淆 | Confusion |
| 扩散 | Diffusion |
| 分组密码 | Block Cipher |
| 国际数据加密算法 | International Data Encryption Algorithm，IDEA |
| 乘加 | Multiply–Add，MA |
| 字节代换 | ByteSub |
| 行移位 | ShiftRow |
| 列混合 | MixColumn |
| 轮密钥加 | AddRoundKey |
| 分组运行模式 | Block Cipher Mode |
| 欧拉函数 | Euler’s Totient Function |
| 中国剩余定理 | Chinese Remainder Theorem，CRT |
| 倍加法 | Double-and-Add |
| 基点 | Base Point |
| 端实体 | End Entity |
| 注册机构 | Registration Authority，RA |
| 祖冲之算法 | ZUC |
| XML 外部实体 | XML External Entity，XXE |
| 网页挂马 | Compromised Web Content |
| 安全套接字层 | Secure Sockets Layer，SSL |
| 主秘密 | Master Secret，MS |
| 早期数据 | Early Data |
| 互联网密钥交换 | Internet Key Exchange，IKE |
| 安全参数索引 | Security Parameters Index，SPI |
| 认证服务器 | Authentication Server，AS |
| 计算机病毒 | Computer Virus |
| 蠕虫 | Worm |
| 木马 | Trojan Horse |
| 后门 | Backdoor |
| 勒索软件 | Ransomware |
| 特征码检测 | Signature-Based Detection |
| 行为监测 | Behavior Monitoring |
| 启发式 | Heuristics |
| 虚拟环境分析 | Virtualized Analysis |
| 包过滤 | Packet Filtering |
| 应用代理 | Application Proxy |
| 统一威胁管理 | Unified Threat Management，UTM |
| 下一代防火墙 | Next-Generation Firewall，NGFW |
| 虚拟机 | Virtual Machine，VM |
| 量子 | Quantum |
| 量子密码 | Quantum Cryptography |
| 资产 | Asset |
| 威胁 | Threat |
| 弱点 | Vulnerability |

## 9 新型网络与技术

[读本节对应的章节](ch09-modern-networks.md)

| 中文 | 英文与缩写 | 关键含义 |
| --- | --- | --- |
| 物联网 | Internet of Things，IoT | 借标识、传感与网络将物理对象及其数据接入应用。 |
| 射频识别 | Radio Frequency Identification，RFID | 无线电方式识别标签，涉及读写器、标签及其标识。 |
| 近场通信 | Near Field Communication，NFC | 很短距离的无线交互，常用于贴近设备的读写。 |
| 窄带物联网 | Narrowband Internet of Things，NB-IoT | 面向少量业务数据和低功耗终端的窄带接入。 |
| 增强移动宽带 | Enhanced Mobile Broadband，eMBB | 5G 业务类别中强调更高容量和更丰富的移动宽带。 |
| 超可靠低时延通信 | Ultra-Reliable Low-Latency Communications，uRLLC | 5G 业务类别中强调可靠性及低时延。 |
| 海量机器类通信 | Massive Machine Type Communications，mMTC | 5G 业务类别中强调大量设备连接。 |
| 数字孪生 | Digital Twin | 用数字对象映射设备或过程，结合观测用于分析和改进。 |
| 可编程逻辑控制器 | Programmable Logic Controller，PLC | 接收现场信号并按控制逻辑驱动工业设备。 |
| 时间敏感网络 | Time-Sensitive Networking，TSN | 以时间同步、调度等机制让关键以太网流量满足时序要求。 |
| 内容名 | Content Name | 以内容声明所需数据，区别于以主机地址定位。 |
| 兴趣包 | Interest Packet | 请求获取给定名字的内容。 |
| 数据包 | Data Packet | 返回名字匹配的内容及相应数据。 |
| 内容存储 | Content Store，CS | 命名数据路由器的缓存，命中可就地答复。 |
| 待定兴趣表 | Pending Interest Table，PIT | 记录哪些接口在等某项内容，使数据沿待定记录回送。 |
| 北向接口 | Northbound Interface | 应用向控制器表达网络需求和取得网络服务信息。 |
| 东西向接口 | East–West Interface | 控制器之间交换状态或协调控制。 |
| 南向接口 | Southbound Interface | 控制器与转发设备交互，配置和获取数据面状态。 |
| 监督学习 | Supervised Learning | 用已标注的数据学习预测或分类。 |
| 无监督学习 | Unsupervised Learning | 从未标注的数据中寻找分组或结构。 |
| 强化学习 | Reinforcement Learning，RL | 依状态、行动与奖励改进决策。 |
| 用户体验质量 | Quality of Experience，QoE | 用画质、卡顿、起播等衡量用户实际体验。 |
| 拥塞窗口 | Congestion Window，CWND | TCP 等发送端限制在途数据的拥塞控制变量。 |
| 主动队列管理 | Active Queue Management，AQM | 在排队严重之前通过主动标记或丢弃影响反馈。 |
| 流量矩阵 | Traffic Matrix | 表示各源到各目的之间的业务量，用于规划和预测。 |
| 创世区块 | Genesis Block | 区块链的第一个区块。 |
| 区块链 | Blockchain | 将区块按序连接并在网络中维护的记录结构。 |
| 散列 | Hash | 把输入映射到定长摘要。安全语境还要看抗原像与抗碰撞等要求。 |
| 共识 | Consensus | 在多个参与方之间形成可接受的状态或顺序。 |
| 去中心化应用 | Decentralized Application，DApp | 借助分布式运行机制提供应用功能。 |
| 传染式传播 | Gossip | 参与者把收到的信息继续转发给部分对等点。 |
| 最终一致性 | Eventual Consistency | 停止发生新更新且信息能继续传播后，各处状态趋于一致。 |
| 日食隔离 | Eclipse | 一个节点的对等连接被不可信一侧控制而陷入隔离。治理关注对等来源多样性与监测。 |
| 网络测量 | Network Measurement | 通过观测表征网络路径、性能、流量和事件。 |
| 主动测量 | Active Measurement | 发出已知探针，观察其经网络后的结果。 |
| 被动测量 | Passive Measurement | 使用已有流量或事件记录进行观测。 |
| 逐跳带宽 | Per-Hop Bandwidth | 路径上某一段链路各自可承载的速率。 |
| 瓶颈带宽 | Bottleneck Bandwidth | 路径中约束端到端速率的最窄一段所对应的带宽。 |
| 可用带宽 | Available Bandwidth | 当前业务下尚能分配给新增流量的空间，随占用变化。 |
| 流量信息导出 | IP Flow Information Export，IPFIX | 用规定的记录与导出方式汇集流统计。 |
| 流量镜像 | Traffic Mirroring | 复制选定网络流量供经授权设备分析。 |
| 命名数据网络 | Named Data Networking，NDN | 兴趣按名查找，数据沿相应待定兴趣记录返回。 |
| 物联网感知、网络、应用架构 | IoT Perception / Network / Application Layers | 分别识别采集、互联和行业数据使用。 |
| 工业互联网业务系统 | ERP / MES / SCM / CRM | 分别对应资源计划、制造执行、供应链与客户关系。 |
| 数据平面的可编程语言 | Programming Protocol-Independent Packet Processors，P4 | 用于表达解析、分类、匹配和动作等数据面处理。 |
| 内容转发信息库 | Forwarding Information Base，FIB | NDN 中按名字前缀为兴趣选出口，和 IP 前缀表用途类比。 |
| 分布式哈希检索 | Kademlia | 分布式索引的一种组织方式。按标识距离走向更接近键的节点。 |
| 网络测量协议或工具示例 | Ping / Traceroute / SNMP / NetFlow | 分别注意探针应答、逐跳发现、管理变量与流统计。 |

### 中英检索

| 中文 | 英文与缩写 |
| --- | --- |
| 电子产品代码 | Electronic Product Code，EPC |
| 感知层 | Perception Layer |
| 机器间通信 | Machine-to-Machine，M2M |
| 基础设施即服务 | Infrastructure as a Service，IaaS |
| 平台即服务 | Platform as a Service，PaaS |
| 软件即服务 | Software as a Service，SaaS |
| 自动识别 | Automatic Identification，Auto-ID |
| 工业互联网 | Industrial Internet |
| 信息技术网络 | Information Technology，IT |
| 运营技术网络 | Operational Technology，OT |
| 工业互联网产业联盟 | Alliance of Industrial Internet，AII |
| 现场总线 | Fieldbus |
| 工业以太网 | Industrial Ethernet |
| 分散控制系统／现场总线控制系统 | Distributed Control System，DCS ／ Fieldbus Control System，FCS |
| 人机界面 | Human–Machine Interface，HMI |
| 数据采集与监视控制 | Supervisory Control and Data Acquisition，SCADA |
| 企业资源计划 | Enterprise Resource Planning，ERP |
| 制造执行系统 | Manufacturing Execution System，MES |
| 供应链管理 | Supply Chain Management，SCM |
| 客户关系管理 | Customer Relationship Management，CRM |
| 未来互联网体系结构 | Future Internet Architecture，FIA |
| 基础设施层 | Infrastructure Layer |
| 匹配 | Match |
| 动作 | Action |
| 统计 | Stats |
| 异步优势行动者–评论家 | Asynchronous Advantage Actor–Critic，A3C |
| 有向无环图 | Directed Acyclic Graph，DAG |
| 图神经网络 | Graph Neural Network，GNN |
| 离线模仿学习 | Imitation Learning |
| 长短期记忆网络 | Long Short-Term Memory，LSTM |
| 集中式 | Centralized |
| 纯分布式 | Pure Distributed |
| 混合式 | Hybrid |
| 结构化 | Structured |
| K 桶 | K-bucket |
| 美国国家科学基金会 | National Science Foundation，NSF |
| 性能指标工作组 | IP Performance Metrics Working Group，IPPM-WG |
| 主动测量项目 | Active Measurement Project，AMP |
| 全流量分析 | Full Traffic Analysis |
| 流量采样 | Traffic Sampling |
