#!/usr/bin/env python3
"""configura.py — configura o repetidor (esp32_nat_router) pelo console USB.

Uso:
  WIFI_SSID=MinhaRede WIFI_PASS=... PAINEL_PASS=... \
    ./configura.py NOME_HOST IP_AP [MAC=IP=NOME ...] [bloqueia=MAC ...]

Exemplo:
  ./configura.py rep-banheiro 192.168.10.1 aa:bb:cc:00:00:01=192.168.10.10=sensor bloqueia=aa:bb:cc:00:00:99

O que faz:
  - repete a MESMA rede (mesmo SSID e senha) — os aparelhos não precisam de rede nova;
  - com MAC=IP=NOME na linha, só esses aparelhos entram (set_ap_known_only), e celulares e
    notebooks não "grudam" no repetidor fraco;
  - bloqueia=MAC recusa um aparelho (use para o outro repetidor da mesma rede, ver README).
NÃO reinicia a placa: vale quando ela for ligada no lugar definitivo.
Os segredos vêm do ambiente e são mascarados na saída.
"""
import os
import re
import subprocess
import sys

ssid, chave, painel = os.environ['WIFI_SSID'], os.environ['WIFI_PASS'], os.environ['PAINEL_PASS']
host, ip = sys.argv[1:3]
extras = sys.argv[3:]
reservas = [x.split('=') for x in extras if not x.startswith('bloqueia=')]
bloqueios = [x.split('=', 1)[1] for x in extras if x.startswith('bloqueia=')]

for s in (ssid, chave, painel):
    # o console do firmware separa argumentos por espaço e interpreta aspas e barras
    assert not re.search(r'[\s"\\%\']', s), 'caractere que o console interpreta: trate antes'
assert 8 <= len(chave) <= 63, 'senha WPA2 precisa de 8 a 63 caracteres'

cmds = [
    f'set_sta {ssid} {chave}',          # rede de origem (uplink)
    f'set_ap {ssid} {chave}',           # rede repetida, com o mesmo nome
    f'set_ap_ip {ip}',                  # rede interna atrás do NAT
    'set_ap_auth wpa2',
    'set_wifi_country BR',
    f'set_hostname {host}',
    'set_watchdog 300',                 # watchdog do firmware (300 s)
    f'set_router_password {painel}',    # senha do painel web
    *[f'dhcp_reserve add {mac} {i} -n {n}' for mac, i, n in reservas],
    *[f'dhcp_reserve block {mac}' for mac in bloqueios],
    'set_ap_known_only ' + ('on' if reservas else 'off'),
    'show config',
    'show mappings',
]
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'console.py')],
                   input='\n'.join(cmds) + '\n', capture_output=True, text=True)
saida = r.stdout + r.stderr
for segredo in {chave, painel}:
    saida = saida.replace(segredo, '****')
print(saida)
