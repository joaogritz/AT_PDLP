# Cliente TCP: o connect() dispara o three-way handshake capturado pelo sniffer
import socket

#HOST = "127.0.0.1"  # Na mesma máquina o MSS fica enorme (MTU da interface loopback)
HOST = "192.168.15.6"  # Endereço IP do servidor na rede local
PORTA = 9000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
    cliente.connect((HOST, PORTA))
    # Confirma pelo sistema operacional o MSS que o sniffer calculou
    if hasattr(socket, "TCP_MAXSEG"):
        mss = cliente.getsockopt(socket.IPPROTO_TCP, socket.TCP_MAXSEG)
        print(f"MSS informado pelo sistema operacional: {mss} bytes")
    cliente.sendall("Olá servidor!".encode("utf-8"))
    print(cliente.recv(1024).decode("utf-8"))
