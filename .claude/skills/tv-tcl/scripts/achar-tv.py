"""Acha TVs com Google TV / Chromecast na rede local, no Mac, Windows ou Linux (só biblioteca padrão).

Procura em toda a rede /24 do computador:
  - porta 8008: o Chromecast embutido responde com o NOME da TV (funciona antes de ligar a depuração);
  - porta 5555: a depuração (ADB) já está ligada e esperando conexão.
Só abre e fecha conexões TCP; não faz aparecer aviso em nenhuma TV.

Uso:
  python3 -I achar-tv.py              varre uma vez e mostra o que achou
  python3 -I achar-tv.py --esperar    repete a cada 5 s até alguma TV abrir a porta 5555 (máximo 10 min)
"""
import argparse
import ipaddress
import json
import socket
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

CONNECT_TIMEOUT_S = 0.6
WORKERS = 64
WAIT_EVERY_S = 5
WAIT_MAX_S = 600


def local_ip() -> str:
    # UDP "connect" picks the outgoing interface without sending anything.
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("192.0.2.1", 9))
        return s.getsockname()[0]


def is_open(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), timeout=CONNECT_TIMEOUT_S):
            return True
    except OSError:
        return False


def cast_name(host: str) -> str:
    try:
        with urllib.request.urlopen(f"http://{host}:8008/setup/eureka_info?params=name", timeout=3) as r:
            return json.loads(r.read().decode("utf-8", "replace")).get("name", "")
    except (OSError, ValueError):
        return ""


def scan(net: ipaddress.IPv4Network, me: str) -> list:
    hosts = [str(h) for h in net.hosts() if str(h) != me]

    def probe(h: str):
        cast, adb = is_open(h, 8008), is_open(h, 5555)
        return (h, cast, adb) if cast or adb else None

    with ThreadPoolExecutor(WORKERS) as pool:
        found = [r for r in pool.map(probe, hosts) if r]
    return [(h, cast_name(h) if cast else "", adb) for h, cast, adb in found]


def show(rows: list) -> None:
    if not rows:
        print("nenhuma TV/Chromecast encontrada nesta rede")
        return
    for host, name, adb in rows:
        print(f"{host:<16} nome: {name or '-':<30} depuração (5555): {'ABERTA' if adb else 'fechada'}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--esperar", action="store_true", help="repete até alguma TV abrir a porta 5555")
    args = ap.parse_args()
    me = local_ip()
    net = ipaddress.ip_network(f"{me}/24", strict=False)
    print(f"computador: {me}  rede: {net}")
    deadline = time.time() + WAIT_MAX_S
    while True:
        rows = scan(net, me)
        if not args.esperar or any(adb for _, _, adb in rows):
            show(rows)
            return
        if time.time() > deadline:
            show(rows)
            sys.exit("nenhuma TV abriu a porta 5555 em 10 minutos")
        time.sleep(WAIT_EVERY_S)


if __name__ == "__main__":
    main()
