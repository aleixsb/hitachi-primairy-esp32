# Banc bidireccional amb el NodeMCU-32 i el comandament original

**Per muntar el circuit des de zero, segueix els tres fulls del [plànol del NodeMCU-32](images/proxy-nodemcu.pdf).**

[1 · Posició de les peces](images/proxy-nodemcu-1.png) · [2 · Forats, resistències i ponts](images/proxy-nodemcu-2.png) · [3 · Connexió al Hitachi](images/proxy-nodemcu-3.png)

[Resultats anteriors i PCB R2](proxy-r2.md) · [Receptor muntat](esp32-bring-up.md) · [Transmissor blau](tx-bench.md)

**Muntatge actual · NodeMCU-32 v1.3** amb ESP32-D0WD-V3 i 4 MB de flash identificats per USB. El [firmware ESPHome](../protocol/esphome/primairy-proxy.yaml) és un dispositiu independent, `primairy-proxy`. La pantalla conserva el seu firmware de prova del groc. El nou mòdul no utilitza la pantalla, la microSD ni cap sensor afegit.

## Resultat del 31/12/2026 · control des dels dos costats

**El comandament ha tornat a respondre després que l’usuari l’hagi reiniciat.** L’usuari confirma que ha provat el control local i Home Assistant amb el NodeMCU intercalat. El registre mostra l’arrencada del comandament i canvis en els dos sentits. Es manté el sensor original. No s’ha identificat la causa del bloqueig ni s’ha demostrat que el reset sigui necessari en cada arrencada.

| Hora local | Origen i ordre | ACK i estat reenviats al comandament |
|---|---|---|
| 10:18:50 | Paquet 1408, text d’arrencada del comandament | `Hisense WiredControl has started!` i un byte nul. És trànsit fora de trama. |
| 10:18:58 | Paret 1439 · FAN `11 26` | 1440 → 1441 · calefacció, automàtic → alta, SET 23 °C |
| 10:22:30 | Paret 2285 · SET `56` | 2286 → 2287 · 24 → 23 °C |
| 10:22:33 | Paret 2298 · SET `54` | 2299 → 2300 · 23 → 22 °C |
| 10:22:40 | HA, petició 8, paquet 2324 · SET `58` | 2325 → 2326 · 22 → 24 °C. El firmware ha notificat confirmació en 398 ms. |

[Reinici i FAN](samples/proxy-0.2.0-reset.csv) · [Canvis de consigna i ACK](samples/proxy-0.2.0-control.csv) · [Prova automàtica](../protocol/check_proxy_live.py)

Les dues captures són finestres separades. El SET al començament de la segona ja era de 24 °C. El camp `uptime_ms` marca l’inici observat del paquet. El firmware confirma en completar l’estat, d’aquí la diferència amb la resta dels temps d’inici. La resposta d’ambient `C8 02` equival a 21,2 °C. A la segona finestra es veuen cinc respostes per sis consultes. La 2314 continua sense resposta observable abans de la següent. Queda pendent la prova d’estabilitat, encara que els botons ja funcionen.

## Proxy 0.2.0 · Control i registre

**Instal·lat per OTA el 31/12/2026** · ESPHome 2026.12.2, compilació `e3285b7d`. Versió 0.2.0 comprovada per l’API i a Home Assistant. La [captura després del reinici](samples/proxy-0.2.0.csv) conté els paquets 74–126, entre les 10:13:12 i les 10:13:25 locals. S’han verificat les 53 sumes. Hi ha 40 estats de calefacció, SET 23 °C i ventilador automàtic, 7 consultes i 6 respostes de 20,5 °C. La consulta 93 no té resposta visible abans de la següent. No es pot situar la causa amb el registre intern. En consultar Home Assistant hi havia 148 estats reenviats, 0 errors de trama, 0 mostres perdudes i cap injecció des de l’arrencada.

En una [segona finestra de registre](samples/proxy-0.2.0-second.csv), 10:14:36–10:14:48, s’han vist 36 estats, 7 consultes i 6 respostes. La consulta 423 no té resposta visible. Les finestres són discontínues perquè una sessió de logs ha caducat. A les sis captures Kingst originals, les 299 consultes tenen resposta dins de 250 ms. Els intervals del proxy sumen 12 respostes per 14 consultes. Això justifica comprovar la recepció física al comandament abans de donar per tancada la prova de transparència. No demostra que el proxy hagi descartat bytes ni explica per si sol la incidència dels botons.

El NodeMCU manté dues tasques UART independents. Cada tasca llegeix i reenvia els bytes sense esperar la validació de la trama. Això conserva els missatges d’arrencada, les ordres locals, les respostes de temperatura, els ACK, les trames desconegudes i fins i tot els bytes amb errors. Una cua separada de 512 esdeveniments porta còpies a la tasca de diagnòstic. Si s’omple, pot faltar informació al registre. El comptador de mostres perdudes permet detectar-ho.

| Registre | Camí físic | Què significa |
|---|---|---|
| `WALL>AC` | Blau, GPIO27 → GPIO23 | El comandament envia una ordre o respon a la unitat. |
| `AC>WALL` | Groc, GPIO35 → GPIO22 | La unitat envia l’estat, una consulta, un ACK o altres dades cap al comandament. |
| `HA>AC` | Cua local → GPIO23 | Home Assistant ha sol·licitat una ordre nova. La resposta real torna pel groc. |

El registre correspon als bytes acceptats per l’UART de sortida. No confirma el nivell elèctric al receptor ni què ha mostrat la pantalla. Les ordres de 29 bytes van a l’AC. El comandament rep les respostes originals de la unitat, sense duplicar-hi l’ordre ni fabricar un estat.

### Com fer servir el control

A **Home Assistant → Primairy Proxy → Hitachi Clima**, selecciona una consigna entera de 16 a 30 °C, un mode o la velocitat automàtica, baixa, mitjana o alta. En deshumidificació es força el ventilador automàtic. En ventilació sola no hi ha consigna i cal una velocitat manual. En entrar-hi des de velocitat automàtica es tria alta. En AUTO el codi de transmissió és `12` i el d’estat és `1E` abans d’afegir-hi la velocitat.

L’ordre d’alimentació per UART queda limitada a calefacció ↔ OFF, la transició observada. El relé extern pot tornar a imposar el seu estat. El proxy no acciona el relé. Tampoc envia ordres d’oscil·lació, horari o bloqueig sense una captura validada.

Cada petició espera un estat nou de la unitat, una parella recent de consulta i resposta d’ambient i un interval lliure al blau. Una ordre local observada mentre s’espera cancel·la la petició. Si ja s’ha començat a transmetre, els bytes locals poden patir retard. Només s’intenta un enviament. L’ACK de cinc bytes queda registrat per separat. **Resultat ordre** indica confirmació quan arriba un estat compatible de 35 bytes dins la finestra de 40 ms a 2 s. El control es basa en l’estat rebut. Un canvi posterior del relé pot modificar-lo.

### Com investigar una pulsació

1. Obre **ESPHome Device Builder → primairy-proxy → Logs**. Deixa activat **Registre complet de trames** per veure també els estats i la temperatura. Si el desactives, continuen apareixent les ordres, ACK, errors, canvis d’estat i trames desconegudes. El registre complet s’activa a cada arrencada.
2. Compara **Ordres del comandament** i **Darrera ordre de paret** abans i després d’una pulsació. Busca `WALL>AC SET`, `FAN`, `MODE` o `POWER`, seguit de `AC>WALL ACK` i `AC>WALL STATUS`. Un primer toc de temperatura pot repetir la consigna. Si només hi ha respostes `ROOM`, el proxy no ha observat cap ordre de botó vàlida. Revisa també `RAW`, `TRUNCATED`, `LENGTH`, `CHECKSUM`, `ESCAPE` i les mostres perdudes.
3. Per a una petició de HA, segueix l’identificador de `proxy.control`, la trama `HA>AC` i el número de paquet de l’estat de resposta a `proxy.cmd`. Cada línia `proxy.wire` indica el temps en ms des de l’arrencada, número de paquet, sentit, tipus, longitud al fil i desplaçament del fragment hexadecimal. Els fragments tenen fins a 48 bytes i conserven els escapaments.

Els logs d’ESPHome són en directe. Les entitats de diagnòstic retenen l’última ordre i comptadors des de l’arrencada. El fitxer rotatiu del panell anterior és independent. El pont continua funcionant sense Wi-Fi, però la protoboard no té bypass automàtic durant un reinici o tall d’alimentació.

**Regressió local** · `python3 -B protocol/check_nodemcu.py` compila els fragments del YAML, compara 30 ordres reals i 3 casos sintètics, comprova 2.502 trames i 4 casos de diagnòstic i simula els controls, l’ACK, la confirmació, la prioritat local i la caducitat. La simulació no mesura la latència de la placa.

## Històric del banc · 0.1.0 · 31 de desembre de 2026

**Instal·lat per USB** · `home.primairy_proxy` 0.1.0, ESPHome 2026.12.2, projecte `primairy-proxy.yaml`. Imatge de fàbrica del servidor ESPHome, escriptura verificada. La configuració activa coincideix amb la compilada (`c506c7f6`). El dispositiu ha tornat a connectar-se per Wi-Fi i s'han consultat els registres per l'API xifrada.

~~~text
Proxy ready: GPIO35 -> GPIO22, GPIO27 -> GPIO23, SET disarmed
setup() finished successfully!
~~~

**Proves fora de línia** · `python3 -B protocol/check_nodemcu.py` compila el fragment de codificació SET del YAML i comprova les dues captures originals i tres casos sintètics. Els tests de captures i del lector C++ també s'han superat. L'arrencada per USB s'ha fet sense el Hitachi. Home Assistant ha incorporat Primairy Proxy per l'API d'ESPHome. Sense cap fil de senyal, «Tasques UART» figura actiu, l'armat està apagat, els dos comptadors d'ambient estan a zero i les lectures pendents apareixen com a desconegudes.

### Primera lectura amb el proxy intercalat · 31/12/2026

El muntatge de banc amb tots dos canals intercalats s’ha observat des de Home Assistant, sense armar ni enviar SET. «Tasques UART» actiu. Calefacció, ventilador automàtic, consigna 22,0 °C. El comandament i la unitat indicaven 21,6 °C d’ambient a totes les lectures.

| Hora UTC | Consultes ambient | Parelles ambient |
|---|---:|---:|
| 08:50:15 | 97 | 93 |
| 08:50:20 | 99 | 95 |
| 08:50:23 | 101 | 98 |
| 08:50:27 | 101 | 100 |
| 08:50:30 | 104 | 100 |
| 08:50:33 | 106 | 103 |
| 08:50:37 | 106 | 105 |

Hi ha trànsit vàlid en els dos sentits. El firmware associa una resposta del comandament a una consulta de l’AC dins de 250 ms. Els comptadors es publiquen per separat. La diferència en una lectura no mesura la pèrdua de trames. El comandament funcionava sense error FE abans de la prova de consigna, segons la comprovació a la paret.

### Primera ordre SET amb el comandament intercalat · 31/12/2026

**22 → 23 °C confirmat per la unitat.** Una sola pulsació a Home Assistant amb el firmware 0.1.0. El [firmware](../protocol/esphome/primairy-proxy.yaml) confirma la consigna quan rep pel groc un estat de 35 bytes amb el mode, la velocitat i el SET esperats entre 40 ms i menys de 2 s després de transmetre.

| Hora UTC | Observació |
|---|---|
| 08:52:16 | SET 22 °C, calefacció, ventilador automàtic, ambient 21,6 °C als dos costats. |
| 08:52:22 | «Prova SET +1 °C» premut una vegada. L’armat es desactiva. |
| 08:52:23 | «SET enviat, pendent de confirmació» i «SET confirmat per la unitat». |
| 08:52:24 → 08:52:32 | SET 23 °C estable. Consultes 161 → 163 i parelles 153 → 158. Les tasques UART continuen actives. Mode i ventilador sense canvis. |

Home Assistant va mostrar una indisponibilitat breu abans de la pulsació (08:52:13–14 UTC). No s’ha determinat la causa. **Incidència observada abans del reset.** Després de la injecció, l’usuari informa que es veu l’ambient de 21,6 °C i que els botons emeten un so però no canvia la pantalla. No s’ha pogut confirmar el SET al comandament ni quan va començar el problema. Entre les 08:54 i les 08:55 UTC els comptadors han passat de 220/212 a 257/244. La temperatura dels dos costats ha passat de 21,6 a 21,5 °C i la unitat mantenia el SET a 23 °C. No s’ha enviat cap ordre addicional.

**Foto de la pantalla en prémer ▼.** Es veuen RT 21,3 °C i la icona d’oscil·lació horitzontal al costat dret, sota el rellotge. No s’hi veuen el cadenat, l’indicador de calefacció ni SET. La [llegenda del HCWA21NEWH](https://www.alternatives-enr.com/pdf/hitachi/telecommandes/HCWA21NEWH_Telecommande-filaire-gainable-primairy.pdf#page=11) permet identificar el símbol. La foto no prova que la unitat hagi activat l’oscil·lació ni que el canvi de consigna hagi provocat la incidència.

La consulta posterior a Home Assistant indica calefacció, ventilador automàtic, SET 23 °C, ambient de 21,2 °C als dos costats i comptadors 339/320. La foto i la lectura no són simultànies. El firmware 0.1.0 reenvia bytes del blau, però només publica les respostes de temperatura de 8 bytes. No podem deduir de Home Assistant si una pulsació ha generat una ordre de 29 bytes.

**Només si es reprodueix el bloqueig.** Amb la injecció desactivada, comparar en una sola captura el groc abans i després del pont (A14 i J16) i el blau abans i després (J15 i J20). Identificar els estats de 35 bytes, una pulsació curta de ▼, la possible ordre SET, l’ACK i l’estat següent. Comparar també les consultes i respostes d’ambient. La primera pulsació de temperatura pot repetir la consigna actual. Aplicar les [precaucions del banc](hardware.md) abans de connectar instruments.

Abans d’intercalar el pont es van mesurar 3,23 V al LM393, 0,31 V als dos pins REF, 0,08 V a les dues sortides del LM393, 3,24 V al TLC272CP i 0,016 V al seu pin 3. En repòs sense càrrega, J16 donava 0 V i J20 donava 0,20 V.

## Muntatge complet des de zero

El banc conserva el comandament original i el seu sensor. Fes servir el NodeMCU-32 v1.3 ja programat, un LM393 i un TLC272CP en DIP-8, dos ceràmics de 100 nF (104), dos díodes Schottky de baixa fuita, 14 resistències i ponts de fil. La lectura de 0,29 V en directe i OL a la inversa indica la polaritat dels díodes disponibles. La referència exacta i la fuita continuen sense confirmar.

**Abans de tocar el cablejat**, atura l’equip amb el control normal, talla i verifica l’absència de tensió al Hitachi i retira els USB i instruments. El relé en OFF pot deixar 12 V al comandament. Treballa només al costat de baixa tensió amb l’aïllament i la massa comuna verificats, inclòs l’USB. Si hi ha dubtes, atura’t. [Precaucions i connector J2](hardware.md).

Si desmuntes la prova anterior, separa primer el lila fosc i Y_OUT, retira les derivacions i recupera les unions originals del groc i del blau. Treu la pantalla, la pila, la càrrega de 6,8 kΩ i els ponts de prova. Munta el circuit amb els quatre extrems del banc lliures i aïllats individualment.

![Muntatge de 30 files amb els dos integrats, resistències, díodes i terminals](images/proxy-nodemcu-1.png)

### 1 · Prepara la placa

El plànol assumeix una [protoboard convencional](https://learn.sparkfun.com/tutorials/how-to-use-a-breadboard/all) amb 30 files disponibles i el NodeMCU a fora. A cada fila, A–E formen un grup i F–J un altre. Els forats dels carrils són orientatius. Tria el forat lliure més proper del carril indicat i comprova la continuïtat si hi ha talls. Uneix els dos carrils + entre si i els dos − entre si. El + rep **3V3** del NodeMCU i el − rep **GND**. Reserva l’USB per alimentar el NodeMCU.

Col·loca cada xip a cavall de la ranura amb l’osca cap a les files de número més baix. Cada fila de la taula descriu un pin. Els ponts i les peces que comparteixen fila i costat comparteixen connexió. Les lletres amb número són forats de la protoboard.

| Pin | [LM393](https://www.ti.com/lit/ds/symlink/lm393.pdf) | [TLC272CP](https://www.ti.com/lit/ds/symlink/tlc272.pdf) |
|---|---|---|
| 1 | E6 · sortida a GPIO35 per D6 | E23 · sortida a la fila 20 pel pont B23–B20 |
| 2 | E7 · REF, pont D7–G8 | E24 · pont D23–D24 al pin 1 |
| 3 | E8 · entrada del groc, banda de D1 a C8 | E25 · divisor del gris, pont D25–G26 al pin 5 |
| 4 | E9 · B9 a − | E26 · B26 a − |
| 5 | F9 · entrada del blau, banda de D2 a H9 | F26 · rep el mateix nivell que el pin 3 |
| 6 | F8 · REF compartida amb el pin 2 | F25 · pont G24–G25 al pin 7 |
| 7 | F7 · sortida a GPIO27 per G7 | F24 · sense cap altra connexió que el pont al pin 6 |
| 8 | F6 · J6 a + | F23 · J23 a + |

- Connecta a − també **A3, J5, A12, J13, J19 i J22**. Posa els ceràmics de 100 nF a **H5–H6** i **H22–H23**.
- Posa el díode D1 entre C8 i C12 amb la banda a **C8**. Posa D2 entre H9 i H13 amb la banda a **H9**. Els dos extrems sense banda van a massa. Treu qualsevol pont directe entre el pin 5 del LM393 i GND.
- Afegeix els ponts **I16–I18** i **B18–B19** per fer la cadena de tres resistències del groc.

**Com llegir el detall del LM393.** «104» és el marcatge dels ceràmics de 100 nF. Les dues potes de C1 entren a H5 (GND per J5) i H6 (3V3 per J6). C2 es munta igual a H22 i H23. Aquests ceràmics es poden girar. «IO27» identifica el cable taronja que uneix G7 amb el GPIO27 del NodeMCU. La resistència de 4,7 kΩ va de I7 al carril +.

![Detall del condensador C1 i la connexió del GPIO27](images/proxy-nodemcu-detall.png)

### 2 · Col·loca les resistències

| Quantitat | Valor | Tres primeres bandes si en té quatre | Extrems |
|---|---|---|---|
| 2 | 4,7 kΩ | groc, violeta, vermell | B6 a + i I7 a + |
| 1 | 100 kΩ | marró, negre, groc | B7 a + |
| 2 | 10 kΩ | marró, negre, taronja | C3–C7 i B25 a − |
| 2 | 47 kΩ | groc, violeta, taronja | D8–D14 i G9–G15 |
| 2 | 33 kΩ | taronja, taronja, taronja | B8 a − i I9 a − |
| 3 | 1 kΩ | marró, negre, vermell | C16–H16, C18–H18 i C19–H19 |
| 1 | 100 Ω | marró, negre, marró | C20–H20 |
| 1 | 15 kΩ | marró, verd, taronja | C25–C30 |

**El verd de GPIO22 acaba a A16.** El gris de GPIO23 acaba a A30 i arriba al pin 3 del TLC272CP a través dels 15 kΩ. Mantén aquests dos GPIO separats. Els esquemes antics del CYD amb GPIO22 al TLC corresponen a la prova individual del blau.

| Forat | Cable al NodeMCU | GPIO |
|---|---|---|
| D6 | Blau | GPIO35 |
| G7 | Taronja | GPIO27 |
| A16 | Verd | GPIO22 |
| A30 | Gris | GPIO23 |

### 3 · Etiqueta els quatre fils externs

| Marca al dibuix | Forat | Fil del banc | Destí amb el proxy intercalat |
|---|---|---|---|
| YI | A14 | TEST o Y_IN, marró | Groc que ve de la unitat |
| YO | J16 | Y_OUT, groc | Groc que va al comandament |
| BI | J15 | B_IN, blanc | Blau que ve del comandament |
| BO | J20 | B_OUT, lila fosc després dels 100 Ω | Blau que va a la unitat |

El negre original del Hitachi és GND. Mantén-lo directe entre els equips i deriva’l al carril − quan connectis el banc. El vermell de 12 V continua directe entre els equips i fora de la protoboard. Abans d’alimentar, comprova que no hi ha curtcircuit entre els carrils. Amb el banc sol i alimentat per USB, s’esperen uns 3,3 V entre 8 i 4 de cada integrat i uns 0,30 V a REF respecte de GND.

### 4 · Escolta i prova de control

Segueix el [full de connexió](images/proxy-nodemcu-3.png). En escolta, únicament YI i BI es deriven als dos fils originals amb la massa comuna. Mantén YO i BO aïllats. Quan avancin els dos comptadors d’ambient, passa al muntatge complet amb tot sense tensió. En mode proxy cal separar les dues meitats de cada senyal abans de connectar les sortides. **No uneixis mai dues sortides.** Alimenta primer el NodeMCU i després el Hitachi. Si persisteix FE, atura i desconnecta les alimentacions, retira les connexions del banc i restaura les unions originals. La protoboard no té bypass automàtic.

## Referència de la migració des del CYD

Amb l'AC aturat, talla i verifica l'absència de tensió al Hitachi i al banc. Retira les alimentacions USB abans de moure els cables. Desconnecta el CYD completament de la protoboard, inclosos 3V3 i massa. No uneixis les sortides dels dos ESP32. Els números són GPIO impresos a la placa, no posicions del connector. [Pinout de referència ESP32](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html)

| NodeMCU | Fil o punt de la protoboard | Funció |
|---|---|---|
| 3V3 | Rail de 3,3 V abans alimentat per CN1 | Alimentació dels dos integrats |
| GND | Rail de massa comuna verificat | Referència |
| IO35 | Blau al pin 1 del LM393 | Rep el groc de la unitat |
| IO22 | Verd al divisor 1 kΩ / 2 kΩ | Transmet el groc a la paret |
| IO27 | Taronja al pin 7 del LM393 | Rep el blau del comandament |
| IO23 | Gris a l'entrada dels 15 kΩ del TLC272CP | Transmet el blau a la unitat |

~~~text
AC groc ─→ TEST → LM393 A → IO35 → IO22 → divisor → Y_OUT → groc paret
AC blau ←─ lila fosc ← 100 Ω ← TLC272 A ← 15k/10k ← IO23 ← IO27 ← LM393 B ← B_IN ← blau paret
~~~

El blanc B_IN entra pels 47 kΩ. El lila fosc surt després dels 100 Ω. Cap d'aquests fils es connecta directament a un GPIO. El negre original del Hitachi continua sent GND. L'alimentació de 12 V es manté exclusivament entre unitat i comandament.

### Primera prova amb el NodeMCU

Amb les alimentacions tallades, comprova que el lila fosc i `Y_OUT` estan separats del Hitachi abans de restaurar les unions originals. Deixa els dos grocs units amb una derivació a TEST i els dos blaus units amb una derivació al blanc `B_IN`. Mantén la massa comuna ja verificada. En alimentar, els dos comptadors d'ambient haurien d'avançar i la pantalla original ha de continuar normal. Aquest muntatge permet observar i comprovar les dues sortides en buit. No permet injectar ordres a l'AC. El pas següent, amb les alimentacions tallades, és intercalar el pont segons la secció 3.

### Instal·lació del firmware de banc

A ESPHome Device Builder, `primairy-proxy.yaml` necessita `primairy.h` al mateix directori i els secrets `wifi_ssid`, `wifi_password` i `primairy_proxy_api_key`. OTA xifrada amb la mateixa clau de l'API. Les tasques locals copien els bytes originals en tots dos sentits, encara que falli la xarxa. Les observacions van a una cua separada. El diagnòstic «Tasques UART» indica que s'han iniciat les tasques. Per verificar la comunicació mira si augmenten «Consultes ambient» i «Parelles ambient» i si hi ha lectures recents. Una parella compta una resposta amb suma correcta dins de 250 ms de la consulta. És un criteri de banc.

Els botons d’armat i SET +1 °C pertanyien a la versió 0.1.0. La versió 0.2.0 els substitueix per l’entitat **Hitachi Clima**. Abans d’emetre una ordre comprova el trànsit en tots dos sentits i l’estat recent de la unitat.

### 1 · Entrada del blau del comandament

| Fil de la protoboard | Punt de connexió |
|---|---|
| Blanc etiquetat `B_IN` | Entrada de senyal abans dels 47 kΩ cap al pin 5. El negre original del Hitachi és GND i té una funció diferent. |
| Taronja | Pin 7 del LM393 a IO27 del NodeMCU. La resistència de 4,7 kΩ va del pin 7 a 3V3. |
| Verd | GPIO22 al divisor de `Y_OUT`. |
| Lila fosc | Sortida del TLC272CP després dels 100 Ω. Mantenir-la aïllada mentre els blaus originals estiguin units. |

**Comprovació del canal nou al banc** · Amb el Hitachi separat del banc, preparar les connexions sense alimentació i alimentar el NodeMCU per USB per llegir en V DC. La referència de mesura és el pin 4 del LM393. Amb `B_IN` lliure, els 33 kΩ mantenen el pin 5 prop de 0 V, el pin 6 ha de donar uns 0,30 V i el pin 7 menys de 0,3 V. Amb una pila d'1,5 V entre `B_IN` (+) i GND (−), el pin 5 ha de donar aproximadament 0,62 V i el pin 7 prop de 3,3 V. Retirar la pila abans de connectar el blau. Són valors previstos.

![LM393 vist des de dalt, amb les connexions del receptor blau](images/lm393-blau-nodemcu.png)

[Esquema per imprimir](images/lm393-blau-nodemcu.pdf)

**Muntatge a la protoboard** · Amb el xip a cavall del canal central i l'osca a dalt, el pin 5 és a baix a la dreta. Fes servir el grup de forats que té continuïtat amb aquesta pota per unir els tres extrems de les resistències de 47 kΩ i 33 kΩ i del díode amb banda. Si falta espai, porta un pont a un grup de forats lliure. Al grup del pin 7 uneix el fil cap a IO27 i un extrem de la resistència de 4,7 kΩ. Deixa lliure l'extrem de 47 kΩ marcat B_IN fins a la prova d'escolta.

Al [LM393 DIP-8](https://www.ti.com/lit/ds/symlink/lm393.pdf) conserva els pins 1–4, 8, el desacoblament i la referència de 0,30 V. Retira **només el pont directe del pin 5 del LM393 a massa**. El pin 4 continua a massa. No confondre amb el pin 5 del TLC272CP.

~~~text
B_IN (blau paret) ── 47 kΩ ──●──────── pin 5 (+) LM393
                             ├─ 33 kΩ ─ GND
                             └─ càtode Schottky (banda), ànode a GND
REF (pin 2) ─────────────────────────── pin 6 (−) LM393
3V3 ── 4,7 kΩ ───────────────●──────── pin 7 (OUT B) LM393
                             └──────── IO27 del NodeMCU
~~~

La sortida del LM393 és de col·lector obert. El llindar nominal al blau és 0,30 × (47 + 33) / 33 ≈ 0,73 V. Amb 1,45 V de la paret separada de l'AC, el pin 5 rebria uns 0,60 V. És el càlcul del nou canal. Verificar en servei que el díode no introdueix prou fuita per alterar-lo. Components afegits si el transmissor del blau es conserva muntat, amb codi de quatre bandes i tolerància a part:

- 47 kΩ · groc, violeta, taronja
- 33 kΩ · taronja, taronja, taronja
- 4,7 kΩ · groc, violeta, vermell
- Un Schottky de baixa fuita, com el BAT85, i ponts de protoboard
- Un fil per a IO23

### 2 · Sortida del blau cap a l'AC

El verd de GPIO22 es queda exclusivament al divisor del groc. Portar un **fil gris** de GPIO23 a l'extrem lliure dels 15 kΩ de l'antic transmissor. L'altre extrem va al pin 3 del TLC272CP i als 10 kΩ cap a GND. Mantenir el pont 1–2, el pont 3–5 i el pont 6–7 del TLC. Pin 8 a 3V3, 4 a GND i 100 nF entre tots dos. Pin 1 → 100 Ω → lila fosc. Retirar la càrrega de prova de 6,8 kΩ. [TLC272CP](https://www.ti.com/lit/ds/symlink/tlc272.pdf)

### 3 · Ordre del muntatge i prova única

1. Aturar normalment l'equip i deixar-lo sense tensió, també el NodeMCU i qualsevol alimentació auxiliar, abans de moure fils. Mantenir l'aïllament i la massa comuna verificats. Conservar el vermell directe de punta a punta i lluny del NodeMCU. El NodeMCU s'alimenta per USB. [Precaucions](hardware.md).
2. Per preparar i flashejar el NodeMCU, deixar els dos fils originals en directe entre paret i AC. Desconnectar abans les dues sortides del banc, lila fosc i Y_OUT. Amb els receptors ja muntats es poden escoltar en paral·lel els originals. Verificar el nou canal amb els botons i l'ambient, i el repòs i la còpia del lila fosc sense càrrega de l'AC. No actualitzar el firmware amb el comandament depenent del pont.
3. Amb el firmware nou disponible i tot sense tensió, separar els dos grocs i els dos blaus. Groc AC a TEST, groc paret a Y_OUT, blau paret a B_IN i blau AC al lila fosc després dels 100 Ω. No unir mai dues sortides. La protoboard no té bypass automàtic. Si apareix FE persistent, aturar i recuperar les dues unions originals sense tensió, retirant abans les sortides del pont.
4. Dues UART invertides a 7.800 baud 8N1. UART unitat RX35/TX23, UART paret RX27/TX22. Creuar els fluxos en firmware. Conservar els bytes originals i prioritzar sempre les respostes del comandament. Observar arrencada, sensor, estabilitat i botons en aquesta prova. La qualificació de R20/R21 continua oberta.
5. Amb el reenviament estable i un estat recent que admeti consigna, provar SET +1 °C dins del rang admès. Esperar que el blau estigui lliure i que no hi hagi cap resposta pendent. Serialitzar l'escriptura del blau, conservar en cua una possible pulsació concurrent i cancel·lar qualsevol ordre obsoleta. Validar l'estat nou pel groc i la pantalla. Tornar al SET original des de la paret i verificar a HA. Si falta confirmació, aturar la injecció sense reintents automàtics. Evitar canvis de mode i del relé en aquesta primera prova.
