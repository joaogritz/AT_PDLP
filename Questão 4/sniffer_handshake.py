from scapy.all import sniff, IP, TCP

PORTA_SERVIDOR = 9000
INTERFACE = None  # None = interface padrão. Para testar na mesma máquina (Linux), use "lo"

handshake = {}  # guarda o que foi visto em cada etapa
vistos = set()  # na interface loopback cada segmento aparece duas vezes


def exibir_segmento(etapa, pkt):
    tcp = pkt[TCP]
    print(f"\n[{etapa}] {pkt[IP].src}:{tcp.sport} -> {pkt[IP].dst}:{tcp.dport}")
    print(f"  Flags: {tcp.flags}  |  Seq: {tcp.seq}  |  Ack: {tcp.ack}  |  Janela: {tcp.window}")
    if tcp.options:
        print(f"  Opções TCP: {tcp.options}")


def analisar_pacote(pkt):
    tcp = pkt[TCP]
    chave = (str(tcp.flags), tcp.seq, tcp.ack)
    if chave in vistos:
        return
    vistos.add(chave)
    opcoes = dict(tcp.options)

    if tcp.flags == "S":  # 1º: cliente pede conexão e anuncia seu MSS
        handshake["mss_cliente"] = opcoes.get("MSS")
        handshake["timestamp_cliente"] = "Timestamp" in opcoes
        handshake["seq_cliente"] = tcp.seq
        exibir_segmento("1/3 SYN", pkt)

    elif tcp.flags == "SA" and "seq_cliente" in handshake:  # 2º: servidor aceita e anuncia o dele
        handshake["mss_servidor"] = opcoes.get("MSS")
        handshake["timestamp_servidor"] = "Timestamp" in opcoes
        handshake["seq_servidor"] = tcp.seq
        exibir_segmento("2/3 SYN-ACK", pkt)
        print(f"  Ack = Seq do cliente + 1 -> {handshake['seq_cliente']} + 1 = {tcp.ack}")

    elif tcp.flags == "A" and "seq_servidor" in handshake \
            and tcp.ack == handshake["seq_servidor"] + 1:  # 3º: cliente confirma
        handshake["concluido"] = True
        exibir_segmento("3/3 ACK", pkt)
        print(f"  Ack = Seq do servidor + 1 -> {handshake['seq_servidor']} + 1 = {tcp.ack}")


def handshake_concluido(pkt):
    return handshake.get("concluido", False)


def exibir_mss():
    mss_cliente = handshake.get("mss_cliente")
    mss_servidor = handshake.get("mss_servidor")
    print("\n--- MSS (Maximum Segment Size) ---")
    print(f"MSS anunciado pelo cliente (SYN):     {mss_cliente} bytes")
    print(f"MSS anunciado pelo servidor (SYN-ACK): {mss_servidor} bytes")
    if mss_cliente and mss_servidor:
        # Cada lado envia segmentos de no máximo o MSS que o OUTRO anunciou;
        # na prática, os dois acabam usando o menor dos dois valores
        mss = min(mss_cliente, mss_servidor)
        print(f"MSS usado na troca de dados: {mss} bytes")
        print(f"(MTU estimada = MSS + 20 bytes de cabeçalho IP + 20 de TCP = {mss + 40} bytes)")
        if handshake["timestamp_cliente"] and handshake["timestamp_servidor"]:
            # Com a opção Timestamp ativa, todo segmento leva 12 bytes a mais de cabeçalho
            print(f"Os dois lados ativaram Timestamp: cada segmento carrega até {mss - 12} bytes de dados")


print(f"Aguardando o three-way handshake na porta {PORTA_SERVIDOR} (até 60 segundos)...")
sniff(iface=INTERFACE, filter=f"tcp port {PORTA_SERVIDOR}", prn=analisar_pacote,
      stop_filter=handshake_concluido, timeout=60, store=False)

if handshake.get("concluido"):
    print("\nThree-way handshake concluído! Conexão estabelecida.")
    exibir_mss()
else:
    print("\nHandshake não capturado. Confira a interface, a porta e se o cliente foi executado.")
