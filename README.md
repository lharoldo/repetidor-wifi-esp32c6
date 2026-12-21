# repetidor-wifi-esp32c6

Repetidor Wi-Fi de baixo custo com **ESP32-C6** e o firmware [esp32_nat_router](https://github.com/martin-ger/esp32_nat_router), configurado inteiro por script pelo console USB.

Feito para um problema comum de apartamento: aparelhos IoT (tomadas inteligentes, sensores) em cômodos onde o sinal do roteador chega a −78 dBm e eles caem várias vezes por dia. Uma placa de poucos reais na tomada do cômodo resolve, **sem criar SSID novo**: o repetidor anuncia a mesma rede, com a mesma senha.

## Hardware

| Item | Detalhe |
|---|---|
| Placa | ESP32-C6 (Wi-Fi 6 em 2,4 GHz), qualquer devkit com USB nativa |
| Alimentação | carregador USB de 5 V na tomada do cômodo |
| Firmware | esp32_nat_router (build próprio para ESP32-C6) |

Limites do firmware: 1 SSID por placa, até 8 clientes, NAT (os clientes ficam numa rede interna atrás da placa) e sem fixar o BSSID da rede de origem.

## Como funciona

```mermaid
flowchart LR
    RT[Roteador principal<br/>SSID MinhaRede] -- "Wi-Fi 2,4 GHz (uplink −67 dBm)" --> REP[ESP32-C6<br/>esp32_nat_router<br/>AP MinhaRede 192.168.10.1]
    REP -- NAT --> S1[Sensor]
    REP -- NAT --> S2[Tomada inteligente]
    RT -. "MAC filter: recusa o sensor" .-x S1
```

```
grava.sh      grava o firmware (só aceita UMA placa Espressif na USB; recusa se não for ESP32-C6)
console.py    envia comandos ao console USB do firmware e imprime as respostas
configura.py  monta e aplica a configuração completa (SSID, senha, IP, reservas, bloqueios)
```

## Como usar

```bash
python3 -m venv venv && venv/bin/pip install pyserial esptool
# 1) gravar (binários do build em ./fw)
./grava.sh --so-ver      # confere a placa
./grava.sh
# 2) configurar
cp repetidor.env.example repetidor.env   # preencha SSID, senha e senha do painel
set -a; . ./repetidor.env; set +a
venv/bin/python configura.py rep-banheiro 192.168.10.1 aa:bb:cc:00:00:01=192.168.10.10=sensor
```

Depois de ligada no lugar, o painel web fica em `http://<IP-da-placa-na-rede-principal>`.

## Lições aprendidas

- **Dois repetidores com o mesmo SSID se ligam um no outro.** Como o firmware não fixa o BSSID de origem, a placa 2 pode escolher a placa 1 como "roteador" e formar uma cadeia. Solução: a placa 1 só aceita os aparelhos listados (`set_ap_known_only on`) e a placa 2 bloqueia o MAC da placa 1 (`dhcp_reserve block`).
- **O aparelho prefere o roteador fraco ao repetidor forte.** Para forçar um sensor a usar o repetidor, o roteador principal (OpenWrt) passou a recusar o MAC dele: `uci set wireless.<iface>.macfilter=deny` + `maclist=<MAC>`. Para valer na hora sem derrubar o Wi-Fi de todos: `ubus call hostapd.<iface> del_client '{"addr":"<MAC>","ban_time":2000000000}'`.
- **Repetidor por NAT não serve para streaming.** Uma TV atrás da placa travava no YouTube; foi bloqueada no repetidor e voltou ao roteador. A placa é para IoT de pouco tráfego.
- **Só gravar placa Espressif.** Celular ligado na mesma USB também vira `/dev/ttyACM0`. O `grava.sh` e o `console.py` procuram por `/dev/serial/by-id/*Espressif*` e exigem exatamente uma.
- **Segredo fora do arquivo e fora da saída.** A senha entra por variável de ambiente e é trocada por `****` antes de imprimir o retorno do console, que ecoa os comandos.
- **Medir antes de mexer.** Direto no roteador, a tomada inteligente do banheiro caía 19 vezes em 24 h. Esse número é a linha de base para comparar depois do repetidor.

## Licença

MIT — veja [LICENSE](LICENSE).
