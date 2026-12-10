import json
import socket

HOST, PORTA = "127.0.0.1", 9999

MENU = """
1. CPUs
2. Memória RAM e virtual
3. Discos
4. Processos
5. Processos Top 5 CPU
6. Redes
7. Tempo ligado
8. Sair"""


def gb(valor):
    return f"{valor / 1024 ** 3:.2f} GB"


def exibir_cpus(d):
    print(f"Núcleos: {d['nucleos_fisicos']} físicos / {d['nucleos_logicos']} lógicos")
    print(f"Frequência: {d['frequencia_mhz']} MHz")
    for i, uso in enumerate(d["uso_por_nucleo"]):
        print(f"  Núcleo {i}: {uso}%")


def exibir_memoria(d):
    print(f"RAM:     {gb(d['ram_usada'])} de {gb(d['ram_total'])} ({d['ram_percent']}%)")
    print(f"Virtual: {gb(d['virtual_usada'])} de {gb(d['virtual_total'])} ({d['virtual_percent']}%)")


def exibir_discos(d):
    for disco in d:
        print(f"{disco['dispositivo']}  {gb(disco['usado'])} de {gb(disco['total'])} ({disco['percent']}%)")


def exibir_processos(d):
    print(f"Total de processos: {d['total']}")
    print("Os 10 que mais usam memória:")
    for p in d["top_memoria"]:
        print(f"  PID {p['pid']:>6}  {p['name']:<30} {p['memory_percent'] or 0:.1f}%")


def exibir_top_cpu(d):
    for p in d:
        print(f"  PID {p['pid']:>6}  {p['name']:<30} {p['cpu']}%")


def exibir_redes(d):
    for rede in d["interfaces"]:
        print(f"{rede['interface']}: {rede['ip']}")
    print(f"Enviado: {gb(d['enviado'])}  |  Recebido: {gb(d['recebido'])}")


def exibir_tempo_ligado(d):
    horas, resto = divmod(d["segundos_ligado"], 3600)
    print(f"Ligado há {horas}h {resto // 60}min")


EXIBIR = {
    "1": exibir_cpus,
    "2": exibir_memoria,
    "3": exibir_discos,
    "4": exibir_processos,
    "5": exibir_top_cpu,
    "6": exibir_redes,
    "7": exibir_tempo_ligado,
}


if __name__ == "__main__":
    try:
        with socket.create_connection((HOST, PORTA)) as sock:
            arquivo = sock.makefile("rw", encoding="utf-8")
            while True:
                print(MENU)
                opcao = input("Escolha: ").strip()
                if opcao not in EXIBIR and opcao != "8":
                    print("Opção inválida.")
                    continue
                arquivo.write(json.dumps({"opcao": opcao}) + "\n")
                arquivo.flush()
                if opcao == "8":
                    break
                resposta = json.loads(arquivo.readline())
                print()
                EXIBIR[opcao](resposta["dados"])
    except ConnectionRefusedError:
        print(f"Não foi possível conectar a {HOST}:{PORTA}. O servidor está rodando?")
    except socket.error as ex:
        print(f"Erro de Socket/Conexão: {ex}")
