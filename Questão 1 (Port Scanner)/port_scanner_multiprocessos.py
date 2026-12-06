import socket
import ipaddress
import subprocess
import multiprocessing
import time

rede = "192.168.0.0/24"
portlist = [20, 21, 22, 23, 25, 53, 80, 110, 443]

def host_ativo(ip):
    r = subprocess.run(["ping", "-c", "1", "-W", "1", ip],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0

def varrer_host(ip):
    abertas = []
    for port in portlist:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.3)
            if sock.connect_ex((ip, port)) == 0:
                abertas.append(port)
    return abertas

def tarefa(ip):
    if host_ativo(ip):
        print(f"{ip}: ativo, portas abertas {varrer_host(ip)}")

if __name__ == "__main__":
    inicio = time.time()

    ips = [str(host) for host in ipaddress.ip_network(rede).hosts()]
    with multiprocessing.Pool(50) as pool:
        pool.map(tarefa, ips)

    fim = time.time()
    print(f"\nTempo total: {fim - inicio:.2f} segundos")