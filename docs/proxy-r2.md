# Comprovació del comandament i tancament de la PCB R2

**Punt de represa · 31 de desembre de 2026** · Hitachi RPIM-3.0UNE1NH + HCWA21NEWH · [R2 i esquema](../hardware/primairy-bridge-r2/README.md) · [Protocol](protocol.md) · [Dades de banc](bench-measurements.md) · [Arquitectura i injecció](pcb-proxy.md)

## Objectiu i estat

**Proxy bidireccional amb el comandament original.** El groc porta les consultes i els estats de l'AC a la paret. El blau porta els botons i les respostes del sensor de paret a l'AC. El pont ha de reenviar tots dos fluxos, incloent-hi les trames desconegudes. Quan Home Assistant demani un canvi, el pont esperarà un interval lliure al blau, donarà prioritat al comandament i enviarà una sola ordre a l'AC. La confirmació serà el nou estat rebut pel groc i reenviat a la pantalla.

**Banc actual · [Proxy bidireccional amb NodeMCU-32](proxy-banc.md).** El control local i el de Home Assistant funcionen amb el comandament intercalat després de reiniciar-lo. El NodeMCU conserva el sensor de la paret. La placa R2 encara no s’ha assajat.

| Etapa | Què ens falta per avançar |
|---|---|
| Banc · Dos sentits | Confirmar estabilitat prolongada i arrencada en fred. Hi ha consultes puntuals sense resposta visible. |
| Banc · Injecció | Canvis confirmats des de la paret i HA. Falta provar pulsacions simultànies i recuperació de fallades. |
| D2 · Retorn | Un cop acabada la prova, recuperar el cablejat original i verificar el comandament. |
| E · Abans de fabricar | Decidir R20/R21, alimentació i revisió final de R2. |
| Prototip | Validar els receptors de la PCB, bypass, K1 i retorn per fallada. Repetir el diàleg complet al maquinari definitiu. Assajar també concurrència, FAN, MODE i pèrdua de Wi-Fi. ON/OFF depèn de CN16. |

## Seguiment de les proves

- [x] Llegir l'estat de l'AC pel groc i confirmar FAN, SET i MODE enviats pel blau.
- [x] Confirmar els set bytes a GPIO22 i mesurar 3,1 V entre els pins 8 i 4 del TLC272CP.
- [x] **A1 · Analitzador.** Capturats `7E 06 03 00 00 09 00` als dos canals sobre el mateix taronja, amb 24 transicions per canal i el mateix instant d'inici.
- [x] **B1 · Referència del groc original.** CH1 DC, ×10 a la sonda i al portal. Baix −0,066 V i alt 2,109 V.
- [x] **B1 · Transmissor groc.** Divisor de tres resistències d’1 kΩ verificat en buit amb una trama vàlida a `Y_OUT`.
- [x] **C1 · Firmware.** Versió `2.2.0-yellow-copy.1` compilada i instal·lada per OTA. Registre del CYD verificat amb GPIO35 → GPIO22 i `Y_OUT` separat del comandament.
- [x] **C2 · Còpia al banc.** 147 trames completes i 4.557 bytes idèntics a `Y_OUT` en 42,8 s amb `2.2.0-yellow-copy.3`. Retard d'inici màxim de 3,985 ms.
- [x] **D1 · Recepció puntual.** Tres consultes i respostes correlacionades després de filtrar CH1, amb l'ambient original de 22,7 °C.
- [x] **Proxy NodeMCU.** Després del reset, FAN i SET locals i SET des de HA amb ACK i estat confirmat. [Mostres i seqüència](proxy-banc.md).
- [ ] **D1 · Estabilitat i arrencada.** Aplicar el criteri complet de D abans de tancar R20/R21.
- [ ] **D2 · Retorn.** Restaurar el cablejat original i confirmar el funcionament del comandament.
- [ ] **E · PCB.** Completar la revisió prèvia a la comanda. Les proves físiques del prototip tenen una llista pròpia al final.

### Registre de resultats

| Prova | Data | Resultat i mesures | Captura o observació |
|---|---|---|---|
| Banc inicial | 30/12/2026 | Trama a CH0. CH1 sense transicions abans del final a 0,60 V. | [Taronja i blanc](../protocol/captures/bench/tx-startup-taronja-blanc.kvdat) |
| A1 | 30/12/2026 | Trama completa i suma vàlida a CH0 i CH1, 24 transicions cadascun i 0 µs de diferència a 1 MS/s. | [Dos canals al taronja](../protocol/captures/bench/A1-mateix-taronja.kvdat) |
| B1 · Groc original | 30/12/2026 | Baix −0,066 V, alt 2,109 V, 127,11 µs/bit. Estat de 35 bytes amb suma `0x04C8` vàlida. | [Captura CH1 DC ×10](../protocol/captures/nivells/groc-connectat-b1-x10.csv) |
| B1 · Divisor | 30/12/2026 | Trama `7E 06 03 00 00 09 00`, suma vàlida a `Y_OUT` en buit. 128,24 µs/bit. Mediana dels centres dels bits de −0,175 V i 2,036 V. | [Captura CH1 DC ×10](../protocol/captures/nivells/groc-divisor-b1-x10.csv) |
| C1 | 30/12/2026 | OTA correcte. Versió `2.2.0-yellow-copy.1` confirmada des del CYD. UART invertida a 7.800 baud 8N1, RX GPIO35, TX GPIO22 i llindar RX d'un byte. | [Paquet del banc](../protocol/esphome/primairy-cyd-yellow-copy.yaml) |
| C2 · Observació de la sortida | 30/12/2026 | Trama d'estat de 35 bytes a `Y_OUT`, suma `0x04CC` vàlida, 128,24 µs/bit. Baix −0,175 V i alt 2,073 V, `Y_OUT` en buit. | [Captura CH1 DC ×10](../protocol/captures/nivells/c2-yout-estat-x10.csv) |
| C2 · Comparació simultània | 30/12/2026 | 40,299 s a 1 MS/s i llindar de 0,60 V. Els 4.305 bytes coincideixen en ordre. A l'inici de trama, retard d'1,372 a 2,879 ms. La còpia té pauses internes i el comparador separa 148 ràfegues a CH1 davant de 139 a CH0. | [Groc original i Y_OUT](../protocol/captures/bench/C2-copia.kvdat) |
| C2 · Tasca UART | 30/12/2026 | `2.2.0-yellow-copy.2`, 40,810 s. Els 4.375 bytes coincideixen. Retard d'inici màxim 1,913 ms. Interval màxim entre bytes d'una mateixa trama 3,334 ms. El comparador encara separa dues ràfegues. | [Captura amb tasca UART](../protocol/captures/bench/C2-copia-uart.kvdat) |
| C2 · Tasca UART amb memòria inicial | 30/12/2026 | `2.2.0-yellow-copy.3`, 42,805 s. 126 estats i 21 consultes completes en ambdós canals, 4.557 octets idèntics. Retard d'inici 3,825–3,985 ms. Interval màxim entre inicis de bytes dins de trama 1,283 ms a `Y_OUT`. | [Captura que supera C2](../protocol/captures/bench/C2-copia-precarrega.kvdat) |
| D1 · Càrrega de paret | 30/12/2026 | El comandament ha sortit de l'error quan ha rebut `Y_OUT`, segons l'observació de l'usuari. Amb la paret connectada, el ZOYI ha descodificat una trama de 35 bytes amb suma `0x04D9`, baix −0,139 V i alt 1,674 V. | [Captura CH1 DC ×10](../protocol/captures/nivells/d1-yout-carregat-x10.csv) |
| D1 · Sortida carregada | 30/12/2026 | 70,654 s. CH1 a `Y_OUT` amb 210 estats i 35 consultes vàlids. CH0 al groc costat AC sense transicions registrades. El blau no es va capturar en aquesta prova. | [Registre amb càrrega](../protocol/captures/bench/D1-paret-repos-135256.kvdat) |
| D1 · Respostes observades | 30/12/2026 | 78,336 s. CH0 al blau, cinc respostes vàlides de 22,7 °C. CH1 a `Y_OUT` amb soroll. El descodificador habitual no recupera consultes. El filtratge específic permet associar-ne tres a respostes de la mateixa gravació. | [Respostes](../protocol/captures/bench/D1-respostes-blau-extracte.csv) · [Mostres dels dos canals](../protocol/captures/bench/D1-finestres.zip) |
| D1–D2 | — | Estabilitat, arrencada, pantalla, marge i retorn pendents | — |

### D1 · Comprovació de les parelles recuperades

En treure el groc va aparèixer FE. Segons l'usuari, l'error va desaparèixer en intercalar el pont. A la gravació `D1-paret-respostes-140231.kvdat`, tres consultes `7E 06 03 17 00 20 00` a CH1 van seguides de `7E 07 83 17 D7 02 7A 01` a CH0. Les sumes són vàlides i els retards entren dins del rang observat amb el cablejat original. Els temps són relatius a l'inici de la mateixa gravació.

| Inici consulta CH1 (µs) | Inici resposta CH0 (µs) | Final consulta → inici resposta |
|---:|---:|---:|
| 902812 | 963187 | 51,466 ms |
| 32556083 | 32616204 | 51,214 ms |
| 70599013 | 70655599 | 47,672 ms |

**Límits.** Les cinc finestres es van seleccionar a partir de respostes vàlides. Les altres dues queden sense consulta completa verificable. Les tres parelles acrediten recepció puntual. No es pot calcular una taxa d'èxit ni combinar les 35 consultes de l'altra captura amb aquestes respostes. Amb CH0 al blau, una segona lectura del ZOYI al groc va resultar incompleta. La causa de la degradació queda oberta.

**Reproducció.** Executar `python3 -B protocol/check_d1_windows.py`. El [comprovador](../protocol/check_d1_windows.py) llegeix cinc finestres de 150 ms sense filtrar, cadascuna des de 130 ms abans d'una resposta. Dins del ZIP el directori indica l'inici en µs i cada fitxer CH0/CH1 conté un octet 0 o 1 per µs. A CH0 s'aplica el filtre habitual de polsos de menys de 10 µs. A CH1 s'uneixen alts separats per un baix d'1 µs i es descarten els alts inferiors a 70, 90 o 110 µs en tres passades. Les tres recuperen les mateixes parelles amb la ràfega completa i la suma correcta. És una anàlisi retrospectiva del registre sorollós. Per validar l'estabilitat cal una finestra contínua avaluada amb el descodificador habitual.

## Què sabem

| Camí | Resultat i evidència | Decisió |
|---|---|---|
| AC → groc → LM393 → GPIO35 del CYD | Estat, ambient, SET, mode, ventilador i ACK llegits. [Mesures](bench-measurements.md) i [registre de HA](primairy-diagnostics.md). | Conservar l'entrada de banc. |
| GPIO22 → taronja → divisor 15 kΩ / 10 kΩ → TLC272CP → 100 Ω → blanc → blau de l'AC | [29 bytes al banc](samples/esp32-fan-bench.csv). Amb la paret separada del blau, l'AC va confirmar FAN 3 → 2. També es van provar MODE i SET. [Resultats](pcb-proxy.md#exemple-reproduïble-i-firmware). | Conservar l'etapa blava R2. No repetir les ordres per demostrar que l'AC les accepta. |
| Comandament → blau → AC | El comandament envia els botons, respon a l'arrencada i aporta l'ambient. [Captures originals](../protocol/captures/kingst/). | En proxy conservar aquestes respostes. El sensor de paret es conserva. |
| ESP32 → groc de paret | FE va desaparèixer amb el pont. Una trama de 35 bytes amb alt d'1,674 V sota càrrega i tres parelles d'ambient recuperades. | Recepció puntual demostrada. Pendent validar estabilitat, arrencada i marge. |
| PCB física | R2 traçada, [ERC](../hardware/primairy-bridge-r2/review/erc.txt) i [DRC](../hardware/primairy-bridge-r2/review/drc.txt) desats. La prova real va ser a la protoboard. | Revisar el groc i l'alimentació abans de fer la comanda. |

La paret **rep estats i consultes** al groc. Les ordres FAN, SET i MODE les rep la unitat pel blau. Per actualitzar la pantalla després d'una ordre de HA, el pont ha de retornar l'estat que l'AC ha acceptat. Un ACK genèric sol no confirma que la consigna hagi canviat. CN16 conserva la seva prioritat sobre l'encesa.

### Per què canviem la prova

En separar l'AC, el comandament perd els estats que normalment rep cada ~300 ms. La [captura de l'arrencada original](samples/startup.csv) conté 14 consultes `03 00` en dos grups, 12 ràfegues `FC …`, text i octets `88` de paret i dues respostes `83 00` a +1,877 i +1,979 s. Després hi ha nou estats `01 03`, la primera consulta d'ambient a +3,895 s, la resposta a +3,950 s i el primer estat normal a +5,093 s. Temps relatius a la primera consulta vàlida. No sabem quins missatges són imprescindibles ni quan la paret surt de FE.

La configuració anterior **2.2.0-startup-test.2** enviava **una sola** consulta `7E 06 03 00 00 09 00` i es desarmava. Va servir per comparar les sondes al banc. La versió instal·lada **2.2.0-yellow-copy.3** reenvia el trànsit real. Les dues configuracions de prova es conserven al projecte. [Enviament únic](../protocol/esphome/primairy-cyd-startup-test.yaml) · [Reenviament](../protocol/esphome/primairy-cyd-yellow-copy.yaml).

> **Canvis de connexió** · Aturar la unitat amb el control habitual. Tallar i verificar absència de tensió al Hitachi i al banc abans de moure fils o sondes. Amb CN16 en OFF la placa pot continuar alimentada. Treballar només al tram de baixa tensió amb aïllament i retorns de GND verificats, incloent USB, ordinador i instruments. Si hi ha dubtes, aturar la prova. [Masses i sondes](https://www.tek.com/en/documents/primer/setting-and-using-oscilloscope) · [Precaucions del muntatge](hardware.md). Mai unir dues sortides actives, portar el GPIO directament al Hitachi o aplicar 12 V al CYD.

## A · Distingir la sonda de la sortida del banc

**Muntatge de la captura inicial** · CYD per USB, massa del LA al GND del CYD. CH0 al taronja GPIO22 i CH1 al blanc després dels 100 Ω. Els noms antics «RX Yellow» i «TX Blue» de KingstVIS no descriuen aquests dos punts. La [captura de 9,489 s](../protocol/captures/bench/tx-startup-taronja-blanc.kvdat) té 24 transicions a CH0 abans del final i zero a CH1. A 5,962233 s es descodifiquen els set bytes correctes al taronja. Això comprova CH0 i el firmware, però deixa oberts la pinça CH1, la connexió i el nivell del blanc. El LA només distingeix nivells respecte a 0,60 V.

S'han mesurat **3,1 V entre els pins 8 i 4** del TLC272CP. La [fitxa TI, §4.2–4.3](https://www.ti.com/lit/ds/symlink/tlc272.pdf) indica mínim de 3 V per a la versió C. El marge és de 0,1 V en aquesta lectura estàtica. Cal observar possibles caigudes si apareixen errors. La taula a 5 V no garanteix l'excursió de sortida a 3,1 V. No deduir el nivell del GPIO de la tensió d'alimentació del xip.

1. Amb l'USB del CYD tret, deixa CH0 al taronja i mou **només la pinça d'entrada CH1** del blanc al mateix taronja. GND queda a GND. Mantén el blanc lliure. Torna a alimentar. KingstVIS a 1 MS/s, dos canals, 0,60 V, UART invertida 7.800 8N1. Inicia captura, arma i envia una vegada. Desa `A1-mateix-taronja.kvdat`.
2. **Han de sortir els mateixos set bytes als dos canals**. Si falta CH1, intercanvia les puntes/cables d'entrada amb la placa apagada i revisa habilitació i contacte. Si falta als dos canals, comprova inici de captura i armat. No diagnostiquis el TLC a partir d'una sonda sense verificar.
3. **Diagnòstic opcional del blanc, independent del groc** · Amb les dues sondes verificades, repeteix amb CH1 al blanc i CH0 al taronja. Si el blanc segueix mut, segueix la cadena amb el ZOYI, un punt per enviament, DC, factor igual a la sonda i al portal. Disparador de pujada, ~0,60 V, 2 ms/div. Una consulta dura ~9 ms. Un multímetre en DC pot perdre-la.
4. **Només si falla el blanc** · pin 3 ≈ 0,4 × alt real del GPIO, pin 1 ha de seguir el 3 i el blanc ha de seguir l'1. Primer punt on desapareix el pols → revisar divisor i massa, pont 1–2 i alimentació, o 100 Ω i contacte del blanc, respectivament. Comprovar continuïtat només sense tensió. [Pins i prova estàtica](tx-bench.md). El blanc havia donat 0,18 / 1,26 V amb 6,8 kΩ. Si el LA funciona, podem passar a B i deixar la investigació del blanc per a la comprovació del blau a la PCB.

## B · Provar exactament la sortida groga de R2

**El blanc antic és la sortida del circuit blau.** A R2, el groc té un altre circuit. Connectar el blanc antic al groc provaria una alternativa de ~1,3 V i no validaria R20/R21. Per decidir amb un sol muntatge, reproduir el divisor de la R2 en una filera lliure de la protoboard.

1. **Referència original confirmada.** Punta a mig cable groc amb els dos extrems connectats i massa al GND del comandament. Sonda i portal ×10, DC, 1 V/div, 10 ms/div i ~653,6 kSa/s. Els nivells centrals dels bits són −0,066 V i 2,109 V (excursió ~2,18 V). El pic a pic brut de 5,33 V inclou pics curts i no representa els dos nivells lògics. La captura antiga RX17 queda com a antecedent. [CSV](../protocol/captures/nivells/groc-connectat-b1-x10.csv).
2. Amb el CYD desalimentat, separar el taronja del divisor blau de 15 kΩ. Deixar el blanc antic aïllat. Muntar la sortida de prova següent **fora del Hitachi**. Etiquetar el nou fil `Y_OUT`. En R2 equival a TP13, abans de R23.

~~~text
P3 GPIO22 (taronja) ──┬── 1 kΩ (R20) ──●── Y_OUT (nou)
                       │                │
                    47 kΩ (R17)       2 kΩ (R21)
                       │                │
GND del CYD ───────────┴────────────────┘
~~~

3. Repetir el pols de prova amb CH0 al taronja i CH1 a Y_OUT. Verificar bytes i mesurar amb el ZOYI l'alt, el baix i els flancs a Y_OUT. En buit, alt ideal = ⅔ de l'alt real del GPIO, uns 2,20 V si fa 3,30 V. Resistència de sortida ideal ~667 Ω. La càrrega de la paret és desconeguda. No afegir els 6,8 kΩ del blau. **Si la referència original és diferent o hi ha sobretensió, aturar-se abans de connectar la paret.** Ajustar el divisor segons les mesures, sense pujar la tensió a cegues.


**Muntatge verificat.** Una resistència d’1 kΩ del GPIO22 a `Y_OUT` i dues d’1 kΩ en sèrie de `Y_OUT` a massa. Amb el ZOYI a 1 V/div, 5 ms/div, DC ×10 i 1,299 MSa/s, el descodificador mesura medianes de −0,139 V i 2,036 V dins de la trama. Prenent la mediana de la part central de cada bit, els valors són −0,175 V i 2,036 V. El pic a pic brut és 3,371 V. La prova amb càrrega es recull a D1.

**Control directe del ZOYI.** Si el navegador no exposa la pestanya, [openosc_usb.py](../protocol/openosc_usb.py) permet consultar el port USB, armar una captura i extreure el CSV de CH1 sense dependre del navegador. Tancar la connexió Web Serial del panell allibera el port. El nom del dispositiu pot canviar en reconnectar-lo. El 30/12 es va recuperar el registre aturat i es va poder armar una altra captura amb estat `WAIT`. [Referència SCPI d’OpenOSC](https://github.com/bve/OpenOSC/wiki/SCPI-Reference).

## C · Firmware i comprovació de la còpia al banc

1. **Firmware instal·lat.** GPIO35 rep la sortida digital del LM393 i GPIO22 en reprodueix el trànsit a través de R20/R21. Una tasca dedicada llegeix i escriu la UART. El descodificador d'estats consulta una cua separada i publica en paral·lel. El reenviament conserva els bytes rebuts, incloent-hi dades sense trama i escapaments. Treballa localment i en repòs físic baix.
2. **Comparació amb el cablejat original intacte.** Connectar TEST del LM393 en paral·lel al groc original i unir les masses verificades. Deixar `Y_OUT` separat del Hitachi. CH0 del Kingst al groc original i CH1 a `Y_OUT`. Capturar 30 s i comparar els bytes físics i el retard de cada ràfega. El criteri inicial és cap pèrdua ni duplicat, polaritat correcta i retard ≤5 ms d'inici a inici. Si la captura mostra una discrepància, corregir-la abans de D1.

**Resultat de `2.2.0-yellow-copy.1`.** CH0 conté 119 trames d'estat i 20 consultes d'ambient. Els dos canals donen 4.305 octets i 16.154 transicions cadascun. Concatenant els bytes descodificats de cada canal, les dues seqüències són idèntiques. Totes les trames comencen a sortir abans de 2,9 ms, amb mediana d'1,725 ms. Dins d'una trama, l'interval màxim entre inicis de bytes puja d'1,271 ms a CH0 a 14,518 ms a CH1. El retard màxim d'un byte respecte del seu original és de 15,260 ms, amb 23 bytes per sobre de 5 ms. Aquestes pauses superen el criteri d'agrupació del comparador, de 2,5 ms entre inicis de bytes. Es desconeix el marge del comandament. Aquesta versió es va descartar.

La versió `.2` dona prioritat al reenviament en una tasca que es desperta quan arriba un byte de la UART. La publicació d'estat i el diagnòstic queden al bucle habitual i llegeixen còpies d'una cua separada. La versió `.3` acumula fins a tres bytes a l'inici de cada ràfega per donar marge al transmissor i conservar la continuïtat dins de les trames.

**Resultat de `2.2.0-yellow-copy.3`.** C2 superat. Les 147 trames completes de la captura coincideixen byte a byte. El retard d'inici té una mediana de 3,877 ms i un màxim de 3,985 ms. El retard màxim de qualsevol byte és de 4,368 ms. El màxim interval entre inicis de bytes dins d'una trama és d'1,272 ms a l'original i 1,283 ms a la còpia. Per reproduir la comparació, utilitzar els esdeveniments amb inici entre **256422 i 42500894 µs**. Els fragments dels dos extrems corresponen a l'inici i l'aturada de la captura. El test en repòs no inclou l'arrencada en fred ni la càrrega elèctrica de la paret. Es comproven a D1.

## D · Referència de la prova només del groc

Aquest dibuix descriu el muntatge anterior amb el blau directe. Per al muntatge dels dos sentits, segueix la [guia de banc](proxy-banc.md).

~~~text
UNITAT AC              BANC CYD, només groc                      COMANDAMENT
groc AC ──► TEST LM393 ─► GPIO35 ─► còpia ─► GPIO22 ─► R20/R21 ─► groc paret
                                                        Y_OUT ● CH1
blau AC ◄─────────────────────────────────────────────────────●── blau paret
                                                              CH0
vermell +12 V ─────────────────────────────────────────────────── vermell
negre GND ────────────────┬────────────────────────────────────── negre
                          └─ GND banc i LA, retorn verificat
~~~

| Connexió | Posició durant D1 |
|---|---|
| Groc costat AC | Només a TEST del LM393, com a font. Sense pont directe a la paret. |
| Groc costat comandament | A Y_OUT i CH1. Sense contacte amb el groc de l'AC. |
| Tots dos blaus | Units directament com d'origen. CH0 només escolta el blau. |
| Vermell i negre | Continuen d'origen. CYD amb la seva alimentació USB independent. |
| Blanc antic del TLC | Lliure i aïllat. Cap transmissor afegit al blau. |

Amb el muntatge fixat i el comportament sense alimentació verificat, tenir el reenviament local a punt abans de la primera trama de la unitat. Evitar qualsevol retroalimentació cap a un extrem apagat. Iniciar la captura abans del retorn de la tensió al Hitachi. Mantenir l'ordre externa en OFF, com a l'arrencada de referència. No enviar ordres de HA ni prémer botons durant la captura inicial.

**Prova de recepció** · CH1 ha de registrar `7E 06 03 17 00 20 00` arribat a la paret i CH0 una resposta vàlida `7E 07 83 17 xx xx ll hh`. L'ambient és (valor de 16 bits en ordre baix–alt − 500) / 10. Verificar suma i escapament. En l'[exemple real](samples/startup.csv), `DB 02` equival a 23,1 °C i la suma conté un `7E` escapat. Guardar la traça amb el groc carregat i verificar que no hi ha retallades, oscil·lacions o caiguda excessiva respecte a l'original.

**Criteri proposat per acceptar el groc** · Una resposta correlacionada prova recepció puntual. Per mantenir R20/R21 demanem també arrencada sense FE persistent, almenys 10 parelles seguides, 60 s de funcionament estable sense consultes completes perdudes, estat coherent a pantalla i marge elèctric revisat amb la paret connectada. Revisar a mà els límits de captura. Comparar més endavant un canvi real i reversible de FAN amb l'estat confirmat quan l'equip estigui habilitat. No cal activar l'aire només per comprovar la sonda.

| Resultat | Acció |
|---|---|
| CH1 sense trànsit | Buscar-lo al groc de la unitat i a la sortida del LM393. Si arriba a GPIO35 però no a Y_OUT, revisar firmware, connexió i divisor. |
| Y_OUT correcte en buit, degradat en càrrega | Revisar càrrega i flancs. Si cal, dimensionar una etapa de sortida que reprodueixi el groc mesurat. El segon canal del TLC a 3,1 V no té garantida una sortida de 2,2 V per aquesta prova. |
| CH1 correcte i CH0 sense resposta o FE persistent | Tornar a l'original. Comparar inici, trames brutes, intervals i latència amb la captura bona. Verificar la presa del blau. No repetir consultes aïllades ni augmentar tensió sense evidència. |
| Respostes vàlides però estat de pantalla incorrecte | Comprovar que també passen els 35 bytes de cada estat, incloent `01 03` i `01 02`. Una resposta d'ambient no acredita la sincronització de pantalla. |
| Passa D1 | Conservar el circuit groc provat amb els seus valors reals i guardar-ne l'evidència. Fer D2 i continuar amb la revisió de fabricació. |

**D2 · Retorn al cablejat original** · En acabar la captura, o abans si apareix FE persistent, alguna anomalia elèctrica o es perd el reenviament, aturar la prova. Sense tensió, separar Y_OUT i la presa de prova, tornar a unir groc amb groc i comprovar que blau, vermell i negre continuen originals. Verificar estat de paret i trànsit normal en restaurar el servei. Cap canvi de firmware amb el comandament depenent del pont. Conservar les captures del problema.

## Fitxers i comprovació reproduïble

Desar KingstVIS a 1 MS/s, canals 0 i 1, tota la finestra, sota `protocol/captures/bench/`. Registrar nom, data, versió, extrems, factor de sonda, alimentació, baix/alt, FE, temps, càrrega i resultat. [Comprovador local](../protocol/proxy_check.py) sense accés a l'equip, des de l'arrel del projecte.

~~~sh
python3 -B protocol/decodifica.py --llindar 1.0 protocol/captures/nivells/groc-connectat-b1-x10.csv
python3 -B protocol/proxy_check.py pulse protocol/captures/bench/tx-startup-taronja-blanc.kvdat
python3 -B protocol/proxy_check.py wall protocol/captures/kingst/hitachi-repos-50s.kvdat
python3 -B hardware/primairy-bridge-r1/bench.py --replay
~~~

| Fitxer a desar | CH0 / CH1 | Mode de proxy_check.py |
|---|---|---|
| A1-mateix-taronja.kvdat | GPIO22 / GPIO22 | `pulse` |
| A2-blanc.kvdat (opcional) | GPIO22 / blanc antic | `pulse` |
| B1-divisor.kvdat | GPIO22 / Y_OUT | `pulse` |
| C2-copia.kvdat | Groc AC / Y_OUT lliure | `mirror` |
| D1-paret.kvdat | Blau original / groc paret regenerat | `wall --swap-channels` |

Amb el muntatge D1 actual, executar `python3 -B protocol/proxy_check.py wall protocol/captures/bench/D1-paret.kvdat --swap-channels` quan es disposi de la nova captura. Les etiquetes antigues de KingstVIS estan invertides respecte de les puntes físiques. El registre de 70,654 s només permet comptar trames de sortida.

Per a una captura nova, substituir el mode i el camí de l'ordre `proxy_check.py pulse` pels de la taula.

L'ordre `proxy_check.py pulse` retorna `CHECK` i codi 1 per la falta de trama al blanc, resultat esperat de l'arxiu històric. L’ordre `proxy_check.py wall` dona 25/25 parelles en 50 s. Les sis captures originals contenen 2.502 trames vàlides, 26 grups bruts i 299 parelles d'ambient amb 37,06–111,25 ms entre final de consulta i inici de resposta. És una distribució observada, no un límit del protocol. El comparador comprova ràfegues UART descodificades. No avalua voltatges ni garanteix la forma de cada flanc. `wall` compta parelles adjacents i requereix revisió de retards, interrupcions i estat visual.

## E · Què queda per tancar la R2

**Abans de demanar un prototip**

- [ ] Adjuntar la prova D1 i decidir R20/R21. R2 actual té R17 de 47 kΩ, R20 d'1 kΩ, R21 de 2 kΩ i R23 obert. U7B queda de reserva. Blau R18/R19 de 15/10 kΩ, U7A i R24 de 100 Ω fins a TP12. [Xarxes i DNP reals](../hardware/primairy-bridge-r2/connections.tsv).
- [ ] Definir com alimentar el prototip. El comandament va consumir 19,2–37,7 mA, mitjana 26,1 mA. El límit de CN6 continua desconegut. Preveure alimentació de banc adequada i separada de CN6 si no es pot garantir el marge per ràdio, arrencada i bobina. No tancar F1 per deducció. Ajornar la branca de pantalla de 5 V, seguir amb el CYD per USB. [Consum](bench-measurements.md#consum-de-lalimentació-del-comandament).
- [ ] Revisar connectors i polaritat, proteccions, retorns, desacoblament, accessibilitat dels punts de prova, encapsulats, límits i BOM. Repetir ERC, DRC i comprovació de xarxes després dels canvis. Resoldre o justificar els avisos. Actualitzar l'arxiu de fabricació de R2, sense barrejar els fitxers JLCPCB de R1.

**Quan arribi el primer prototip**

- [ ] Començar en bypass. Les nou omissions actuals inclouen F1, R1 de bobina, R22 i R23, F2, D2, C2, U3 i J3. Comprovar continuïtat NC i que els dos TLV7031 no alteren les línies amb i sense alimentació. Validar TP9–TP13 abans d'habilitar cap transmissor. En R2, GPIO4/5 són RX/TX de la unitat i GPIO6/7 RX/TX de la paret. [Pins ESP32-S3-WROOM-1](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf).
- [ ] Mesurar alimentació sota càrrega i reinici. Validar K1, rebot, temporització, watchdog, desarmat i retorn físic a bypass sense xarxa. K1 commuta els dos fils alhora, així que la prova D1 amb un sol fil es fa a la protoboard. Muntar ponts només quan les etapes estiguin qualificades i amb la placa apagada.
- [ ] Entrar en proxy transparent quan els dos sentits estiguin preparats i en repòs. Validar diàleg bidireccional, resposta original del sensor, botons, arrencada i recuperació. Mesurar latència i pèrdues amb captures abans/després. Només llavors injectar FAN, SET i MODE d'un en un. Prioritat al trànsit original. Verificar resposta, estat de la unitat i pantalla. Assajar també concurrència, caiguda de Wi-Fi i reset. [Arbitratge](pcb-proxy.md#reenviament-injecció-i-sensor-original).
- [ ] Documentar per separat ON/OFF natiu amb la configuració real de CN16 i el mode AUTO. Ni un BME680 ni repetir la caracterització del blau són requisits per demostrar el camí groc.
