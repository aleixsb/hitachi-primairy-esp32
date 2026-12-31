# Hitachi PRIMAIRY · RPIM-3.0UNE1NH i HCWA21NEWH

[Proxy NodeMCU provat amb el comandament i HA](../docs/proxy-banc.md) · [Firmware 0.2.0](esphome/primairy-proxy.yaml) · [Pla de la prova del groc de R2](../docs/proxy-r2.md) · [Comparador de captures del banc](proxy_check.py)

## Resultat de la primera sessió

Amb una sola sonda, en dues passades, hem llegit la consigna (SET, temperatura objectiu) i la temperatura ambient del comandament. La unitat ha comunicat la seqüència **22 → 23 → 22 °C**. En els dos últims passos l’ambient era de 22,8 °C. Per a Home Assistant, la font preferent és el fil que arriba al RX del comandament, perquè rep l’estat repetidament.

En tornar al TX hem identificat la funció de cada ordre. El byte 3 és `06` per a MODE, `11` per a FAN i `12` per a SET. El [model C++ fora de línia](model_tx.h) reprodueix les 12 trames llargues completes de 29 bytes dels CSV del comandament original. En una sessió posterior, s’ha confirmat l’acceptació de FAN, SET i MODE generats per l’ESP32 mitjançant el canvi d’estat rebut pel groc. [Prova de banc i pas a la PCB](../docs/pcb-proxy.md)

Tots dos sentits es descodifiquen amb UART invertida 8N1 a 7.800 Bd, amb repòs baix i el bit menys significatiu primer. El període mesurat és d’uns 128,6 µs per bit al TX del comandament (7.776 Bd) i 127,1 µs al RX (7.868 Bd). La velocitat de treball és un ajust que funciona als CSV. La precisió dels rellotges encara no està caracteritzada.

La coincidència amb el [protocol Hisense YXC-A01U](https://github.com/amroessam/hisense-aud-18cx4sll1-yxc-a01u-ac-esphome-controller/blob/main/PROTOCOL.md) és forta en els missatges curts, els estats i les temperatures. El paquet llarg del comandament Hitachi té 29 bytes, mentre que el projecte Hisense descriu ordres de 25 bytes. Aquí els dos últims bytes encaixen en una sola suma de 16 bits. Cal adaptar el format i caracteritzar l’electrònica abans de transmetre.

## Ports i seguretat

* El manual tècnic local de PRIMAIRY R410A inclou la RPIM-3.0UNE1NH. A la pàgina impresa 124 (127 del PDF), l’esquema 1820992.G identifica CN6 com a WIRED CON, CN16 com a entrada externa i CN19 com a connector Wi-Fi. El mòdul Wi-Fi no figura com a equipat a la taula de conductes. No s’ha comprovat si el port opcional està poblat o actiu en aquesta placa concreta.
* La secció 12.6, pàgina impresa 151 (154 del PDF), indica que l’ON/OFF extern configurat té prioritat sobre l’encesa i l’aturada del comandament. El relé s’ha mantingut tal com estava. Per això la primera prova ha estat variar la consigna.
* La [documentació de Hitachi sobre HCAA01NEWI](https://cloud.uelements.com/ueg/marketing/5_Hitachi/Documentation/%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D1%8B%20%D1%83%D0%BF%D1%80%D0%B0%D0%B2%D0%BB%D0%B5%D0%BD%D0%B8%D1%8F/2022/PRIMAIRY%20H-link%20adapter%20HCAA01NEWI_Features%20%26%20Benefits_rev1%20sept%2021.pdf#page=12) separa el port del comandament PRIMAIRY, el de la unitat interior i la connexió H-Link. La captura és del costat PRIMAIRY.
* La [foto de J2](../docs/images/j2.jpg) suggereix la correspondència següent al comandament. No s’ha de traslladar aquest ordre a CN6 sense comprovar el cable.

| Serigrafia de J2 | Fil a la foto | Interpretació |
|---|---|---|
| WRED-RXD | Groc | Entrada al comandament, observada amb CH1 |
| WRED-TXD | Blau | Sortida del comandament, observada amb CH1 |
| +12V | Vermell | Alimentació |
| GND | Negre | Referència local |

**No connectar J2 directament a l’ESP32.** [OpenOSC](https://github.com/bve/OpenOSC) i el [panell](https://github.com/Fyfar/openosc-panel) avisen que la massa USB és comuna amb la sonda. L’aïllament de la instal·lació l’ha confirmat l’usuari, no es pot verificar des del panell. Tallar l’alimentació i verificar l’absència de tensió abans de manipular cap connexió. L’etiqueta de 12 V no acredita aïllament.

Els CSV inicials es van exportar amb el panell a ×1. En revisar el muntatge, l’usuari ha identificat el selector físic a ×10. Una [pila AAA de 1,5 V nominals](captures/nivells/pila-aaa-50mv-x1.csv), separada del Hitachi, produeix un salt aparent de 0,138 V al mateix rang intern de 50 mV/div. Això concorda amb el factor deu. No s’ha mesurat la tensió exacta de la pila amb un multímetre.

Amb la mateixa connexió a TX i el panell en DC ×1, la diferència entre els altiplans del senyal és de 0,134 V a [50 mV/div](captures/nivells/tx-50mv-x1.csv) i 0,131 V a [100 mV/div](captures/nivells/tx-100mv-x1.csv). El segon registre només conserva els tres últims octets físics. Amb el factor físic ×10 corresponen a uns **1,3 V** de diferència. A [RX 17](captures/rx_17.csv) la diferència exportada és de 0,221 V, equivalent a uns **2,2 V** si la sonda era en la mateixa posició. El ×10 s’aplica a les tensions, sense efecte sobre el temps ni els bytes. Els arxius originals conserven la lectura tal com es va exportar.

La [nova referència amb el TX connectat](captures/nivells/tx-connectat-x10.csv) es va exportar amb la sonda i el portal a ×10, DC i 500 mV/div. S’hi descodifica un informe d’ambient de 23,2 °C amb suma correcta. Els altiplans són aproximadament −0,015 V i 1,326 V, amb un salt d’1,341 V. Aquest CSV ja conté els volts a la punta.

Al [TX del comandament amb el fil blau separat a J2](captures/nivells/tx-separat-x10-5vdiv.csv) es repeteix el mateix informe d’ambient de 23,2 °C amb la suma correcta. La captura és a ×10, DC i 5 V/div, amb un salt aproximat d’1,63 V. Cal repetir-la a 500 mV/div per comparar els nivells amb els del TX connectat.

La consulta de guany d’OpenOSC indica factor 1 i perfil de guany personalitzat desactivat a 50, 100 i 500 mV/div. S’aplica el zero de fàbrica. Per a l’ESP32 original a 3,3 V, el nivell alt mínim garantit és 2,475 V, per sobre dels nivells observats. Cal una entrada d’alta impedància que detecti el senyal amb marge i en lliuri una còpia a 3,3 V. [Fitxa tècnica de l’ESP32, taula 5-3](https://documentation.espressif.com/esp32_datasheet_en.pdf#page=52)

## Evidència de TX

S’ha utilitzat el ZOYI ZT-703S amb OpenOSC 0.23.32, CH1 DC ×1, 50 mV/div i CH2 desactivat. Per detectar les trames curtes s’ha triat un pols positiu de més de 60 µs amb llindar d’uns 69 mV. Per separar les llargues s’ha pujat l’amplada mínima a 1,06 ms. Aquests valors es refereixen exclusivament a les captures de TX d’aquesta sessió.

| Registre | Resultat | Interpretació |
|---|---|---|
| [Foto IMG_0779](../docs/images/IMG_0779.jpg) | `7E 07 83 17 C7 02 6A 01` | Reconstrucció de 38 flancs, suma correcta, 21,1 °C estimats |
| [Foto IMG_0781](../docs/images/IMG_0781.jpg) | `00 00 00 00 00 38 68 00 00 2C` | Fragment compatible amb la cua de les trames llargues noves. Falta la capçalera i no es pot verificar la suma |
| [TX 01](captures/tx_01.csv) i [TX 02](captures/tx_02.csv) | `7E 07 83 17 D4 02 77 01` | Dues lectures independents, 22,4 °C estimats |
| [TX 03](captures/tx_03.csv) | 29 bytes, suma `0x021E` | Primer missatge de la prova 23 → 22 °C. Encara indica 23 °C i ambient de 22,1 °C |
| [TX 04](captures/tx_04.csv) | 21 de 29 bytes | Primer missatge de la prova 22 → 23 °C. Indica 22 °C i ambient de 21,9 °C, coincident amb la pantalla. Falta el final, queda exclòs de les trames validades |
| [TX 05](captures/tx_05.csv) | 29 bytes, suma `0x021C` | Últim missatge del retorn a 22 °C, ambient de 22,1 °C |

Els índexs comencen a zero. La comparació de TX 03 i TX 05 aïlla dos canvis.

| Índex | TX 03 | TX 05 | Lectura |
|---|---|---|---|
| 0–3 | `7E 1C 01 12` | igual | Capçalera, longitud i camps de funció |
| 4–5 | `26 00` | igual | El 4 coincideix amb calefacció i velocitat alta a RX. El 5 queda pendent |
| 6 | `56` | `54` | Consigna de 23 i 22 °C |
| 7–8 | `D1 02` | igual | Temperatura ambient de 22,1 °C |
| 9–22 | 14 zeros | igual | Funció pendent |
| 23–26 | `38 68 00 00` | igual | Funció pendent |
| 27–28 | `1E 02` | `1C 02` | Suma de 16 bits, byte baix primer |

* La longitud total observada és `b[1] + 1`. La suma és `sum(b[1:-2])` i ha de coincidir amb `b[-2] + 256*b[-1]`. Inclou el byte de longitud i exclou `7E` i la mateixa suma.
* La consigna segueix `b[6] / 2 - 20` en els dos valors provats. Cal contrastar la resta del rang.
* La lectura ambient segueix `(b[i] + 256*b[i+1]) / 10 - 50`, amb `i=4` per al missatge curt i `i=7` per al llarg.
* El primer toc de temperatura mostra el valor actual i pot enviar una trama llarga. El segon modifica la consigna. En les proves de FAN i MODE s’ha observat un canvi amb un sol toc. Les captures separades no permeten reconstruir la latència de resposta entre TX i RX.

### Ordres del comandament i resposta de la unitat

Per a TX 06–17 s’ha fet servir CH1 a 50 mV/div, 50 ms/div, 64 K i uns 131 kSa/s. [TX 06](captures/tx_06.csv) és un informe curt a 23,2 °C. La resta de captures utilitzen el disparador de pols positiu superior a 1,06 ms. Els camps de la taula són hexadecimals, amb índexs des de zero. Les lectures de RX i TX corresponen a passades diferents.

| Captura | Acció | b3 | b4 | b6 | Ambient | Suma de 16 bits |
|---|---|---|---|---|---|---|
| [TX 07](captures/tx_07.csv) | FAN, sol, 2 barres | `11` | `66` | `54` | 23,2 °C | `0266` |
| [TX 08](captures/tx_08.csv) | FAN, sol, 1 barra | `11` | `46` | `54` | 23,2 °C | `0246` |
| [TX 09](captures/tx_09.csv) | FAN, sol, automàtic | `11` | `06` | `54` | 23,2 °C | `0206` |
| [TX 10](captures/tx_10.csv) | FAN, sol, 3 barres | `11` | `26` | `54` | 23,2 °C | `0226` |
| [TX 11](captures/tx_11.csv) | MODE, triangle amb A, 3 barres | `06` | `32` | `56` | 23,3 °C | `022A` |
| [TX 12](captures/tx_12.csv) | MODE, fred, 3 barres | `06` | `2A` | `60` | 23,3 °C | `022C` |
| [TX 13](captures/tx_13.csv) | MODE, gota, ventilador automàtic | `06` | `0E` | `56` | 23,3 °C | `0206` |
| [TX 14](captures/tx_14.csv) | MODE, ventilació, 3 barres | `06` | `22` | `56` | 23,3 °C | Només 14 de 29 bytes |
| [TX 15](captures/tx_15.csv) | FAN, ventilació, 2 barres | `11` | `62` | `56` | 23,4 °C | `0266` |
| [TX 16](captures/tx_16.csv) | MODE, sol, 2 barres | `06` | `66` | `54` | 23,4 °C | `025D` |
| [TX 17](captures/tx_17.csv) | FAN, sol, 3 barres | `11` | `26` | `54` | 23,5 °C | `0229` |

* **Distingir la funció de l’estat.** TX 07 i TX 16 acaben en calefacció amb dues barres (`b4 = 66`). Els valors de `b3` són `11` i `06` respectivament segons el botó. TX 05 arriba a tres barres amb SET (`12`) i TX 10 amb FAN (`11`).
* **AUTO.** A TX 11, `32 & 9F = 12` per al triangle amb A després de treure els bits de velocitat. A RX 12 s’havia vist `1E`. Són observacions de moments diferents. No s’ha demostrat que la unitat respongui sempre amb `1E` al mode automàtic. No es pot copiar directament un estat RX com a ordre TX.
* **Ambient.** TX 10 i TX 17 tenen la mateixa selecció. L’ambient ha pujat de 23,2 a 23,5 °C. El byte 7 canvia de `DC` a `DF` i la suma creix en tres unitats. Cal conservar la lectura real en reconstruir una ordre.
* **Ventilació.** TX 14 conté un informe curt vàlid i l’inici d’una ordre. El model en reprodueix els 14 bytes disponibles. La resta queda sense verificar. TX 15 sí que conté una ordre FAN completa. El registre de temperatura manté el valor anterior encara que no hi hagi SET actiu.
* **Límits del model.** Es construeix una trama lògica amb els bytes 23–24 fixats en `38 68` perquè així apareixen en totes les ordres completes d’aquest equip. Es desconeix si depenen de la configuració, del comandament o d’altres opcions. El model no genera ON/OFF, no obre ports i no està inclòs en el firmware passiu. La reconstrucció fora de línia no demostra l’acceptació per la unitat ni el moment adequat per transmetre.

## Evidència de RX

CH1 DC ×1, 100 mV/div, flanc de pujada a uns 146 mV. Amb 50 ms/div i 64 K de memòria s’obtenen habitualment una o dues trames completes. Hi ha 40 estats de 35 bytes i 6 consultes de 7 bytes als registres de RX. Els temps són relatius al disparador de cada fitxer.

| Registre | Resultat |
|---|---|
| [RX 01](captures/rx_01.csv), [02](captures/rx_02.csv), [03](captures/rx_03.csv) | Quatre trames d’estat amb SET 22 °C i ambient 22,4 °C |
| [RX 04](captures/rx_04.csv) | Sis estats consecutius amb separacions d’entre 299,45 i 299,72 ms |
| [RX 05](captures/rx_05.csv) | Onze estats i dues consultes `7E 06 03 17 00 20 00` separades 1,997 s. La consulta interromp la cadència habitual |
| [Diagnòstic](captures/diagnostic.csv) | GND desconnectat accidentalment, interferència d’uns 50 Hz. S’exclou del càlcul de nivells i de les trames |
| [RX 06](captures/rx_06.csv) | SET 23 °C i ambient 22,8 °C, coincidents amb la pantalla. Bytes 6–8 `56 D8 02`. Suma `06 05` = `0x0506` |
| [RX 07](captures/rx_07.csv) | SET 22 °C i ambient 22,8 °C. Bytes 6–8 `54 D8 02`. Suma `F9 04` = `0x04F9` |

En passar de RX 06 a RX 07 canvia el SET sense variar l’ambient. També varien els bytes 17 i 32, que queden pendents d’identificar. L’últim byte de la suma passa de `05` a `04` quan el resultat de la suma baixa de `0x0500`. La mateixa regla de 16 bits funciona amb els quatre tipus de missatge.

### Mode i velocitat seleccionats

La unitat informa dels dos ajustos al **byte 4** (cinquè byte, comptant la capçalera). Per a les trames observades, `b[4] & 0x60` aïlla la velocitat i `b[4] & 0x9F` conserva la resta de l’estat. Els valors de la columna «Sense velocitat» són els codis vistos amb l’aparell habilitat. Encara cal separar l’estat ON/OFF. Les barres corresponen a la selecció del ventilador. No permeten calcular ni les revolucions reals ni els watts del compressor.

| Registre | Selecció al comandament | Byte 4 | Sense velocitat | Bits de velocitat | SET llegit |
|---|---|---|---|---|---|
| [RX 08](captures/rx_08.csv) | Sol, 3 barres | `26` | `06` | `20` alta | 22 °C |
| [RX 09](captures/rx_09.csv) | Sol, 2 barres | `66` | `06` | `60` mitjana | 22 °C |
| [RX 10](captures/rx_10.csv) | Sol, 1 barra | `46` | `06` | `40` baixa | 22 °C |
| [RX 11](captures/rx_11.csv) | Sol, ventilador intermitent | `06` | `06` | `00` automàtica | 22 °C |
| [RX 12](captures/rx_12.csv) | Triangle amb A, mode automàtic | `1E` | `1E` | `00` | 23 °C |
| [RX 13](captures/rx_13.csv) | Floc de neu, fred | `0A` | `0A` | `00` | 28 °C |
| [RX 14](captures/rx_14.csv) | Gota, deshumidificació | `0E` | `0E` | `00` | 23 °C |
| [RX 15](captures/rx_15.csv) | Només ventilació, 3 barres | `22` | `02` | `20` alta | Inactiu |
| [RX 16](captures/rx_16.csv) | Només ventilació, 2 barres | `62` | `02` | `60` mitjana | Inactiu |
| [RX 17](captures/rx_17.csv) | Retorn al sol, 3 barres | `26` | `06` | `20` alta | 22 °C |

El canvi de tres a dues barres modifica el bit `0x40` tant en calefacció com en ventilació. El triangle amb A selecciona el mode automàtic de climatització. El ventilador intermitent selecciona la velocitat automàtica. El [manual HCWA21NEWH, operació bàsica, apartats 2–4](https://manualzz.com/doc/57132977/hitachi-hcwa21newh-installation-and-operation-manual?lang=en) indica que en ventilació la consigna no es pot ajustar. El byte 6 conserva `56` en aquesta prova i el lector omet aquest valor. A la gota, la velocitat queda automàtica al comandament. La velocitat física que decideix la unitat pot ser diferent. S’han verificat les icones de mode, les quatre velocitats en calefacció i dues en ventilació. Les temperatures dels modes intermedis són lectures del protocol.

El codi `1E` s’ha vist en un únic estat del mode automàtic. Altres submodes automàtics podrien canviar de codi. El lector etiqueta com a desconegudes les variants encara no observades. Els bytes 17, 23, 28 i 32 canvien durant les proves. Falta evidència independent abans de traduir-los a freqüència, compressor, velocitat física o temperatura de bateria.

### Octets d’escapament

RX 09 i RX 12 demostren que un `7E` dins de les dades es transmet com a `7D 5E`. S’hi compten 36 bytes físics i 35 lògics. Primer es desfà l’escapament i després es valida la longitud i la suma. A RX 09 el byte 32 és `7E` i la suma és `0x0526`. La [mesura de TX a 50 mV/div](captures/nivells/tx-50mv-x1.csv) també verifica `7D 5D` per al literal `7D`. L’informe curt ocupa 9 bytes físics i 8 de lògics. La suma és `0x017D`. Un `7E` sense escapar resincronitza el lector.

## Captures simultànies de J2 amb KingstVIS

KingstVIS identifica un LA2016. CH0 és el groc (unitat → comandament) i CH1 el blau (comandament → unitat). Mostreig a 1 MHz, llindar de 0,60 V, UART invertida a 7.800 Bd, 8N1, LSB primer. Aquests registres comparteixen rellotge entre canals i es compten a part dels CSV del ZOYI.

* [Repòs, 50 s](captures/kingst/hitachi-repos-50s.kvdat). 148 estats i 25 consultes de la unitat. Cada consulta `7E 06 03 17 00 20 00` va seguida d’un informe d’ambient del comandament entre 47,6 i 117,6 ms després, mesurats d’inici a inici.
* [FAN i SET, 122,75 s](captures/kingst/hitachi-fan-set-01.kvdat). 366 estats, 57 consultes, 57 informes, 8 ordres i 8 confirmacions. Les 496 trames passen la suma i cobreixen els 13.952 octets físics. El comandament envia les velocitats `26 → 66 → 46 → 06` en calefacció. Les quatre ordres SET indiquen 21, 22, 22 i 21 °C. El primer toc de cada parella retransmet el valor vigent.

En les vuit ordres, l’emissió comença uns 44–65 ms després del final estimat de l’estat anterior. La unitat envia `7E 04 80 84 00` uns 25–39 ms després del final estimat de l’ordre de 29 bytes. El primer estat de 35 bytes següent arriba entre 294 i 315 ms després de l’inici de l’ordre i coincideix als bytes 4–8. La confirmació curta és idèntica fins i tot quan es repeteix la consigna. Per confirmar el resultat cal comparar l’estat rebut amb la selecció enviada. Els temps són observacions del comandament original. Encara cal provar un emissor ESP32.

### ON/OFF amb prioritat de l’entrada externa

A la [prova del botó de paret i el relé](captures/kingst/hitachi-onoff-01-relay.kvdat) hi ha 402 estats, 61 consultes, 61 informes d’ambient, 10 ordres i 10 confirmacions amb suma vàlida. S’han agrupat els octets separats per menys de 2,5 ms després de descartar polsos inferiors a 10 µs. El primer estat OFF, a 52,236829 s, conté un interval d’1,652 ms entre els inicis del segon i tercer octet, més llarg del que admet el descodificador de CSV.

En calefacció, FAN automàtic i SET 21 °C, les 10 ordres de 29 bytes contenen `01` a l’índex 3. A l’índex 4 es veuen `04` per apagar i `06` per encendre. El bit que varia és `0x02`. Les 10 obtenen `7E 04 80 84 00` entre 57,8 i 76,9 ms després de l’inici de l’ordre. A les tres peticions OFF amb el relé en ON, la unitat continua informant `06`. A les tres peticions ON amb el relé en OFF, continua informant `04`. L’únic canvi d’estat de l’índex 4 coincideix amb l’aturada per relé. La pantalla del comandament torna al valor del relé al cap d’uns cinc segons, segons l’usuari.

Al [retorn amb el relé en ON](captures/kingst/hitachi-onoff-02-retorn.kvdat) hi ha 263 estats, 44 consultes i 44 informes d’ambient amb suma vàlida. S’ha exclòs un fragment inicial de 19 bytes. A 65,883003 s l’índex 4 passa de `04` a `06` i el 23 de `00` a `20`. No hi ha cap ordre de 29 bytes al blau durant tota la captura. L’últim estat és ON, calefacció, FAN automàtic, SET 21 °C i ambient 23,2 °C.

Això permet distingir la recepció de l’ordre del seu efecte. L’estat seleccionat de la unitat es llegeix al groc i és independent de si el compressor està funcionant. Queda pendent comprovar l’efecte d’una ordre nativa amb la funció ON/OFF externa desactivada i verificar el bit en altres modes. El lector passiu actual encara tracta `04` com a mode desconegut.

### Arrencada amb el relé en OFF

La [captura d’arrencada de 334,962 s](captures/kingst/hitachi-arrencada-01.kvdat) inclou 88,633 s després de la primera consulta vàlida de la unitat en tornar l’alimentació. Aquest primer missatge, a 246,328632 s del registre, és l’origen dels temps de la taula. L’analitzador mesura els dos fils de dades i desconeix l’instant exacte de retorn dels 12 V.

| Temps relatiu | Fil | Observació |
|---|---|---|
| 0–1,899 s | Groc | 14 consultes `7E 06 03 00 00 09 00` en dues sèries de 11 i 3 |
| 1,021–1,679 s | Groc | 12 ràfegues `FC 31 00 00 00 10 15 00` |
| 1,091 s | Blau | Text ASCII `Hisense WiredControl has started!` acabat en `00` |
| 1,276–1,759 s | Blau | 9 octets `88` aïllats |
| 1,877 i 1,979 s | Blau | Dues respostes `7E 06 83 00 00 89 00` amb suma vàlida |
| 2,299–4,794 s | Groc | 9 estats de 35 bytes amb prefix `7E 22 01 03`. Als primers sis el camp d’ambient és `00 00` i s’ha de tractar com a lectura pendent |
| 3,895 i 3,950 s | Groc i blau | Primera consulta d’ambient `03 17` i informe `83 17` amb 23,1 °C |
| 5,093 s | Groc | Primer estat habitual `7E 22 01 02` |

Des del retorn hi ha 362 trames amb suma correcta, incloses 43 consultes d’ambient amb 43 respostes. Les ràfegues `FC`, els octets `88` i el text ASCII queden fora d’aquest recompte. El resultat es repeteix filtrant polsos inferiors a 3, 10 o 20 µs. Cal provar quins missatges de l’arrencada són imprescindibles per a l’ESP32.

Abans del tall, l’estat comunicat canvia d’ON a OFF a 8,934 s del registre i torna a ON a 115,280 s. No es detecta cap ordre de 29 bytes al blau en tot el registre. Es desconeix l’origen d’aquest últim canvi. Des del primer estat de l’arrencada fins al final es llegeix OFF, calefacció, ventilador automàtic i SET 21 °C. L’última lectura d’ambient és 23,0 °C.

## Reproducció

Des de la carpeta `protocol`, amb Python 3 i sense dependències per al CSV, es poden tornar a descodificar les trames completes i provar el receptor amb un compilador C++17.

```sh
python3 -B decodifica.py captures/tx_0[12356789].csv captures/tx_1*.csv captures/rx_*.csv
c++ -std=c++17 -Wall -Wextra prova.cpp -o /tmp/primairy-prova
python3 -B prova.py | /tmp/primairy-prova
```

`python3 decodifica.py captures/tx_04.csv` retorna codi 1 perquè la trama és parcial. Les opcions `--llindar` (volts), `--baud` i `--canal` permeten repetir la lectura amb altres ajustos. Les proves repeteixen TX amb cinc llindars de 30 a 110 mV i RX de 60 a 140 mV, rebutgen 9.600 Bd i comproven que el lector es recupera de soroll, escapaments, trames corruptes i repeticions. En total passen 62 trames completes dels CSV, repartides entre 12 ordres, 4 informes del comandament, 40 estats de la unitat i 6 consultes. Les dues ordres parcials queden excloses del recompte.

Per reproduir la reconstrucció de la fotografia calen NumPy i Pillow. Els JPEG inclosos conserven la resolució i l’orientació originals.

```sh
python3 foto_0779.py ../docs/images/IMG_0779.jpg ../docs/images/IMG_0781.jpg
```

## Prototip ESPHome

[Configuració del LoLin D32](esphome/primairy-rx.yaml) i [lector de trames](esphome/primairy.h). El nom RX fa referència a dues entrades de recepció independents de l’ESP32. No hi ha cap pin de transmissió configurat. Els GPIO són exemples que pressuposen una interfície aïllada amb sortides de 3,3 V que conservi la polaritat. El circuit físic encara està pendent. La inversió de la [UART d’ESPHome](https://esphome.io/components/uart/) s’ha d’ajustar a la polaritat final de la interfície.

* **GPIO33**, a partir del RX del comandament, és la via prioritària. Publica temperatura ambient, SET, mode i velocitat seleccionada a partir dels estats de 35 bytes. Si passen 5 segons sense estat vàlid, retira les lectures. En ventilació o mode desconegut ignora el SET.
* **GPIO32**, a partir del TX del comandament, publica temperatura estimada, última consigna emesa i tres entitats de diagnòstic amb l’última funció, mode i velocitat emesos. Només s’actualitzen aquestes seleccions amb una ordre completa. El SET queda sense valor en ventilació. Les consultes de 7 bytes no publiquen temperatures.

L’API utilitza les claus locals `wifi_ssid`, `wifi_password` i `primairy_api_key` a `secrets.yaml`. No hi ha credencials al projecte. Abans del control actiu cal caracteritzar la interfície elèctrica, validar quines respostes d’arrencada necessita la unitat i evitar que coincideixin dos transmissors sobre el mateix fil. L’entrada externa ON/OFF té prioritat quan està habilitada.

Per a l’exemple D32 s’ha validat la configuració i generat el codi amb ESPHome 2026.12.2 i secrets temporals de prova. S’ha compilat i provat el lector C++ a l’ordinador. Aquest exemple continua limitat a recepció.

El [paquet de control CYD](esphome/primairy-cyd-control.yaml) treballa amb una UART invertida a 7.800 baud, RX GPIO35 des de l’LM393 i TX GPIO22 cap al seguidor. El [registre de banc](../docs/samples/esp32-fan-bench.csv) conserva la trama FAN descodificada a OpenOSC. Les configuracions de sensor local per a [DS18B20](esphome/primairy-cyd-room.yaml) i [BME680](esphome/primairy-cyd-room-bme680.yaml) s’han compilat. La verificació amb sensor físic s’ha pausat mentre es prioritza el proxy amb el sensor original.
