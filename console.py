#!/usr/bin/env python3
"""console.py — manda comandos (um por linha no stdin) ao console USB do esp32_nat_router e imprime a resposta.

Só aceita UMA placa Espressif (USB VID 303a) conectada, para nunca falar com outro
aparelho serial por engano (celulares e outros dispositivos também aparecem como /dev/ttyACM*).

Uso: printf 'show config\nshow mappings\n' | ./console.py
"""
import glob
import sys
import time

import serial

portas = glob.glob('/dev/serial/by-id/*Espressif*')
assert len(portas) == 1, f'preciso de exatamente 1 placa Espressif, vi: {portas}'
s = serial.Serial(portas[0], 115200, timeout=.3)


def le(t):
    """Lê até ficar t segundos sem nada novo (o console responde em pedaços)."""
    fim = time.time() + t
    saida = b''
    while time.time() < fim:
        d = s.read(4096)
        if d:
            saida += d
            fim = max(fim, time.time() + .5)
    return saida.decode(errors='replace')


s.write(b'\r\n')
le(1)
for linha in sys.stdin.read().splitlines():
    s.write(linha.encode() + b'\r\n')
    print(le(4 if linha.startswith('scan') else 1.5))  # scan de redes demora mais
