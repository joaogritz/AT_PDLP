import socket

HOST, PORTA = "192.168.15.6", 8080

if __name__ == "__main__":
    try:
        print(f"Conectando (sem TLS) a {HOST}:{PORTA} ...")
        with socket.create_connection((HOST, PORTA), timeout=10) as sock:
            requisicao = f"GET / HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n"
            sock.sendall(requisicao.encode("utf-8"))
            resposta = bytearray()
            while True:
                dados = sock.recv(4096)
                if not dados:
                    break
                resposta.extend(dados)
        print("\nResposta recebida do servidor:")
        print(resposta.decode("utf-8", errors="ignore"))
    except socket.timeout as ex:
        print(f"Erro: timeout ({ex})")
    except socket.error as ex:
        print(f"Erro de Socket/Conexão: {ex}")