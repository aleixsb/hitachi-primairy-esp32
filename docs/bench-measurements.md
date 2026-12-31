# Mesures de banc del Hitachi PRIMAIRY

Sessions del **27–28 de desembre de 2026** amb la unitat **RPIM-3.0UNE1NH** i el comandament **HCWA21NEWH**. Les mesures del comandament original van servir per dimensionar el transmissor de banc, que després va aplicar una ordre FAN a la unitat. Els drivers de la R1 i el pressupost d'alimentació encara s'han de validar. [Pla de la PCB i mode proxy](pcb-proxy.md)

## Cablejat i recepció

| Fil a J2 del comandament | Funció en aquesta instal·lació |
| --- | --- |
| Negre | GND i referència de les mesures |
| Vermell | Alimentació nominal de 12 V |
| Groc · WRED-RXD | Unitat → comandament. Entrada `TEST` del receptor LM393 |
| Blau · WRED-TXD | Comandament → unitat. Senyal que haurà de reproduir el transmissor |

El receptor de protoboard pren 3,3 V i GND de CN1 i lliura la sortida del LM393 a GPIO35 de P3. El divisor d'entrada és de 47 kΩ i 33 kΩ, la referència de 100 kΩ i 10 kΩ, i la resistència que eleva la sortida a 3,3 V és de 4,7 kΩ. A la prova de banc va donar **0,06 V amb TEST a GND** i **3,3 V amb una pila AAA a TEST**. El díode de protecció instal·lat al pin 3 va donar **0,29 V en directe** i **OL en inversa**. La referència exacta del díode és desconeguda.

Amb el groc al receptor, Home Assistant ha mostrat mode, ventilador, ambient i consigna. La prova del relé en calefacció i ventilador alt va donar OFF → ON → OFF, amb ambient i consigna presents en OFF. Un ACK del comandament també va quedar desat al fitxer rotatiu. Durant el remuntatge, la connexió accidental del blau a TEST va donar `No data`. La recepció va tornar en reconnectar el groc. El [protocol](protocol.md) i el [registre persistent](primairy-diagnostics.md) descriuen aquestes funcions.

## Fil blau

Captures amb el ZOYI ZT-703S i OpenOSC, CH1 en DC, sonda i escala a ×10, 5 ms/div i unes 1,299 MSa/s. Les captures amb trames es van fer a 500 mV/div. La del costat de la unitat separat es va fer en escombratge automàtic a 2 V/div per evitar saturació.

| Connexió | Baix | Alt | Evidència |
| --- | ---: | ---: | --- |
| Blau connectat normalment | −0,015 V | 1,326 V | Trama d'ambient vàlida de 21,3 °C. 128,60 µs/bit. [CSV](../protocol/captures/nivells/tx-connectat-sessio-driver.csv) |
| Blau separat, costat comandament | −0,015 V | 1,453 V | Trama d'ambient vàlida de 21,6 °C. 128,61 µs/bit. [CSV](../protocol/captures/nivells/tx-separat-sessio-driver.csv) |
| Blau separat, costat unitat | — | — | Mitjana −0,219 V amb soroll, sense nivell alt sostingut ni trama vàlida a 0,70 V. [CSV](../protocol/captures/nivells/blau-costat-unitat-sessio-driver.csv) |
| 100 Ω en sèrie, punt A cap al comandament | −0,051 V | 1,290 V | Trama d'ambient vàlida de 21,7 °C. [CSV](../protocol/captures/nivells/tx-100r-costat-comandament.csv) |
| 100 Ω en sèrie, punt B cap a la unitat | −0,051 V | 1,272 V | Mateixa trama i temps per bit. [CSV](../protocol/captures/nivells/tx-100r-costat-unitat.csv) |

Els nivells de la taula són els altiplans estimats pel descodificador. El `Vpp` del ZOYI també inclou els pics i pot resultar més alt. El nivell alt del comandament baixa uns **127 mV** quan hi connectem la unitat. Amb el blau separat, la captura del costat de la unitat descarta un nivell alt sostingut durant la finestra observada i deixa pendent caracteritzar la polarització.

### Estimació de corrent

Amb els 100 Ω muntats entre els dos blaus, vam mesurar A i B **per separat**, amb la mateixa sonda i referència. Les dues captures contenen la mateixa trama lògica `7E 07 83 17 CD 02 70 01`. El valor baix coincideix. La diferència entre els dos altiplans alts és d'uns **18 mV**.

Per comparar els mateixos intervals, es pren la mediana de la part central (30–70%) de cadascun dels **46 bits físics alts** de la trama, incloent-hi els bits d'inici. Amb el filtratge d'uns 15 µs del descodificador, les mitjanes d'aquests nivells són **1,2964 V a A** i **1,2766 V a B**. La diferència d'uns **19,8 mV** correspon a **~0,20 mA** amb 100 Ω en sèrie. És una estimació de la càrrega durant l'alt en aquestes condicions. La caiguda és de l'ordre d'un pas vertical del ZOYI i no es va mesurar simultàniament. La tensió i el corrent mesurats en aquesta prova tampoc estableixen la impedància de l'entrada per a tots els nivells.

Per reproduir la descodificació i els altiplans des de l'arrel del projecte:

~~~sh
python3 -B protocol/decodifica.py --llindar 0.70 protocol/captures/nivells/tx-100r-costat-comandament.csv protocol/captures/nivells/tx-100r-costat-unitat.csv
~~~

## Consum de l'alimentació del comandament

El ZOYI es va col·locar en mode A⎓ **en sèrie amb el vermell**, amb el blau directe i el CYD alimentat per USB. Rang automàtic de 2,5 A i resolució de 0,1 mA. El [CSV](../protocol/captures/nivells/consum-12v-comandament.csv) conté **35 lectures en uns 11 s**. El consum va ser de **19,2–37,7 mA**, amb una mitjana de **26,1 mA**. El registre mostra un pas d'uns 37 mA a uns 19 mA. L'estat de la llum de pantalla no es va anotar.

Aquests valors corresponen al comandament en funcionament. El pic d'arrencada anterior de `1.4` no tenia unitat confirmada i queda exclòs. El **límit de corrent de CN6**, el consum màxim del CYD a 5 V i el consum de la PCB amb ràdio i relé continuen pendents. El fusible i el convertidor definitius s'han d'escollir amb aquests valors i el comportament del conjunt a l'arrencada.

## Decisions per al circuit i la PCB

| Bloc | Què ens permet fer l'evidència | Què encara cal verificar |
| --- | --- | --- |
| RX groc del CYD | Mantenir el circuit de protoboard LM393, que ja ha funcionat amb el Hitachi | Validar a part els comparadors TLV7031 del disseny R1, inclosa la càrrega amb la placa apagada |
| TX blau cap a la unitat | El [seguidor TLC272CP de protoboard](tx-bench.md) ha generat el patró de banc, la trama FAN i el canvi de tres a dues barres confirmat pel groc | Qualificar el driver de PCB, polarització, flancs, càrrega, arrencada i reset. Capturar alhora els dos sentits durant la injecció |
| TX groc cap al comandament | Deixar-lo fora de la primera prova de substitució | Si volem el mode pont, mesurar el groc en condicions comparables i qualificar-ne el driver i la temporització |
| Alimentació | Continuar amb el CYD a 5 V per USB durant el banc | Confirmar el pressupost de CN6 i el comportament de les branques de 3,3 V i 5 V abans de posar-les en servei |
| Commutació i firmware | Reutilitzar les captures d'ordres, arrencada i consultes d'ambient | Provar relé de bypass, watchdog, arrencada en fred, respostes d'ambient i latència en mode pont. En mode substitució, verificar la recuperació amb el comandament original disponible per tornar enrere |

La [PCB R1](../hardware/primairy-bridge-r1/README.md) fa servir un ESP32-S3 dedicat, dos comparadors TLV7031 i un relé de bypass. Els divisors de transmissió de R1 són sortides de prova. **R22 i R23 es mantenen DNP.** Amb el seu divisor blau de 1,5 kΩ i 1 kΩ, una càrrega resistiva de 6,8 kΩ faria baixar la sortida ideal d'1,32 V a uns **1,21 V**. És un càlcul sobre la càrrega de banc. Amb el seguidor TLC272CP muntat es van mesurar **1,26 V** al blanc en alt amb la mateixa càrrega. La [R2](../hardware/primairy-bridge-r2/README.md) ja incorpora el TLC272CP al blau. El [pla del groc](proxy-r2.md) descriu la comprovació pendent del comandament.

Aquestes mesures permeten revisar l'esquema amb objectius concrets. La fabricació de la PCB activa queda pendent de les proves de driver, alimentació i comportament en cas de fallada.
