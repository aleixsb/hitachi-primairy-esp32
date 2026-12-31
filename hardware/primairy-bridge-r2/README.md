# PRIMAIRY · TX R2 amb TLC272CP

Obre [primairy-bridge.kicad_pro](primairy-bridge.kicad_pro) amb KiCad 11 i conserva els tres fitxers d'esquema a la mateixa carpeta. La placa duu la identificació de base «AC BRIDGE R1» i la marca «TX R2 TLC272CP» sota la llegenda dels connectors. Aquesta revisió incorpora el [circuit de banc](../../docs/tx-bench.md) del blau. L'assaig amb el Hitachi es va fer amb el CYD a la protoboard. La PCB encara s'ha de provar físicament.

[Llista de materials](BOM.csv) · [Connexions](connections.tsv) · [Esquema d'U7](review/u7.png) · [Cara superior](review/tx-top.png) · [Cara inferior](review/tx-bottom.png)

![Placa amb U7 situat sota el mòdul ESP32-S3](review/bridge.png)

## Canvi al blau cap a la unitat

| Punt | Connexió comprovada |
|---|---|
| GPIO5 · TX_UNIT | R18 de 15 kΩ fins a BLUE_DIV i R19 de 10 kΩ des d'aquest node a massa. Amb 3,3 V a l'entrada, el valor nominal és 1,32 V. |
| U7A · TLC272CP DIP-8 | Pin 3 a BLUE_DIV. Pins 1 i 2 units a BLUE_BUF. R24 de 100 Ω des de BLUE_BUF fins a TP12, l'equivalent del blanc del banc. |
| U7B | Pin 5 a BLUE_DIV, pins 6 i 7 units entre ells. La sortida queda separada de les línies de comunicació. |
| Alimentació | Pin 8 a 3,3 V, pin 4 a massa, C12 ceràmic de 100 nF al costat del pin 8. |
| Sortida | TP12 → R22 obert → contacte 14 de K1. En mode actiu el comú 11 arriba a J1.3. La càrrega de prova de 6,8 kΩ queda al banc. |

El model CP té encapsulat de forat passant. Verificar el muntatge i les referències de compra noves abans de fer la comanda. Els camps LCSC pendents queden buits. [Fitxa de TI, pàg. 3–5, 15 i 21](https://www.ti.com/lit/ds/symlink/tlc272.pdf)

**Muntatge de prova en bypass.** Es mantenen les nou omissions de R1. F1 obert deixa U2 sense entrada des de J1. R1 obre la bobina, R22 i R23 desconnecten les dues sortides i F2, D2, C2, U3 i J3 deixen la branca de pantalla sense muntar. Cal validar alimentació, proteccions, nivells dels dos TX i recuperació del relé abans d'habilitar el proxy. [Condicions de la placa base](../primairy-bridge-r1/REVIEW.md)

## Prova del groc cap al comandament

**[Pla vigent i cablejat pas a pas](../../docs/proxy-r2.md)** · Deixar el blau original directe i reproduir al groc de paret el trànsit real de la unitat. Aquesta prova es fa al banc abans del proxy complet perquè K1 commuta els dos fils alhora.

El 30 de desembre, amb el blanc separat del Hitachi, [la captura](../../protocol/captures/bench/tx-startup-taronja-blanc.kvdat) mostra `7E 06 03 00 00 09 00` a CH0 (GPIO22), sense trama a CH1 (blanc després dels 100 Ω) a 0,60 V de llindar. S'han mesurat 3,1 V entre els pins 8 i 4 del TLC272CP. A1 ja va verificar els dos canals al mateix taronja. Aquesta mesura correspon al muntatge de l'etapa blava.

La sortida groga de R2 és **GPIO7 → R20 (1 kΩ) → TP13, amb R21 (2 kΩ) a GND** i R17 de 47 kΩ a GND al GPIO. R23 queda sense muntar. Al banc amb GPIO22 s'ha mesurat un alt de 2,036 V en buit i 1,674 V amb la paret. Tres parelles d'ambient recuperades acrediten recepció puntual. El [pla D1](../../docs/proxy-r2.md) recull la comprovació pendent d'estabilitat, arrencada i marge abans de decidir els valors de R20/R21.

## Comprovacions sobre la revisió desada

Konnect ha validat esquema, col·locació i traçat. KiCad 11 dona [ERC sense errors ni avisos](review/erc.txt) i [DRC sense errors ni connexions pendents](review/drc.txt). Persisteixen els tres avisos originals d'U1 i les 17 diferències d'atributs dels punts de prova i forats. L'export XML coincideix amb les 68 referències, 197 pins i nou omissions. Per repetir la comprovació a la carpeta del projecte amb KiCad 11 disponible al PATH, executa `kicad-cli sch export netlist --format kicadxml -o net.xml primairy-bridge.kicad_sch` i `python3 check_nets.py net.xml`.

**Qualificació física pendent.** L'anàlisi de retorn de corrent detecta discontinuïtats locals en 25 xarxes, amb trams de fins a 1,1 mm a BLUE_BUF. Cal revisar els flancs amb cable, el desacoblament, els marges de CN6 i les condicions mecàniques i tèrmiques abans de fabricar.
