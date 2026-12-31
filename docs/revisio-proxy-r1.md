# Revisió de la PCB R1 davant del circuit provat

**Decisió posterior** · S'ha adoptat el seguidor del banc per al blau a [TX R2](../hardware/primairy-bridge-r2/README.md). La comparació amb el divisor queda com a referència de R1.

**28 de desembre de 2026 · Hitachi RPIM-3.0UNE1NH + HCWA21NEWH**
[Mapa interactiu per blocs](proxy-r1.html) · [Mesures i muntatge](pcb-proxy.md) · [Esquema i PCB](../hardware/primairy-bridge-r1/README.md) · [Comprovacions de disseny anteriors](../hardware/primairy-bridge-r1/REVIEW.md)

**Decisió recomanada.** Prioritzar el proxy bidireccional amb el comandament original. Mantindria les dues UART, el retorn físic a bypass i les dues entrades de mesura. Simplificaria els accessoris. Abans de canviar el circuit de sortida provaria el divisor blau de R1 al costat del seguidor que ja ha funcionat. **Ajornaria la fabricació** fins a resoldre el groc, les sortides sota càrrega i l'alimentació.

## Quantes peces aporta realment el proxy?

[![Mapa de la R1 amb els components agrupats per funció](images/proxy-r1.png)](proxy-r1.html)

Obre [el mapa HTML](proxy-r1.html) localment per seleccionar cada bloc i veure la funció de cada referència.

La vista de KiCad conté **69 posicions**. Hi ha 4 forats i 13 punts de prova de coure. Queden **52 posicions de compra**, 43 previstes i 9 sense muntar (DNP). De les 43, **30 són resistències o condensadors**. Els grups són excloents i corresponen al [llistat elèctric R1](../hardware/primairy-bridge-r1/connections.tsv).

| Funció | Referències | Previstes | DNP | Decisió |
|---|---|---:|---:|---|
| Connexions | J1, J2 | 2 | 0 | Conservar i marcar clarament UNIT / WALL |
| Dos receptors i referència comuna | U5, U6, R10–R15, C9–C11 | 11 | 0 | Conservar els dos canals |
| TX blau cap a la unitat | R16, R18, R19, R22 | 3 | 1 | Provar amb càrrega |
| TX groc cap a la paret | R17, R20, R21, R23 | 3 | 1 | Mesurar abans de fixar valors |
| Bypass i supervisió | K1, U4, Q1, D3, C3, C4, R1–R6 | 11 | 1 | Conservar la recuperació independent del programari |
| Processador, arrencada i servei | U1, C5–C8, R7, R8, J4 | 8 | 0 | Mantenir l'accés local de programació |
| Entrada i regulació de 3,3 V | F1, D1, C1, U2 | 3 | 1 | Qualificar potència i protecció |
| Sortida de 5 V per al CYD | F2, D2, C2, U3, J3 | 0 | 5 | Prescindible amb pantalla independent |
| Sonda pròpia 1-Wire | J5, R9 | 2 | 0 | Opcional si es conserva el comandament |
| **Total** | | **43** | **9** | **Configuració inicial de bypass** |

**Compte amb la comparació.** Al banc el CYD ja incorporava processador, alimentació, desacoblament, arrencada i programació. Només calia afegir un RX i un TX. A R1 les 43 peces corresponen a la configuració de precaució amb F1 obert, sense alimentació del pont des de J1. Muntar la llista tal com està deixa el comandament en bypass. R1 (resistència) interromp la bobina i R22/R23 separen els dos TX. **No s'han de pontar per intentar activar el proxy.**

Si eliminem la branca de pantalla i reservem J5/R9 sense muntar, estalviem dues peces muntades i podem alliberar l'espai de la branca de 5 V. Si també eliminem les dues petjades de sonda, queden **45 posicions de compra** possibles per al pont (52 − 5 − 2), incloses les quatre posicions pendents de qualificació. Això és una estimació amb la topologia actual. El nombre final dependrà dels drivers. Mantindria els dos pads de prova de sortida i la resta de TP durant el primer prototip.

## Comparació per sentit

| Trajecte | Banc amb CYD | PCB R1 en mode actiu proposat | Conclusió |
|---|---|---|---|
| Unitat → ESP32 | Groc → LM393 → GPIO35 | J1.4 → U5 → GPIO4 | Mateix principi i llindar nominal, comparador diferent |
| ESP32 → unitat | GPIO22 → 15 kΩ / 10 kΩ → TLC272CP → 100 Ω → blanc → blau de la unitat | GPIO5 → 1,5 kΩ / 1 kΩ → TP12 → R22 → K1 → J1.3 | L'ordre FAN va funcionar amb el seguidor. El divisor de R1 encara s'ha de provar |
| Paret → ESP32 | Blau de paret separat en enviar des del CYD. Capturat abans amb l'analitzador | J2.3 → U6 → GPIO6 | Cal provar U6 amb la font original amb K1 en les dues posicions |
| ESP32 → paret | El groc original arribava directament a la paret | GPIO7 → 1 kΩ / 2 kΩ → TP13 → R23 → K1 → J2.4 | Falta demostrar que la paret llegeix consultes i estats regenerats |

La UART de la unitat rep pel groc i escriu pel blau. La UART de paret rep pel blau i escriu pel groc. El firmware creua les dues UART. Els GPIO4–9 concorden amb els pins de [l'ESP32-S3-WROOM-1, pàg. 11–14](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf). UART0 queda a J4 per al servei. La configuració de GPIO del CYD s'ha de substituir en el firmware del pont.

## Punts que condicionen la fabricació

### 1 · El groc és la prova decisiva

El valor de 2,21 V prové d'una correcció de sonda encara pendent de confirmar. Llegir la línia amb el LM393 només demostra que travessa el nostre llindar. El comandament pot requerir un altre nivell, una altra impedància o una polarització determinada. Amb K1 actiu la unitat perd la càrrega original de paret i veu principalment l'entrada de 80 kΩ d'U5. També canvia la càrrega que veu el TX del comandament al blau. Cal observar tots dos emissors en aquest estat.

**Criteri funcional.** Comparar la [consulta original i la seva resposta](protocol.md) amb la prova regenerada. La paret ha de rebre `7E 06 03 17 00 20 00` i respondre pel blau amb `7E 07 83 17 …` vàlid i temperatura coherent. Verificar també que actualitza la pantalla amb estats reals, tant en marxa com en aturada. Mantenir un únic transmissor connectat a cada receptor. Vegeu la [fitxa de captura del groc](pcb-proxy.md#fitxa-per-repetir-les-mesures-del-groc).

### 2 · El divisor blau és més simple que el circuit de banc

Amb GPIO ideal de 3,3 V, la tensió en buit és `V₀ = 3,3 × Rbaix / (Ralt + Rbaix)`. La resistència de sortida és `Rs = Ralt ∥ Rbaix` i amb una càrrega resistiva `RL` el nivell serà `V₀ × RL / (Rs + RL)`.

| Sortida | En buit | Rs | Càrrega 6,8 kΩ | Càrrega 1 kΩ |
|---|---:|---:|---:|---:|
| R1 blau · R18/R19 | 1,320 V | 600 Ω | 1,213 V | 0,825 V |
| R1 groc · R20/R21 | 2,200 V | 667 Ω | 2,004 V | 1,320 V |
| Banc blau · TLC272CP + 100 Ω | Sense dada comparable | 100 Ω externs més el seguidor | **1,26 V mesurats**, baix 0,18 V | Sense mesura |

Els 6,8 kΩ simulen un punt de treball del blau. Al groc només són un exemple matemàtic. Els 1 kΩ il·lustren sensibilitat a la càrrega. La [referència del blau original](bench-measurements.md) va donar 1,453 V en buit i 1,326 V connectat. Una estimació molt aproximada de la resistència aparent seria 127 mV / 0,20 mA ≈ 635 Ω. El corrent ve de captures separades amb 100 Ω afegits i poca resolució. La semblança amb els 600 Ω de R1 justifica provar el divisor, sense assumir que reprodueix l'emissor. La tensió en buit també és diferent.

**Decisió de banc.** Comparar divisor i seguidor per separat amb el mateix patró invertit, alimentació, cable i càrrega. Mesurar nivells, soroll, temps d'establiment, repòs durant reset i marge davant del llindar del receptor real. Repetir amb una trama vàlida i comprovar la resposta. Si el divisor conserva marge i la forma d'ona, és l'opció més simple. Si falla, tornar a una etapa de sortida amb seguidor i resistència sèrie. El [TLC272CP, pàg. 4–5](https://www.ti.com/lit/ds/symlink/tlc272.pdf) admet 3,3 V en la versió C, però els valors de sortida a 5 V no garanteixen 2,2 V amb alimentació de 3,3 V i la càrrega de paret.

### 3 · El bypass protegeix una funció que el banc no tenia

En repòs K1 uneix 11–12 i 21–22. En actiu uneix 11–14 i 21–24. Els comuns estan als receptors correctes, J1.3 i J2.4. Els dos pols es mouen junts. Activar la bobina amb R22 o R23 absent deixa almenys un receptor sense el transmissor previst. Un groc permanentment directe impediria escriure cap a la paret amb aquesta arquitectura.

El [G6K-2P, pàg. 3 i 6](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf) especifica fins a 3 ms d'actuació i 3 ms d'alliberament en les condicions de fitxa. A 7.800 baud, 3 ms equivalen a 23,4 bits. **K1 selecciona el mode i es manté estable durant la injecció.** Mesurar el retard amb el díode D3, el rebot i la continuïtat en microcàrrega. La caiguda a bypass pot truncar una trama i cal comprovar la recuperació posterior.

U4 rep ARM a CLR i BEAT a B, amb A a GND. Segons [TI SN74LVC1G123, pàg. 12–14](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf), pujar CLR amb B alt també pot disparar el monoestable. **Inicialitzar BEAT baix, mantenir ARM baix fins que les dues sortides estiguin en repòs i armar només en una finestra quieta.** Comprovar TP8 i els dos pols de K1 durant arrencada, bloqueig i reinici. El producte RC de 100 ms és orientatiu. Q1 té conducció caracteritzada a 2,5 V de porta [AO3400A, pàg. 1–2](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf). El pols de salut ha de dependre del progrés real del pont, independentment de la Wi-Fi.

### 4 · Alimentació i entrades

- Els [TLV7031DBVR, pàg. 3, 6 i 18](https://www.ti.com/lit/ds/symlink/tlv7031.pdf) tenen sortida push-pull, histèresi i entrada d'alta impedància amb VCC absent. Els pins 1–5 coincideixen amb OUT, GND, IN+, IN− i VCC. Les variants S i L canvien el pinout. El [LM393 de banc, pàg. 17](https://www.ti.com/lit/ds/symlink/lm393.pdf) requeria el pull-up de 4,7 kΩ perquè la sortida és de col·lector obert. R1 pot prescindir-ne. La referència de 0,30 V i l'atenuació 33/80 donen un llindar nominal de 0,727 V a la línia.
- Els divisors continuen carregant cada font fins i tot sense VCC. A 1,326 V són uns 16,6 µA i a 2,21 V serien 27,6 µA. El díode de pinçament extern del banc queda absent a U5/U6. D3 protegeix la bobina. Cal comprovar transitoris negatius, ESD, estat sense alimentació i efectes de la connexió del cable. La prova del díode amb el multímetre no el qualifica per a producció.
- El comandament va consumir 19,2–37,7 mA durant el registre. Amb les hipòtesis de [bench.py](../hardware/primairy-bridge-r1/bench.py), el pont i el relé afegirien **194,4 mA** sense pantalla. Aquesta xifra depèn de suposar 550 mA a 3,3 V, 85 % de rendiment i 0,5 V de caiguda. Cal conèixer la capacitat de CN6 i mesurar arrencada, ràdio i caigudes amb el comandament alimentat. Si cau la font comuna, el bypass tampoc recupera la paret.
- F1 és una reserva de 500 mA ràpid. [TRACO TSR 1, pàg. 2](https://www.tracopower.com/products/tsr1.pdf) indica 1,25 A lent per al model de 3,3 V i demana valorar l'aplicació. Cal coordinar la protecció amb la font, el cable i el corrent d'arrencada abans d'escollir el fusible. R1 comparteix massa i no incorpora aïllament galvànic.

## Prova d'acceptació del proxy

1. **Banc separat.** Qualificar els quatre camins anteriors i el retorn a bypass. Verificar continuïtat en repòs, absència de dos emissors en paral·lel, reset, tall del batec i fallada de la font. Amb xarxa desconnectada el reenviament local ha de continuar.
2. **Reenviament sense ordres noves.** Comparar TP4 → TP6 i TP5 → TP3 amb el mateix rellotge. Conservar bytes crus, escapaments, arrencada i pauses. Mesurar la latència per sentit. Una UART 8N1 triga 1,28 ms per byte. Esperar una ordre sencera abans de reenviar-la afegeix uns 37 ms. Les sis captures inclouen cinc solapaments estimats i 26 grups crus. Evitar bloquejar un sentit mentre es processa l'altre.
3. **Ambient original.** Reenviar cada consulta i la resposta de paret intactes. L'ESP32 no genera una segona resposta. Mesurar el temps de retorn i comparar amb els 37,06–111,25 ms observats en 299 parelles originals. Són valors observats, no els límits del protocol. Per a ordres pròpies que requereixin ambient, usar la darrera mostra de paret vàlida i recent. Ajornar-les si falta.
4. **Injecció.** Una cua per destí, prioritat per als missatges originals i una ordre pròpia pendent com a màxim. No intercalar bytes. Posposar la injecció durant una consulta d'ambient. Un cop iniciada, completar la trama i conservar les ordres concurrents de paret. Provar FAN, SET i MODE i comprovar tant l'estat groc com la pantalla. L'ACK genèric no identifica l'origen. Verificar com reacciona el comandament a un ACK que no ha demanat abans de decidir si cal filtrar-lo. Conservar CN16 i comprovar l'efecte d'una ordre que el relé extern torna a imposar.
5. **Cap a la paret.** Reproduir primer consultes i estats reals. Permetre substitució només de trames identificades, amb longitud, suma i escapament recalculats. No inventar estats per confirmar ordres. La capacitat elèctrica de transmetre en tots dos sentits no valida totes les ordres possibles.

## Abast i verificacions

| Comprovació | Resultat de la revisió | Evidència |
|---|---|---|
| Projecte desat | Esquema `4c7585a12526a22780ca4c87d00879e64d8448d8dbc0d476b79f8a9904d57395`, PCB `c91e7cd8b219527c6c824cea343141225c64d788524c0047aa1dbb69b54a0f95` | Konnect project_state, fase board_setup amb esquema importat, placa oberta sense canvis pendents |
| Connectivitat | 65 referències, 185 pins, 9 DNP, bypass i alimentació concordants | Graf de Konnect i export XML nou de KiCad 11 amb [check_nets.py](../hardware/primairy-bridge-r1/check_nets.py) |
| ERC i DRC nous | ERC 0 errors i 0 avisos amb les exclusions del projecte. DRC 0 errors, 0 pads desconnectats, 3 avisos de placa i 17 de paritat | KiCad CLI 11.0.0 amb recàrrega de zones. Mateixes classes que als [informes R1](../hardware/primairy-bridge-r1/REVIEW.md) |
| Avisos oberts | Dues línies de serigrafia d'U1 al límit, diferència amb la biblioteca d'U1 i atributs d'exclusió dels 13 TP i 4 forats | Comprovar petjada, antena, pasta i muntatge abans de fabricar |
| Reproducció | 2.502 trames vàlides, 26 grups crus i 18 ordres seguides d'ACK | Nova execució de [bench.py amb --replay](../hardware/primairy-bridge-r1/bench.py) |
| Fabricació | **INCOMPLETA** | Sense revalidació integral dels 65 components a Konnect, revisió física completa de layout, auditoria de fabricació ni assaig del pont muntat. La [còpia JLCPCB](../hardware/primairy-bridge-r1-jlcpcb/README.md) és de proveïment. Les comprovacions noves corresponen a R1 |

**Veredicte · INCOMPLETE.** L'arquitectura permet el proxy prioritari. Queden pendents els marges dels dos TX, el comportament del comandament amb el groc regenerat, el pressupost de CN6 i la recuperació del pont. No s'han modificat els fitxers KiCad ni el firmware.
