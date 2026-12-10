# Servidor TCP simples: aceita uma conexão, lê a mensagem e responde
import socket

HOST = "0.0.0.0"
PORTA = 9000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen(1)
    print(f"Servidor aguardando em {HOST}:{PORTA}...")
    while True:
        # O accept() só retorna depois que o three-way handshake termina
        conn, addr = servidor.accept()
        with conn:
            print(f"Conectado com {addr}")
            mensagem = conn.recv(1024).decode("utf-8")
            print(f"Mensagem recebida: {mensagem}")
            conn.sendall(f"Servidor recebeu: {mensagem}".encode("utf-8"))
