# Prototip de banc del transmissor Hitachi PRIMAIRY

**Aquest és el circuit blau.** Per provar el groc de la R2 consulta el [pla de prova del comandament](proxy-r2.md).

Aquest muntatge genera polsos propers als que el comandament original envia pel blau. La primera prova es va fer amb la pantalla alimentada per USB i una resistència de càrrega, amb el Hitachi separat. El xip muntat i provat va ser el **TLC272CP**. La R2 conserva el TLC272CP provat.

## Referències mesurades

- [Blau connectat](../protocol/captures/nivells/tx-connectat-sessio-driver.csv) · −0,015 V en repòs, 1,326 V en alt i 128,60 µs per bit.
- [Sortida del comandament separat](../protocol/captures/nivells/tx-separat-sessio-driver.csv) · 1,453 V en alt.
- Amb 100 Ω en sèrie, la diferència mitjana entre [el costat comandament](../protocol/captures/nivells/tx-100r-costat-comandament.csv) i [el costat unitat](../protocol/captures/nivells/tx-100r-costat-unitat.csv) va ser d'uns 20 mV als bits alts. Això indica aproximadament 0,20 mA en aquelles condicions. Les captures es van fer per separat.

La càrrega de banc de **6,8 kΩ** representa aquest punt de treball (1,33 V / 0,20 mA ≈ 6,65 kΩ). La impedància i el llindar de l'entrada real encara s'han de validar amb una ordre.

## Connexions del seguidor en DIP-8

~~~text
                  15 kΩ
ENTRADA ─────────///───●──────── pin 3 (+) del seguidor
                         │
                       10 kΩ
                         │
GND ─────────────────────┘

pin 1 (sortida) ──●──///───●── TX_BANC, punta CH1
                  │   100 Ω  │
pin 2 (−) ────────┘        6,8 kΩ
                             │
GND ─────────────────────────┘
~~~

| Punt | Connexió |
| --- | --- |
| CN1 3V3 | Pin 8 del seguidor |
| CN1 GND | Pin 4 i GND comú de la protoboard |
| Condensador ceràmic 100 nF | Entre pins 8 i 4, al costat del xip |
| Operacional B | Pin 5 al node del pin 3, i pin 6 unit al pin 7. El pin 7 només va a aquest pont |
| P3 GPIO22 | A `ENTRADA` quan la prova estàtica hagi passat |
| ZOYI CH1 | Punta a `TX_BANC` i pinça al GND de la protoboard |

El TLC272CP és un doble **amplificador operacional**. El primer canal copia la tensió del divisor a la sortida. El segon es deixa configurat com a seguidor amb entrada definida. En el DIP-8 vist des de dalt, amb l'osca amunt, els pins 1 a 4 baixen per l'esquerra i els pins 8 a 5 baixen per la dreta. [Fitxa tècnica TI](https://www.ti.com/lit/ds/symlink/tlc272.pdf)

Amb una entrada de 3,30 V, el divisor dona nominalment 1,32 V. Amb 100 Ω en sèrie i 6,8 kΩ de càrrega, esperem **1,30 V a TX_BANC** i uns **0,19 mA**. El divisor manté l'entrada de l'operacional prop de 0 V si desconnectem GPIO22. El nivell real dependrà de la tensió de CN1 i de les toleràncies.

## Proves de banc

1. Alimenta la pantalla per un sol USB. Amb GPIO22 separat del muntatge, connecta `ENTRADA` a GND i mesura `TX_BANC`. Espera un nivell prop de 0 V.
2. Desendolla l'USB, canvia el pont d'`ENTRADA` de GND a 3V3 i torna a alimentar. Espera uns 1,30 V a `TX_BANC` amb els 6,8 kΩ muntats.
3. Amb USB desendollat, retira el pont manual i connecta `ENTRADA` a P3 GPIO22. Activa una UART de prova a **7.800 baud, 8N1, LSB primer i TX invertit**. Envia periòdicament el byte `0x55` per mesurar la forma dels polsos. Entre enviaments el TX físic ha de quedar baix.
4. Mesura `TX_BANC` amb el ZOYI en DC i la sonda i el panell al mateix factor. Comença a 500 mV/div i 200 µs/div. Comprova el repòs baix, l'alt prop d'1,3 V i polsos d'uns 128 µs per bit. Mira si hi ha oscil·lacions o pics als flancs. Captura també el nivell durant un reinici de l'ESP32.

## Resultats del prototip

1. **Estàtic.** Després de corregir el cablejat del divisor, el pin 3 donava 1,28 V en alt i el blanc **1,26 V**. En baix, al blanc es van mesurar **0,18 V**.
2. **UART.** OpenOSC va mostrar cinc polsos del `0x55` invertit, de prop de 128 µs per bit, amb repòs baix. Els altiplans visuals del blanc eren aproximadament 0,1 V i 1,2 V amb pics curts als flancs. El portal era a ×10. El `0x55` repetitiu es va retirar del firmware abans de connectar el TX a la unitat.
3. **Trama sota demanda al banc.** OpenOSC va descodificar [els 29 bytes al blanc](samples/esp32-fan-bench.csv) a 7.800 baud amb checksum `0x0252`. La trama demanava dues barres en calefacció i conservava 21 °C de SET i 21,4 °C d'ambient. La captura sencera es va fer a 5 ms/div, en captura única, llindar prop de 0,70 V i amb UART de repòs baix.
4. **Prova amb la unitat.** Es va retirar la càrrega de 6,8 kΩ, es van conservar els 100 Ω i es va portar el blanc al blau costat unitat. El blau del comandament va quedar aïllat. Home Assistant va enviar una sola ordre i el groc va informar del pas **Alta → Mitjana (3 → 2 barres)**, amb calefacció i SET 21 °C. La confirmació d'aplicació prové de l'estat. Aquesta execució no té un fitxer de captura simultània dels dos fils.

El [pla de PCB](pcb-proxy.md) recull la qualificació que queda per als dos drivers, la commutació i l'alimentació.
