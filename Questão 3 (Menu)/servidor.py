import json
import socket
import time

import psutil

HOST, PORTA = "0.0.0.0", 9999


def obter_cpus():
    return {
        "nucleos_fisicos": psutil.cpu_count(logical=False),
        "nucleos_logicos": psutil.cpu_count(),
        "frequencia_mhz": round(psutil.cpu_freq().current),
        "uso_por_nucleo": psutil.cpu_percent(interval=1, percpu=True),
    }


def obter_memoria():
    ram = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "ram_total": ram.total, "ram_usada": ram.used, "ram_percent": ram.percent,
        "virtual_total": swap.total, "virtual_usada": swap.used, "virtual_percent": swap.percent,
    }


def obter_discos():
    discos = []
    for particao in psutil.disk_partitions():
        try:
            uso = psutil.disk_usage(particao.mountpoint)
        except OSError:  # ex.: drive de DVD vazio
            continue
        discos.append({"dispositivo": particao.device, "total": uso.total,
                       "usado": uso.used, "percent": uso.percent})
    return discos


def obter_processos():
    processos = [p.info for p in psutil.process_iter(["pid", "name", "memory_percent"])]
    processos.sort(key=lambda p: p["memory_percent"] or 0, reverse=True)
    return {"total": len(processos), "top_memoria": processos[:10]}


def obter_top_cpu():
    processos = [p for p in psutil.process_iter(["pid", "name"])
                 if p.info["name"] != "System Idle Process"]
    # A primeira chamada de cpu_percent() só inicia a medição (sempre retorna 0)
    for p in processos:
        try:
            p.cpu_percent()
        except psutil.Error:
            pass
    time.sleep(1)

    nucleos = psutil.cpu_count()
    resultado = []
    for p in processos:
        try:
            # psutil soma todos os núcleos; dividir dá o % da CPU inteira
            resultado.append({**p.info, "cpu": round(p.cpu_percent() / nucleos, 1)})
        except psutil.Error:
            pass
    resultado.sort(key=lambda p: p["cpu"], reverse=True)
    return resultado[:5]


def obter_redes():
    redes = []
    for nome, enderecos in psutil.net_if_addrs().items():
        ipv4 = [e.address for e in enderecos if e.family == socket.AF_INET]
        if ipv4:
            redes.append({"interface": nome, "ip": ipv4[0]})
    trafego = psutil.net_io_counters()
    return {"interfaces": redes, "enviado": trafego.bytes_sent, "recebido": trafego.bytes_recv}


def obter_tempo_ligado():
    return {"segundos_ligado": int(time.time() - psutil.boot_time())}


OPCOES = {
    "1": obter_cpus,
    "2": obter_memoria,
    "3": obter_discos,
    "4": obter_processos,
    "5": obter_top_cpu,
    "6": obter_redes,
    "7": obter_tempo_ligado,
}


def atender_cliente(conexao):
    arquivo = conexao.makefile("rw", encoding="utf-8")
    for linha in arquivo:  # cada mensagem JSON vem em uma linha
        opcao = json.loads(linha)["opcao"]
        print(f"Opção recebida: {opcao}")
        if opcao == "8":
            break
        funcao = OPCOES.get(opcao)
        resposta = {"opcao": opcao, "dados": funcao()} if funcao else {"erro": "Opção inválida"}
        arquivo.write(json.dumps(resposta) + "\n")
        arquivo.flush()


if __name__ == "__main__":
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.bind((HOST, PORTA))
        servidor.listen()
        print(f"Servidor TCP rodando em {HOST}:{PORTA} ...")
        try:
            while True:
                conexao, endereco = servidor.accept()
                print(f"Cliente conectado: {endereco}")
                with conexao:
                    try:
                        atender_cliente(conexao)
                    except ConnectionError:  # cliente fechou sem escolher "Sair"
                        pass
                print("Cliente desconectado.")
        except KeyboardInterrupt:
            print("\nServidor encerrado.")
