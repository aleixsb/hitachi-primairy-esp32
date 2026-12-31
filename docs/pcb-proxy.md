# PCB del Hitachi PRIMAIRY · criteris per tancar el proxy

**[Pla vigent per acabar la R2](proxy-r2.md)** · El [proxy de banc](proxy-banc.md) ja ha reenviat ordres de la paret i injectat ordres des de Home Assistant. El bloqueig del comandament ha desaparegut després del reset. Queden pendents l’estabilitat, l’alimentació, el bypass i les proves físiques de R2. Els detalls de R1 que segueixen són antecedents.

**Revisió vigent del TX blau** · [TX R2 amb TLC272CP i prova del groc](../hardware/primairy-bridge-r2/README.md). Els valors de R18/R19 i el divisor de sortida descrits per a R1 més avall corresponen a la revisió anterior.

Unitat **RPIM-3.0UNE1NH** i comandament **HCWA21NEWH**. Evidència de les captures del comandament i de les proves del 27–28 de desembre de 2026 amb el CYD. El prototip amb ESP32 ha aplicat ordres reals pel blau. El proxy R1 encara requereix validar el reenviament en els dos sentits i el retorn a bypass.

[Revisió del circuit de banc i la R1](revisio-proxy-r1.md) · [Mapa interactiu per blocs](proxy-r1.html) · [Mesures i CSV originals](bench-measurements.md) · [Muntatge TX](tx-bench.md) · [Trames i arrencada](protocol.md) · [Projecte R1](../hardware/primairy-bridge-r1/README.md)

## Arquitectura

**La prioritat de la primera PCB activa és el proxy bidireccional amb el comandament original.** El comandament conserva els botons, la pantalla, la conversa d'arrencada i el sensor ambient. El proxy reenvia la consulta del groc i la resposta original del blau. El sensor de paret continua sent la font d'aquesta resposta. La unitat conserva la seva configuració de ponderació de sensors i publica el seu estat pel groc. El CYD pot fer d'interfície per xarxa i el pont ha de funcionar amb la xarxa desconnectada.

| Mode | Com passa el trànsit | Temperatura ambient | Recuperació |
| --- | --- | --- | --- |
| **Bypass** | K1 en repòs uneix els dos blaus i els dos grocs per contactes NC. El vermell i el negre passen directament en tots els modes. | Resposta del comandament original | El comandament i la unitat tornen a parlar directament quan K1 es deixa anar |
| **Proxy actiu** | K1 separa físicament els transmissors originals dels receptors. L'ESP32-S3 reenvia pels dos sentits i pot posar ordres pròpies a la cua del blau. | Reenvia la resposta original de paret. Cap sonda addicional necessària. | Bypass per fallada local o desarmat explícit |
| **Standalone** | J2 queda sense comandament. L'ESP32 respon a la unitat i genera les ordres pel blau. | Sonda pròpia i resposta `83 17` generada pel firmware | Cal validar arrencada, sensor absent i recuperació. Per recuperar el comandament cal tornar-lo a connectar |

```mermaid
flowchart LR
    U["Unitat Hitachi · J1"]
    W["Comandament · J2 · sensor ambient"]
    Y["U5 · RX_UNIT GPIO4"]
    S["ESP32-S3 · reenviament i cua d'ordres"]
    B["U6 · RX_WALL GPIO6"]
    TY["TX_WALL GPIO7 · etapa groga"]
    TB["TX_UNIT GPIO5 · etapa blava"]
    H["Home Assistant / CYD"]
    U -->|groc: estat i consultes| Y --> S --> TY --> W
    W -->|blau: respostes i botons| B --> S --> TB --> U
    H -->|peticions| S
    S -->|estat verificat| H
```

Vista en mode actiu. Els drivers de la R1 són punts de prova amb els enllaços a K1 oberts. El K1 actual commuta els dos pols alhora. Deixar el groc directe de forma permanent impediria escriure cap al comandament. La revisió prioritza conservar els dos camins actius.

## Senyals i interfície elèctrica

| Fil verificat en aquesta instal·lació | Direcció | Evidència i criteri de disseny |
| --- | --- | --- |
| Blau · WRED-TXD | Comandament → unitat | Connectat `−0,015 / 1,326 V`, costat comandament separat `−0,015 / 1,453 V`. Amb 100 Ω entre els extrems, diferència d'uns 18–20 mV amb captures separades, equivalent a **~0,20 mA** en alt com a ordre de magnitud. La captura del costat unitat separat no mostra un alt sostingut. Llindars, polarització, corrent a nivell baix i impedància encara pendents. |
| Groc · WRED-RXD | Unitat → comandament | El receptor LM393 l'ha llegit en funcionament. [Referència connectada amb sonda i portal a ×10](../protocol/captures/nivells/groc-connectat-b1-x10.csv) amb baix **−0,066 V**, alt **2,109 V** i **127,11 µs/bit**. Amb la paret connectada s'ha mesurat un alt d'1,674 V i s'han recuperat tres parelles d'ambient. [D1 i límits de la prova](proxy-r2.md). |
| Negre | GND comú | Referència de la instal·lació i de la protoboard. R1 no incorpora aïllament galvànic. Verificar el camí de masses i l'aïllament de la font abans de connectar instruments o USB. |
| Vermell | +12 V nominal | Alimenta el comandament. S'han registrat **19,2–37,7 mA**, mitjana **26,1 mA**, en 35 lectures. Aquest consum no determina el corrent disponible de CN6 ni l'inrush. |

UART als dos fils a **7.800 baud, 8N1, LSB primer, invertida**, amb repòs físic baix. Un bit dura prop de **128 µs**. Els altiplans s'han de llegir entre flancs. El Vpp inclou pics i soroll. La lectura antiga de `0,13 V` del blau venia del desajust entre la sonda ×10 i el portal ×1. El llindar de l'analitzador a **0,60 V** va permetre descodificar i només descriu la configuració de captura. Els llindars dels equips es mesuraran per separat. [Correcció de sonda](hardware.md#why-the-original-scope-reading-was-013-v)

### Banc que ha funcionat

| Bloc | Muntatge utilitzat | Resultat i abast |
| --- | --- | --- |
| RX groc | LM393 a 3,3 V des de CN1. Entrada no inversora amb **47 kΩ en sèrie i 33 kΩ a GND**. Referència **100 kΩ a 3V3 i 10 kΩ a GND**. Sortida col·lector obert amb **4,7 kΩ a 3V3** cap a **P3 GPIO35**. Desacoblament de 100 nF. Díode de pinçament negatiu amb banda al pin 3, referència desconeguda. | Pila AAA i GND donen **3,3 V i 0,06 V** a la sortida. El díode va donar **0,29 V** en directe i **OL** en inversa. Amb el groc connectat es reben trames d'estat i ACK. |
| TX blau | **P3 GPIO22 → taronja `ENTRADA` → divisor 15 kΩ / 10 kΩ → seguidor TLC272CP → 100 Ω en sèrie → blanc `TX_BANC`**. Càrrega de **6,8 kΩ** del blanc a GND només al banc. Alimentació a 3,3 V des de CN1 amb el CYD alimentat per USB. | Blanc mesurat en estàtic a **0,18 V / 1,26 V**. En dinàmic, `0x55` invertit, repòs baix, uns **128 µs/bit** i altiplans visuals **~0,1 / ~1,2 V** amb pics als flancs. El portal era a ×10. El **TLC272CP** és el xip que es va provar. El MCP6002 del dibuix és un candidat de disseny. |
| Connexió real | Sense la càrrega de 6,8 kΩ. Blanc després dels 100 Ω cap al **blau costat unitat**. Blau del comandament separat i aïllat. El groc queda al receptor LM393 i també arriba al comandament. | El Hitachi informa de **tres → dues barres** pel groc després d'una sola ordre. Aquest muntatge substitueix el transmissor blau. El reenviament actiu del groc i la coexistència amb el comandament com a font de trames són proves posteriors. |

![Connector J2 del comandament original amb els quatre fils](images/j2.jpg)

![Esquema de la PCB R1 amb els components i punts de prova](../hardware/primairy-bridge-r1/review/bridge.png)

## Exemple reproduïble i firmware

Trama **capturada al blanc** a OpenOSC, 7.800 baud invertida, banc desconnectat de la unitat. És la prova d'ESPHome que va enviar una petició de dues barres des de tres. Els valors són bytes en hexadecimal i la suma és en ordre baix–alt.

```text
7E 1C 01 11 66 00 52 CA 02
00 00 00 00 00 00 00 00 00 00 00 00 00 00
38 68 00 00 52 02
```

`11` és FAN, `66` és calefacció amb dues barres, `52` és 21 °C de SET i `CA 02` és 21,4 °C d'ambient. **29 bytes**, suma **0x0252**. La mateixa prova connectada a la unitat es va verificar llegint el canvi d'estat, amb **21 °C** de SET i **21,8 °C** d'ambient a Home Assistant. La trama de banc i la comprovació de la unitat corresponen a execucions diferents. [Trama de banc en CSV](samples/esp32-fan-bench.csv) · [Exemple original amb ACK i estat](samples/fan.csv)

| Funció | Evidència actual |
| --- | --- |
| FAN `11`, SET `12`, MODE `06` | ESPHome **2.1.0** instal·lat al CYD. Es va verificar `mitjana → alta → mitjana`, `21 → 20 → 21 °C` i `calefacció → ventilació → calefacció`. El propietari va confirmar després que els controls instal·lats funcionaven. |
| ON/OFF `01` | Trames originals i ACK capturats. L'entrada externa CN16 pot imposar l'estat i fer que el botó reverteixi. El firmware limita l'ON/OFF natiu a calefacció, que és el cas identificat. Validació independent pendent amb la configuració externa documentada. |
| Resposta d'ambient curta `83 17` | Exemple del comandament amb escapament i checksum reproduït fora de línia. El **2.2.0** amb DS18B20 o BME680 es va compilar. La variant BME680 va quedar preparada a Device Builder, amb la prova física i la instal·lació pendents. En proxy es prioritza reenviar la temperatura original. |
| Estat i diagnòstic | El CYD publica l'estat confirmat pel groc, consigna, ambient, fan i mode. L'ACK genèric `7E 04 80 84 00` confirma resposta de protocol. La confirmació d'aplicació es fa per estat fresc. El fitxer rotatiu captura classes especials i errors del groc quan està connectat a HA. |

El codi de [control CYD](../protocol/esphome/primairy-cyd-control.yaml) és una referència per a codificar trames, esperar estat fresc, serialitzar peticions i comparar el resultat. El pont dedicat necessita dues UART i reenviament continu. La [referència de protocol](protocol.md) inclou format, longitud, escapament `7D 5D` / `7D 5E` i la suma de 16 bits. El firmware del proxy haurà de conservar els camps desconeguts en el trànsit que reenvia. En una ordre generada, els bytes `38 68` als índexs 23–24 provenen d'aquest comandament i només s'han validat en aquesta instal·lació.

## Reenviament, injecció i sensor original

1. **Arrencar en bypass.** Els dos extrems poden parlar directament mentre es validen alimentació i UART. Entrar en mode actiu amb RX vàlids, cues buides, TX físics en repòs i una finestra quieta als dos sentits. Qualificar primer la commutació en fred i el solapament amb trames reals. Tornar a bypass en cas de reinici, pèrdua de processament local o error greu de cues.
2. **Reenviar els dos sentits independentment.** Groc unitat → paret, blau paret → unitat. Preservar bytes d'arrencada, intervals rellevants, dades desconegudes i escapaments. Les captures d'arrencada inclouen text ASCII, grups `FC`, octets `88` i cinc solapaments estimats entre sentits. Un analitzador de trames vàlides pot funcionar en paral·lel per a diagnòstic i controls. El reenviament del trànsit original ha de continuar encara que una trama sigui desconeguda pel descodificador.
3. **Prioritzar el trànsit original al blau.** Una sola cua de sortida i un sol driver per destí. Donar preferència a les respostes de paret, sobretot quan hi hagi una consulta d'ambient pendent. Admetre una ordre de Home Assistant només entre trames i amb marge mesurat. Una trama ja iniciada s'ha de completar. Si comença a arribar una ordre de paret durant la transmissió pròpia, conservar-la a la cua dins del marge validat o tornar a bypass si s'exhaureix. Mesurar la latència de les dues sortides i evitar que les ordres de xarxa monopolitzin la cua.
4. **Preservar l'ambient original.** Reenviar cada consulta `7E 06 03 17 00 20 00` fins al comandament i retransmetre la resposta `7E 07 83 17 …` cap a la unitat. Usar la darrera resposta de paret vàlida i recent quan una ordre pròpia necessiti incloure l'ambient. Diferenciar-la de l'ambient publicat per la unitat, que pot dependre dels paràmetres 4 i 12 del manual. Verificar si el comandament mostra l'estat injectat i què fa amb l'ACK d'una ordre que no ha iniciat.
5. **Confirmar l'estat i limitar les repeticions.** Correlacionar cada petició amb l'estat rebut posteriorment. Un canvi al comandament pot modificar de nou l'estat. Registrar si hi ha rebuig, caducitat o un canvi posterior. Mantindre la prioritat de CN16.

Referència temporal de sis captures: **2.502 trames vàlides i 26 grups crus**. S'han observat **37,06–111,25 ms** entre el final de la consulta i l'inici de 299 respostes d'ambient, i **20,48–39,65 ms** entre el final de 18 ordres i l'inici de l'ACK. Les 18 ordres duraven uns **37,28 ms**. Esperar una trama sencera abans de reenviar-la duplica part d'aquest temps. Qualificar el reenviament amb latència baixa i comparar-lo amb la connexió directa. Aquests intervals són mesures del comandament original. Els límits i toleràncies del receptor encara s'han de trobar. [Reproducció dels intervals](../hardware/primairy-bridge-r1/bench.py)

## Què canvia o es valida a R1

| Bloc i punts | Connexions desades i decisió per tancar |
| --- | --- |
| **J1 / J2 / K1** | J1 és la unitat i J2 el comandament. A la PCB tots dos són `1 GND · 2 +12V · 3 blau · 4 groc`. En repòs K1 uneix **11–12 blau** i **21–22 groc**. En actiu, **11–14 blau** i **21–24 groc**. Mantenir les etiquetes dels extrems i comprovar els adaptadors respecte als connectors OEM, inclosa la polaritat. |
| **U5 / U6 · TP9–TP11** | U5 llegeix `UNIT_YEL` i U6 `WALL_BLUE`, amb TLV7031, divisors 47 kΩ / 33 kΩ i referència ~0,30 V. Llindar calculat sobre la línia **~0,73 V**. Qualificar els dos receptors amb cable, soroll i sonda, alimentats i sense VCC. Els taps poden afectar el bypass encara que K1 estigui en repòs. |
| **TX_UNIT · TP12 / R22** | R18/R19 (1,5 kΩ / 1 kΩ) és el divisor de prova. **1,32 V ideals en buit**, aproximadament **1,21 V** amb la càrrega de banc de 6,8 kΩ. El prototip funcional inclou un seguidor i 100 Ω en sèrie. Cal mesurar polarització, flancs, límits i corrents, i validar el driver de PCB abans de tancar R22. |
| **TX_WALL · TP13 / R23** | R20/R21 (1 kΩ / 2 kΩ) és un divisor de prova de **2,20 V ideals en buit**. Comparar el groc original en servei amb la sortida regenerada sota càrrega. Reservar les mesures addicionals per al diagnòstic de discrepàncies. Comparar una consulta d'ambient directa i una regenerada. Cal obtenir la resposta de paret pel blau i validar també la recepció d'estats regenerats. |
| **Bypass i watchdog · U4 / Q1 / K1 / TP8** | ARM GPIO8, BEAT GPIO9. La constant de temps de la xarxa 100 kΩ / 1 µF és ~100 ms. Mesurar el timeout real, el retard i el rebot de K1 amb D3, i la fiabilitat del contacte a corrent baix. L'ARM i el BEAT han de reflectir la salut del reenviament local. |
| **Alimentació · F1 / F2 / R1 / J3** | La sortida disponible de CN6 segueix sense qualificar-se. Mesurar inrush, ràdio, bobina, caigudes i consum amb el comandament connectat. J3 de 5 V pot quedar sense muntar fins que es decideixi alimentar el CYD des de la PCB. Revisar fusibles, errors de polaritat, ESD, accessibilitat i comportament amb una font apagada i l'altra encesa. |
| **J5** | Entrada 1-Wire opcional per a DS18B20: GND, GPIO10, 3V3 i pull-up R9. En proxy es pot deixar sense sensor. El BME680 preparat al CYD usa I²C amb dos GPIO i requeriria una interfície diferent a R1. |

El graf KiCad de la R1 desada confirma aquests camins i les omissions de **R1, R22 i R23**. L'export i les comprovacions de la revisió anterior formen el [dossier R1](../hardware/primairy-bridge-r1/REVIEW.md). La còpia de [sourcing JLCPCB](../hardware/primairy-bridge-r1-jlcpcb/README.md) és per revisar proveïment. Les especificacions dels drivers, el pressupost de CN6 i els elements de protecció encara condicionen el pas a fabricació.

### Mesures opcionals de diagnòstic del groc

Utilitza les captures originals com a referència. Les mesures amb els extrems separats i amb resistència en sèrie són opcions de diagnòstic si el senyal regenerat canvia sota càrrega.

| Captura | Què anotar |
| --- | --- |
| Groc connectat, unitat i comandament originals | Alt i baix estables, mínim/màxim als flancs, µs/bit i converses `03 17` / `83 17`. Fer una captura de dos canals si és possible per associar consulta i resposta amb el mateix rellotge. |
| Groc separat, costat unitat i costat comandament | Nivell de repòs i ràfegues a cada costat, separat físicament amb el canvi fet sense tensió. Permet distingir l'emissor de la polarització de l'entrada. Evitar extrapolar l'entrada del groc a partir del que es va veure al blau. |
| Groc amb resistència en sèrie, dos punts | Mesurar els dos costats sota el mateix patró. Usar dos canals si es vol expressar com a caiguda instantània. Identificar la càrrega i la incertesa del voltatge. Conservar les formes d'ona sense retallar els flancs. |
| Sortida de prova regenerada amb el comandament com a receptor | Anotar el nivell carregat i l'ample de bit i comprovar que una consulta reproduïda obté una resposta d'ambient pel blau. Comparar amb la connexió directa i repetir durant arrencada i després d'un reset de l'ESP32. |

Punts de la PCB per correlacionar el resultat: **TP4** groc que surt de la unitat, **TP6** groc que arriba al comandament, **TP5** blau original i **TP3** blau cap a la unitat, amb **TP1** com a referència. **TP12 i TP13** són abans dels enllaços DNP. Per a cada export, registra els extrems connectats, la càrrega, la configuració de sonda i escala, el punt de referència, la velocitat de mostreig, el mode de l'equip i el fitxer de respostes associat.

## Pla històric de R1

Per al prototip actual, segueix la [seqüència de R2](proxy-r2.md), que separa les comprovacions abans i després de fabricar.

| Pas | Evidència que cal obtenir |
| --- | --- |
| **1. Referència del groc** | Reutilitzar les captures originals. Si el factor ×10 queda sense confirmar, una lectura del groc connectat amb el mateix factor a la sonda i al portal. |
| **2. Qualificar drivers i RX en un banc separat** | Càrregues representatives i reals per separat, alt/baix, temps d'establiment, llindar, repòs i saturació als extrems. Provar reinici, arrancada del regulador, sortida desactivada, càrrega sense alimentació i retorn automàtic a NC. |
| **3. Prioritzar proxy transparent** | Mesurar els dos sentits amb el mateix rellotge. Comparar una arrencada en fred, repòs amb lectures originals i ús de botons en bypass i en mode actiu. Passa quan es conserven les consultes i respostes d'ambient, l'estat és estable i el watchdog retorna a bypass en una fallada simulada. |
| **4. Afegir injecció** | Una ordre FAN i una SET, després MODE, amb confirmació pel groc i el comandament encara funcional. Simular pulsació concurrent, consulta d'ambient pendent, ACK genèric, absència de Wi-Fi i reset. Registrar esperes, trames descartades i qualsevol canvi de consigna o ambient posterior. |
| **5. Tancar esquemàtic, layout i muntatge** | Traslladar les dues etapes qualificades a KiCad, actualitzar el BOM i repetir ERC, DRC, revisió de protecció, connectorització i disponibilitat del conjunt. Decidir població proxy i standalone després de la qualificació. |

**Estat de lliurament de la PCB: incomplet.** L'ordre més útil ara és regenerar el groc cap al comandament i buscar la resposta pel blau, abans d'activar el proxy amb els dos sentits. El treball en el sensor addicional pot esperar si es manté el comandament original.
