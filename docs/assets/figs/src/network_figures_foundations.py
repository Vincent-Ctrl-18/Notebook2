"""Generate bit-position, sequence-window and cryptography teaching diagrams."""

from network_figures import BLUE, GOLD, GREEN, INK, PALE, PINK, RED, TEAL, Diagram


def selective_repeat():
    diagram = Diagram("net03-sr-window-wrap", "选择重传：ACK 全丢后旧 0 帧重来", 315)
    outlines = [(5, 76), (4, 183)]
    for count, top in outlines:
        diagram.label(25, top + 26, f"W = {count}", anchor="start", weight=700)
        for column, name, slots in (
            (113, "发送端仍等待旧窗的 ACK", list(range(count))),
            (435, "接收端已推进下一窗", [(count + i) % 8 for i in range(count)]),
        ):
            diagram.label(column + 130, top - 9, name, size=15)
            for i, value in enumerate(slots):
                danger = column > 400 and value < count
                diagram.box(column + i * 54, top, 50, 39, str(value),
                            PINK if danger else GREEN if column > 400 else PALE)
        diagram.line(173, top + 57, 696, top + 57, arrow=True, color=RED if count == 5 else TEAL)
        diagram.label(435, top + 82, "重传的 0 命中新窗，可能被当成新帧" if count == 5
                      else "重传的 0 不在接收窗内，只能按旧帧处理", color=RED if count == 5 else TEAL)
    diagram.label(380, 299, "序号 0–7 按模 8 排成环。接收窗能前移，发送窗要等确认才能前移。", size=14)
    diagram.write()


def hamming():
    diagram = Diagram("net03-hamming-coverage", "海明码：用位置编号的二进制位选择校验组", 278)
    for i in range(1, 16):
        x = 128 + (i - 1) * 40
        diagram.box(x, 58, 38, 32, str(i), GOLD if i in (1, 2, 4, 8) else PALE)
        if i == 7:
            diagram.rect(x, 58, 38, 174, "none", stroke=RED)
        for j, weight in enumerate((1, 2, 4, 8)):
            y = 109 + j * 34
            if i == 1:
                diagram.label(22, y + 12, f"权重 {weight}", anchor="start", size=15)
            if i & weight:
                diagram.dot(x + 19, y + 8, color=RED if i == 7 else TEAL, radius=6)
    diagram.label(380, 251, "黄色位置 1、2、4、8 用于校验；其他列承载数据。", size=15)
    diagram.label(380, 272, "位置 7 = 0111。一位翻转会使三个有红点的校验组失败，权重和为 7。", size=14)
    diagram.write()


def security():
    diagram = Diagram("net08-cbc-tls-overview", "CBC 链接分组，TLS 握手建立通信密钥", 512)
    for x, first in ((29, True), (393, False)):
        diagram.label(x + 159, 65, "CBC 加密" if first else "CBC 解密", weight=700, color=BLUE)
        labels = ("Pᵢ ⊕ Cᵢ₋₁", "加密 Eₖ", "Cᵢ") if first else ("Cᵢ", "解密 Dₖ", "结果 ⊕ Cᵢ₋₁")
        for i, label in enumerate(labels):
            diag_x = x + i * 114
            diagram.box(diag_x, 82, 99, 35, label, GREEN if i == 1 else PALE)
            if i < 2:
                diagram.line(diag_x + 100, 99, diag_x + 113, 99, arrow=True)
        diagram.label(x + 159, 139, "前一密文还要传给后一组" if first else "最后得 Pᵢ，需要前一密文", size=14)
    diagram.label(380, 168, "第一组中 C₀ 由初始化向量 IV 提供。CBC 模式本身不做来源认证。", size=14)
    diagram.line(29, 188, 731, 188, color="#a5b9c9", width=1)
    diagram.label(380, 217, "TLS 1.3 完整握手（服务器证书认证）", weight=700, color=BLUE)
    left, right = 89, 671
    for x, title in ((left, "Alice 的客户端"), (right, "银行服务器")):
        diagram.box(x - 67, 237, 134, 34, title)
        diagram.line(x, 275, x, 485, dash=True, color="#829bad", width=1)
    steps = [
        (left, right, 301, "ClientHello：支持的参数与客户端密钥共享值"),
        (right, left, 344, "ServerHello：选定参数与服务器密钥共享值"),
        (right, left, 389, "受握手密钥保护的证书、身份证明与 Finished"),
        (left, right, 462, "验证通过后发客户端 Finished 和受保护的应用请求"),
    ]
    for start, end, y, label in steps:
        diagram.line(start, y, end, y + 9, color=BLUE, arrow=True)
        diagram.label(380, y - 5, label, size=15)
    diagram.label(380, 421, "共享秘密与握手上下文 → 密钥；证书绑定公钥和站点身份", color=TEAL, size=15)
    diagram.label(380, 499, "TLS 1.3 的记录使用认证加密。CBC 只用于理解课件中的分组模式及旧式协议。", size=14)
    diagram.write()


if __name__ == "__main__":
    selective_repeat()
    hamming()
    security()
