# ARCHITETTURA HARDWARE — BKR-G-L 4000x32 (Commessa 2023-108)

Documento di riferimento per tutta l'architettura hardware della linea:
PLC, HMI, rete, inverter (VFD), servo drive, IO-Link.

---

## 1. SISTEMA DI CONTROLLO

### PLC
| TAG | Descrizione | Marca | Modello |
|-----|------------|-------|---------|
| 510A0 | CPU principale (Safety) | Siemens | ET200SP CPU 1512SP F-1 PN |

### RETE PROFINET / COMUNICAZIONE
| TAG | Descrizione | Marca | Modello |
|-----|------------|-------|---------|
| 500A1 | Switch gestito PN principale | Siemens | SCALANCE XC216 (16 porte) |
| 502A1 | Switch gestito PN secondario | Siemens | SCALANCE XC208 (8 porte) |
| 504A2 | Router teleassistenza WiFi | eWon | Cosy 131 |
| — | PN/PN Coupler upstream (Kortlever) | Siemens | PN/PN Coupler |
| — | PN/PN Coupler downstream (Scanico) | Siemens | PN/PN Coupler |

### HMI (Pannelli Operatore)
| TAG | Descrizione | Marca | Modello |
|-----|------------|-------|---------|
| 506A1 | HMI principale (lato enfornador) | Siemens | MTP1500 Comfort Unified (15") |
| 875A1 | HMI principale (lato desenfornador) | Siemens | MTP1500 Comfort Unified (15") |

**Note HMI MTP1500 Comfort Unified:**
- Display 15" touch capacitivo, risoluzione 1366x768
- Runtime WinCC Unified (web-based)
- Supporta pagine diagnostica drive integrate
- Entrambi i pannelli mostrano le stesse pagine (stesso progetto HMI)
- Pagine principali: HOME, Forno (temperature), Enfornador, Desenfornador, Allarmi, Comandi Manuali, Diagnostica Drive, Ricette

---

## 2. IO-LINK MASTERS

| TAG | Zona | Marca | Modello |
|-----|------|-------|---------|
| 1000M | Ingresso Forno (Infeed) | Turck | TBEN-LL-8IOL |
| 1020M | Forno Zona 1-2 | Turck | TBEN-LL-8IOL |
| 1040M | Forno Zona 3-4-5-6 | Turck | TBEN-LL-8IOL |
| 1060M | Uscita Forno (Outfeed) | Turck | TBEN-LL-8IOL |
| 1080M | Carico Forno (Loader) | Turck | TBEN-LL-8IOL |

---

## 3. MAPPATURA COMPLETA INVERTER → MOTORE

### 3.1 VFD Siemens G120C (motori asincroni standard)

| TAG VFD | TAG Motore | Descrizione | Zona | Potenza Motore | Taglia Inverter |
|---------|-----------|-------------|------|----------------|-----------------|
| 100U1 | 100M2 | Catena pietre forno | Traino forno | 5.5 kW | 7.5 kW |
| 102U1 | 102M2 | Spazzola pietre | Traino forno | 0.55 kW | — |
| 104U1 | 104M2 | Nastro spazzola | Traino forno | 0.37 kW | — |
| 106U1 | 106M2 | Estrazione vapori zona 1 | Forno Z1 | 0.55 kW | 0.75 kW |
| 108U1 | 108M2 | Estrazione vapori zona 2 | Forno Z2 | 0.55 kW | 0.75 kW |
| 110U1 | 110M2 | Estrazione vapori zona 4 | Forno Z4 | 0.55 kW | 0.75 kW |
| 112U1 | 112M2 | Turbolenza zona 6 | Forno Z6 | 3.0 kW | — |
| 114U1 | 114M2 | Ricircolo fumi zona 1 | Forno Z1 | 15.0 kW | — |
| 116U1 | 116M2 | Ricircolo fumi zona 3 | Forno Z3 | 18.0 kW | — |
| 118U1 | 118M2 | Rullo accompagnamento carico | Enfornador | — | 0.75 kW |
| 120U1 | 120M2 | Rulliera infeed carico | Enfornador | 0.37 kW | — |
| 122U1 | 122M2 | Rulliera outfeed carico | Enfornador | 0.37 kW | — |
| 124U1 | 124M2 | Retina accompagnamento pala | Enfornador | 0.35 kW | 0.75 kW |
| 126U1 | 126M2 | Stella scarico forno | Desenfornador | — | 0.75 kW |

**Comunicazione G120C:** Profinet (integrato), collegati ai switch SCALANCE.

### 3.2 Servo Drive SEW MOVI-C MCX91A (servomotori brushless)

| TAG Servo | TAG Motore | Descrizione | Zona | Potenza Motore | Taglia Inv. | Freno |
|-----------|-----------|-------------|------|----------------|-------------|-------|
| 764U2 | 764M2 | Trasporto ricevimento prodotto | Enfornador | ~1.37 kW | 1.5 kW | No |
| 766U2 | 766M2 | Catena pioli infeed | Enfornador | ~2.03 kW | 1.5 kW | No |
| 768U2 | 768M2 | Catena pioli outfeed | Enfornador | ~2.03 kW | 1.5 kW | No |
| 770U2 | 770M2 | Pala prelievo — mov. carro | Enfornador | ~6.22 kW | 1.5 kW | BZ1 12Nm |
| 772U2 | 772M2 | Pala prelievo — nastro | Enfornador | ~3.47 kW | 3 kW | No |
| 774U2 | 774M2 | Pala prelievo — alto/basso | Enfornador | ~4.76 kW | 4 kW | BZ1 17Nm |
| 814U2 | 814M2 | Trasporto scarico forno | Desenfornador | ~1.37 kW | 1.5 kW | No |
| 816U2 | 816M2 | Strappo scarico — mov. carro | Desenfornador | ~10 kW | — | BZ1 17Nm |
| 818U2 | 818M2 | Strappo scarico — nastro | Desenfornador | ~1.75 kW | — | No |
| 820U2 | 820M2 | Strappo scarico — alto/basso | Desenfornador | ~1.37 kW | — | BZ05 3.2Nm |

**Comunicazione MCX91A:** MOVILINK DDI (cavo ibrido motore+dati) dal servo al motore.
I servo drive MCX91A comunicano con il PLC via Profinet.
I motori sono serie CM3C con encoder integrato (AZ2Z) e sensore temperatura PT1000.

---

## 4. CODICI FAULT SIEMENS G120C

I codici fault del G120C vengono visualizzati:
- Sul display LED integrato nell'inverter (codice lampeggiante)
- Sulla HMI nella pagina Diagnostica Drive (se configurata)
- Nel PLC via Profinet (word di diagnostica)

### Fault principali (Fxxxx)

| Codice | Descrizione | Causa tipica | Azione |
|--------|------------|-------------|--------|
| F0001 | Sovracorrente | Cortocircuito cavi motore, motore bloccato, carico eccessivo | Verificare cablaggio motore, resistenza isolamento, carico meccanico |
| F0002 | Sovratensione DC bus | Decelerazione troppo rapida, rete instabile | Aumentare tempo rampa, verificare tensione rete |
| F0003 | Sottotensione DC bus | Caduta tensione rete, alimentazione insufficiente | Verificare alimentazione, fusibili, contattore |
| F0004 | Sovratemperatura inverter | Ventola bloccata, temperatura ambiente alta, sovraccarico | Pulire ventola, verificare ventilazione quadro, ridurre carico |
| F0005 | Sovraccarico I²t inverter | Carico superiore alla taglia per tempo prolungato | Verificare dimensionamento, ridurre carico, verificare meccanica |
| F0011 | Sovratemperatura motore | Motore sovraccaricato, ventilazione insufficiente, PTC/KTY interviene | Verificare carico, pulizia ventola motore, cablaggio sensore temperatura |
| F0015 | Motore bloccato (stallo) | Carico meccanico eccessivo, ostruzione | Verificare meccanica, guide, cuscinetti, accoppiamento |
| F0020 | Guasto a terra | Dispersione verso terra nei cavi o nel motore | Misurare isolamento motore e cavi (megaohmetro) |
| F0030 | Guasto ventola inverter | Ventola interna non funziona | Sostituire ventola |
| F0051 | Errore parametri EEPROM | Memoria parametri corrotta | Reset parametri a default, ricaricare parametrizzazione |
| F0060 | Errore interno ASIC | Guasto hardware inverter | Sostituire inverter, contattare assistenza |
| F0070 | Errore DC link | Circuito intermedio DC fuori range | Verificare alimentazione, condensatori |
| F0072 | Guasto alimentazione 24V | 24V di controllo insufficiente | Verificare alimentatore 24V, cablaggio |
| F0080 | Segnale analogico assente | Ingresso analogico fuori range / cavo rotto | Verificare cablaggio sensore/segnale analogico |
| F0085 | Fault esterno | Segnale di fault dall'esterno (ingresso digitale) | Verificare cosa ha causato il fault esterno |
| F0090 | Errore controllore velocità | Velocità non raggiunta nel tempo previsto | Verificare meccanica, parametri rampa, carico |
| F0395 | Segnale encoder assente | Encoder non funziona o cavo rotto | Verificare encoder e cablaggio (solo se usato) |

### Warning principali (Axxxx) — non bloccanti

| Codice | Descrizione | Significato |
|--------|------------|-------------|
| A0501 | Limite corrente attivo | Motore sta tirando la corrente massima — possibile sovraccarico |
| A0502 | Limite tensione attivo | DC bus vicino al limite — decelerazione troppo rapida |
| A0503 | Limite coppia attivo | Coppia limitata dal parametro — motore non riesce a dare tutta la coppia |
| A0504 | Sovratemperatura motore (warning) | Temperatura motore alta ma non ancora in fault |
| A0505 | Sovratemperatura inverter (warning) | Inverter caldo ma ancora funzionante |
| A0910 | Limite velocità attivo | Velocità massima raggiunta |

### Reset fault G120C:
1. Dalla HMI: pagina Diagnostica Drive → selezionare drive → pulsante "Reset Fault"
2. Dall'inverter: ciclo di potenza (OFF/ON) o segnale di reset via morsettiera
3. Dal PLC: bit di reset via Profinet (automatico in alcuni casi)

---

## 5. CODICI FAULT SEW MOVI-C MCX91A

I codici fault dell'MCX91A vengono visualizzati:
- Sul display del servo drive (nel quadro elettrico o Junction Box)
- Sulla HMI nella pagina Diagnostica Drive (via Profinet)
- Nei LED di stato sul modulo (RUN/ERROR)

### Fault principali

| Codice | Descrizione | Causa tipica | Azione |
|--------|------------|-------------|--------|
| F01 | Sovracorrente | Cortocircuito motore, carico meccanico bloccato | Verificare cablaggio motore, resistenza isolamento, meccanica |
| F02 | Sovratensione DC bus | Decelerazione troppo rapida, rigenerazione eccessiva | Verificare rampe, resistenza di frenatura se presente |
| F03 | Guasto a terra | Dispersione verso terra cavi o motore | Misurare isolamento (megaohmetro) |
| F04 | Cortocircuito uscita | Cortocircuito tra fasi motore | Verificare cavi motore, connettore M23, isolamento |
| F05 | Sovratemperatura inverter | Sovraccarico prolungato, ventilazione insufficiente | Verificare ventilazione, ridurre carico, pulire |
| F06 | Sovratemperatura motore (PT1000) | Motore sovraccaricato, ambiente troppo caldo | Verificare carico, ventilazione, sensore PT1000 |
| F07 | Sovraccarico I²t motore | Corrente eccessiva per tempo prolungato | Verificare meccanica, dimensionamento |
| F08 | Timeout comunicazione MOVILINK DDI | Cavo ibrido motore-servo interrotto o danneggiato | Verificare cavo, connettore M23, sostituire cavo se necessario |
| F09 | Errore encoder (AZ2Z) | Encoder integrato non funziona | Verificare cavo, connettore, encoder nel motore |
| F10 | Errore freno (BZ) | Freno non si rilascia o non si chiude | Verificare alimentazione freno (400V BZ1, 24V BMKB), cablaggio, usura disco freno |
| F11 | STO (Safe Torque Off) attivo | Funzione sicurezza attivata | Verificare circuito di sicurezza, STO non è un fault ma una segnalazione |
| F14 | Sottotensione DC bus | Alimentazione insufficiente | Verificare alimentazione, fusibili |
| F15 | Sovraccarico | Coppia richiesta superiore al limite | Verificare meccanica, parametri coppia |
| F17 | Errore parametri | Parametrizzazione non valida | Ricaricare parametri da backup o riparametrizzare |
| F22 | Errore inseguimento posizione | Asse non raggiunge la posizione target | Verificare meccanica (ostruzione, giunto, cuscinetti), parametri regolatore |
| F25 | Errore comunicazione MOVILINK DDI | Comunicazione digitale motore-servo persa | Verificare cavo ibrido, connettori M23, terminazioni |
| F40 | Errore comunicazione Profinet | PLC non comunica con il servo | Verificare cavo Profinet, switch SCALANCE, indirizzo IP, nome dispositivo |

### Interpretazione display MCX91A:
- **LED verde fisso (RUN):** Servo operativo, nessun fault
- **LED verde lampeggiante:** Servo pronto ma non abilitato
- **LED rosso fisso (ERROR):** Fault attivo — leggere codice sul display
- **LED rosso lampeggiante:** Warning attivo
- **Display spento:** Nessuna alimentazione — verificare 24V e alimentazione potenza

### Reset fault MCX91A:
1. Dalla HMI: pagina Diagnostica Drive → selezionare servo → pulsante "Reset Fault"
2. Dal drive: tasto ACK/RESET sul frontale del modulo
3. Dal PLC: bit di reset controllword via Profinet

### Note specifiche MCX91A per motori con freno (770M2, 774M2, 816M2, 820M2):
- Il freno BZ1 si rilascia con 400V AC (prelevata dall'inverter)
- Il modulo BMKB 24V gestisce il rilascio rapido
- Se il freno non rilascia: il motore non si muove → sembra un blocco meccanico ma è elettrico
- Verificare SEMPRE lo stato freno prima di concludere "blocco meccanico"
- Sulla HMI: nella pagina del servo, il parametro "Brake status" indica se il freno è rilasciato o inserito

---

## 6. DOVE TROVARE LE INFORMAZIONI SULLA HMI (MTP1500)

### Pagine principali per la diagnostica:

| Pagina HMI | Cosa mostra | Quando usarla |
|------------|-------------|---------------|
| HOME | Stato generale macchina, modo operativo (AUTO/MAN/STOP) | Verifica rapida stato macchina |
| ALLARMI | Lista allarmi attivi e storici con timestamp | Primo controllo — quale allarme, quando |
| FORNO | Temperature zona per zona, stato bruciatori, setpoint | Allarmi temperatura, bruciatori |
| ENFORNADOR | Stato assi carico, posizioni, ciclo | Allarmi zona carico |
| DESENFORNADOR | Stato assi scarico, posizioni, ciclo | Allarmi zona scarico (F30xx) |
| COMANDI MANUALI | Pulsanti movimento manuale per ogni asse | Test movimenti in modalità MANUALE |
| DIAGNOSTICA DRIVE | Stato di ogni VFD/servo, fault attivo, corrente, velocità | Lettura codici fault inverter/servo |
| RICETTE | Parametri cottura attivi | Verifica setpoint ricetta |

### Come leggere lo stato di un drive dalla HMI:
1. Andare alla pagina **DIAGNOSTICA DRIVE** (o **Drive Status**)
2. Selezionare il drive per TAG (es. 816U2 per lo strappo scarico)
3. Informazioni visualizzate:
   - **Stato:** RUN / READY / FAULT / OFF
   - **Fault code:** codice fault attivo (es. F01, F0001)
   - **Corrente attuale:** in % o Ampere
   - **Velocità attuale:** in RPM o %
   - **Coppia attuale:** in % (per servo MCX91A)
   - **Temperatura:** inverter e/o motore (se disponibile)
   - **Posizione:** per assi posizionati (servo)
4. Pulsante **RESET FAULT** per resettare il fault dal pannello

### Come accedere ai comandi manuali:
1. Portare il selettore macchina su **MANUALE**
2. Sulla HMI, andare alla pagina **COMANDI MANUALI**
3. Selezionare la zona (Enfornador / Desenfornador / Forno)
4. Usare i pulsanti direzionali per muovere gli assi
5. Il movimento si ferma rilasciando il pulsante (uomo morto)

---

## 7. RIEPILOGO RAPIDO: TAG DRIVE → TAG MOTORE → TIPO

| TAG Drive | TAG Motore | Tipo Drive | Modello | Comunicazione | Zona |
|-----------|-----------|-----------|---------|---------------|------|
| 100U1 | 100M2 | VFD | Siemens G120C | Profinet | Forno |
| 102U1 | 102M2 | VFD | Siemens G120C | Profinet | Forno |
| 104U1 | 104M2 | VFD | Siemens G120C | Profinet | Forno |
| 106U1 | 106M2 | VFD | Siemens G120C | Profinet | Forno Z1 |
| 108U1 | 108M2 | VFD | Siemens G120C | Profinet | Forno Z2 |
| 110U1 | 110M2 | VFD | Siemens G120C | Profinet | Forno Z4 |
| 112U1 | 112M2 | VFD | Siemens G120C | Profinet | Forno Z6 |
| 114U1 | 114M2 | VFD | Siemens G120C | Profinet | Forno Z1 |
| 116U1 | 116M2 | VFD | Siemens G120C | Profinet | Forno Z3 |
| 118U1 | 118M2 | VFD | Siemens G120C | Profinet | Enfornador |
| 120U1 | 120M2 | VFD | Siemens G120C | Profinet | Enfornador |
| 122U1 | 122M2 | VFD | Siemens G120C | Profinet | Enfornador |
| 124U1 | 124M2 | VFD | Siemens G120C | Profinet | Enfornador |
| 126U1 | 126M2 | VFD | Siemens G120C | Profinet | Desenfornador |
| 764U2 | 764M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Enfornador |
| 766U2 | 766M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Enfornador |
| 768U2 | 768M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Enfornador |
| 770U2 | 770M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Enfornador |
| 772U2 | 772M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Enfornador |
| 774U2 | 774M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Enfornador |
| 814U2 | 814M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Desenfornador |
| 816U2 | 816M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Desenfornador |
| 818U2 | 818M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Desenfornador |
| 820U2 | 820M2 | Servo | SEW MCX91A | Profinet + MOVILINK DDI | Desenfornador |
