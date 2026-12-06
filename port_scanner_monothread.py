import socket
import ipaddress
import subprocess
import platform

rede = "192.168.0.0/24"
portlist = [20, 21, 22, 23, 25, 53, 80, 110, 443]

def host_ativo(ip):
    if platform.system() == "Windows":
        cmd = ["ping", "-n", "1", "-w", "500", ip]
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="ignore")
    return "ttl=" in r.stdout.lower()

def varrer_host(ip):
    abertas = []
    for port in portlist:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.3)
            if sock.connect_ex((ip, port)) == 0:
                abertas.append(port)
    return abertas

for host in ipaddress.ip_network(rede).hosts():
    ip = str(host)
    if host_ativo(ip):
        print(f"{ip}: ativo, portas abertas {varrer_host(ip)}")