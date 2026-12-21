#!/bin/bash
# grava.sh — grava o esp32_nat_router em UM ESP32-C6 conectado na USB.
# Uso: grava.sh [--so-ver]      (--so-ver = só identifica a placa, não grava)
# Espera em FW_DIR (padrão ./fw) os binários do build: bootloader.bin, partition-table.bin,
# ota_data_initial.bin e esp32_nat_router.bin.
# Só aceita USB Espressif (VID 303a): outros aparelhos (ex.: celular) também aparecem como /dev/ttyACM0.
set -e
cd "${FW_DIR:-$(dirname "$0")/fw}"
P=$(ls /dev/serial/by-id/*Espressif* 2>/dev/null || true)
[ "$(echo "$P" | grep -c .)" = 1 ] || { echo "preciso de exatamente 1 placa Espressif; vi: ${P:-nenhuma}"; exit 1; }
E=$(command -v esptool.py || command -v esptool); echo "porta $P"
$E --port "$P" chip_id | grep -E "Chip|Features|Crystal"
$E --port "$P" flash_id | grep -iE "flash size|Manufacturer"
[ "$1" = --so-ver ] && exit 0
$E --port "$P" chip_id | grep -q "ESP32-C6" || { echo "não é ESP32-C6, parei"; exit 1; }
$E --chip esp32c6 --port "$P" --before default_reset --after hard_reset erase_flash
sleep 2
$E --chip esp32c6 --port "$P" --before default_reset --after hard_reset write_flash -z --flash_size detect \
  0x0 bootloader.bin 0x8000 partition-table.bin 0xf000 ota_data_initial.bin 0x20000 esp32_nat_router.bin
