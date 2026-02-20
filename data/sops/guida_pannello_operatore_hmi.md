# GUIDA COMPLETA AL PANNELLO OPERATORE HMI
# Macchina: BKR-G-L 4000x32 (Forno Industriale per Cottura)
# Questo documento descrive OGNI schermata, pulsante, procedura e navigazione del pannello HMI

---

## PANORAMICA GENERALE DEL PANNELLO HMI

Il pannello HMI (Human Machine Interface) è l'interfaccia touch-screen che permette all'operatore di controllare e monitorare il forno BKR-G-L 4000x32. Dal pannello HMI è possibile: avviare e fermare la macchina, impostare ricette di cottura, monitorare temperature e stati motori, diagnosticare allarmi, gestire accessi con chiave utente.

L'HMI utilizza un sistema a pagine navigabili. La pagina principale è la HOME PAGE. Da essa si accede a tutte le altre sezioni tramite pulsanti e menu pop-up.

---

## CAPITOLO 1 - SISTEMA DI ACCESSO CON CHIAVE UTENTE (Users Key)

### Livelli di Accesso

Il sistema prevede 4 livelli di accesso, ciascuno con una chiave RFID dedicata:

- **Livello 1 (Operatore Base)**: Accesso alle pagine di stato e visualizzazione. Può vedere temperature, stati motori, allarmi attivi. NON può modificare parametri o ricette.
- **Livello 2 (Operatore Avanzato)**: Può operare la macchina in Automatico e Manuale. Può selezionare e attivare ricette già esistenti. NON può creare o modificare ricette.
- **Livello 3 (Supervisore/Tecnico)**: Accesso completo alle ricette: creazione, modifica, salvataggio. Accesso ai parametri di configurazione avanzata. Può modificare setpoint di temperatura e velocità.
- **Livello 4 (Costruttore/Alitech)**: Accesso riservato al costruttore. Parametri di calibrazione e configurazione di fabbrica.

### Come Effettuare il Login con Chiave

Procedura di login con chiave RFID:
1. Avvicinare la chiave RFID al lettore sul pannello principale (lettore PROFINET con nodo 506B7) OPPURE al lettore sul pannello HMI (875B7).
2. Il sistema riconosce automaticamente il livello associato alla chiave.
3. Sullo schermo appare l'indicazione del livello di accesso attivo.
4. L'icona chiave nell'header della HOME page mostra il livello corrente.

### Come Effettuare il Logout

Procedura di logout:
1. Allontanare la chiave RFID dal lettore.
2. Il sistema torna automaticamente al livello base (sola visualizzazione).
3. Dopo un timeout di inattività, il sistema effettua logout automatico.

### Problemi di Accesso

- Se l'allarme F021-506B7 è attivo: il lettore chiave del pannello principale non comunica. Controllare il cavo ethernet e verificare che il nodo sia alimentato.
- Se l'allarme F022-875B7 è attivo: il lettore chiave dell'HMI non comunica. Stessi controlli.
- Se la chiave non viene riconosciuta: verificare che la chiave sia autorizzata per la macchina, avvicinarla correttamente al lettore.

---

## CAPITOLO 2 - HOME PAGE (Pagina Principale)

### Descrizione della HOME Page

La HOME page è la schermata principale dell'HMI. Viene visualizzata all'avvio e contiene 5 elementi principali:

1. **Header (Intestazione superiore)**: Mostra il nome della macchina "BKR-G-L 4000x32", il livello di accesso corrente (icona chiave), data e ora.
2. **Schema Macchina (Vista dall'alto)**: Rappresentazione schematica della linea completa vista dall'alto. Mostra Enfornador (caricatore), Forno (oven) con le 6 zone, e Desenfornador (scaricatore). Cliccando su una sezione dello schema si accede direttamente alla pagina di quella sezione.
3. **Barra di Stato Motori**: Sotto lo schema macchina, indicatori colorati mostrano lo stato di ogni motore. Verde = funzionante. Rosso = allarme. Grigio = fermo.
4. **Pulsanti di Navigazione**: Pulsanti per accedere alle pagine principali: Enfornador, Forno, Desenfornador, Ricette, Trend, Allarmi, Consumo Elettrico.
5. **Barra degli Allarmi (in basso)**: Mostra l'ultimo allarme attivo con codice e descrizione. Premere per andare alla pagina Allarmi completa.

### Navigazione dalla HOME Page

Dalla HOME page si può accedere a:
- **Pagina Enfornador (Caricatore Forno)**: toccare la sezione Enfornador nello schema o il pulsante dedicato.
- **Pagina Forno**: toccare la sezione Forno nello schema o il pulsante dedicato.
- **Pagina Desenfornador (Scaricatore Forno)**: toccare la sezione Desenfornador o il pulsante dedicato.
- **Pagina Ricette**: pulsante "Ricette" o "Recipes".
- **Pagina Trend**: pulsante "Trend".
- **Pagina Allarmi**: toccare la barra allarmi in basso o il pulsante "Allarmi".
- **Pagina Consumo Elettrico**: pulsante "Consumo" o "Electrical Consumption".
- **Pagina Allarmi Linea**: mostra gli allarmi delle macchine collegate a monte e a valle.
- **Pagina Gestione Chiave**: per gestire gli accessi.

---

## CAPITOLO 3 - PAGINE SEZIONE MACCHINA (Comandi Locali)

### Header dei Comandi Locali (Comune a tutte le Pagine Macchina)

Ogni pagina di sezione macchina (Enfornador, Forno, Desenfornador) ha un header comune con 5 elementi:

1. **Stato Circuito EM (Emergency)**: Indicatore dello stato del circuito di emergenza. Verde = OK, circuito chiuso. Rosso lampeggiante = circuito aperto (e-stop premuto o porta aperta). Se rosso: impossibile operare la sezione.
2. **Selettore Ciclo**: Selettore a 3 posizioni visibile sullo schermo:
   - **0 (Off)**: Macchina in stand-by, nessuna operazione possibile.
   - **MAN (Manuale)**: Ogni movimento è comandato singolarmente dall'operatore. Utile per manutenzione e test.
   - **AUT (Automatico)**: Il ciclo automatico gestisce tutti i movimenti in sequenza secondo la ricetta attiva.
3. **Pulsante START (Verde)**: Avvia il ciclo (manuale o automatico) quando il selettore è su MAN o AUT. Attivo solo se il circuito EM è chiuso (verde).
4. **Pulsante STOP (Rosso)**: Arresta il ciclo in corso. In automatico, arresta il ciclo alla fine del movimento corrente.
5. **Pulsante RESET (Blu)**: Reset degli allarmi. Dopo aver risolto la causa di un allarme, premere RESET per cancellare l'allarme e permettere il riavvio.

### Menu Pop-Up di Navigazione Sezione

Ogni pagina di sezione ha un menu pop-up (accessibile toccando l'icona menu) con le seguenti sotto-pagine:
- **Pagina Principale**: La pagina principale della sezione con schema e indicatori di stato.
- **Pagina Impostazioni (Settings)**: Parametri operativi della sezione (velocità, posizioni, tempi).
- **Pagina Informazioni (Info)**: Dati di diagnostica: contatori ore, cicli, versione firmware.
- **Pagina Allarmi Attivi**: Lista degli allarmi attualmente attivi per questa sezione.

---

## CAPITOLO 4 - ENFORNADOR (CARICATORE FORNO / OVEN LOADER)

### 4.1 Pagina Principale Enfornador

La pagina principale dell'Enfornador mostra una rappresentazione visiva dei seguenti componenti:

1. **Trasportatore a Rulli di Ingresso (Infeed Roller Conveyor - motore 120M2)**: Trasporta le teglie (peelboard) dalla linea di produzione verso il forno. Stato: verde = in movimento, grigio = fermo.
2. **Catena a Denti di Ingresso (Infeed Peg Chain - motore 766M2)**: Catena con denti che aggancia le teglie e le posiziona per il caricamento. Un indicatore mostra la posizione della catena.
3. **Pala di Caricamento (Shovel/Wing - motori 770M2 FWD/BWD, 772M2 Belt, 774M2 UP/DOWN)**: La pala è il meccanismo principale che carica le teglie nel forno. Ha 3 movimenti:
   - **Avanti/Indietro (FWD/BWD - 770M2)**: Muove la pala dentro e fuori dal forno.
   - **Nastro Pala (Belt - 772M2)**: Il nastro trasportatore sulla pala che scorre le teglie.
   - **Su/Giù (UP/DOWN - 774M2)**: Alza e abbassa la pala per posizionare la teglia al livello corretto nel forno.
4. **Trasportatore a Rulli di Uscita (Outfeed Roller Conveyor - motore 122M2)**: Trasporta teglie verso la catena a denti di uscita.
5. **Catena a Denti di Uscita (Outfeed Peg Chain - motore 768M2)**: Catena che aggancia le teglie in uscita.
6. **Tela Intermedia (Intermediate Belt - motore 1001SF10)**: Nastro intermedio tra il trasportatore a rulli e la pala. Ha un nosebar che si alza e si abbassa pneumaticamente.

### 4.2 Funzionamento dell'Enfornador

**Ciclo Automatico di Caricamento**:
1. Le teglie arrivano sul trasportatore a rulli di ingresso (120M2).
2. La catena a denti (766M2) le aggancia e le posiziona nella zona di raccolta.
3. Quando un gruppo di max 3 teglie è formato, la tela intermedia le trasferisce alla pala.
4. La pala si posiziona all'altezza corretta (movimento UP/DOWN) sulla corrente livello.
5. La pala avanza nel forno (movimento FWD).
6. Il nastro della pala (Belt) deposita le teglie sulle pietre del forno.
7. La pala si ritira (movimento BWD).
8. Il ciclo si ripete per il livello successivo.

**In Modalità Manuale**: Ogni singolo motore/movimento può essere comandato individualmente premendo i pulsanti corrispondenti sulla pagina HMI.

### 4.3 Pagina Impostazioni (Settings) Enfornador

Accessibile dal menu pop-up. Permette di configurare (livello di accesso 3 richiesto):
- Velocità dei trasportatori a rulli.
- Velocità della catena a denti.
- Posizioni di fine corsa della pala (quote encoder).
- Tempi di ritardo tra un movimento e l'altro.
- Numero massimo di teglie per gruppo.

### 4.4 Pagina Informazioni (Info) Enfornador

Mostra dati di diagnostica e contatori:
- Ore totali di funzionamento dell'Enfornador.
- Numero totale di cicli eseguiti.
- Contatori manutenzione (ore fino a prossima manutenzione).
- Versione firmware dei drive motori.

### 4.5 Allarmi Specifici Enfornador

Esempi di allarmi dell'Enfornador e come appaiono sulla HMI:
- **F1001**: Circuito EM Enfornador disattivato. Causa: e-stop premuto o porta aperta. Sulla HMI: l'indicatore EM diventa rosso. Azione: verificare tutti gli e-stop e le porte, risolvere, premere RESET.
- **F1044**: Pala non in posizione di lavoro. La pala non raggiunge il fine corsa. Sulla HMI: icona posizione pala in allarme. Azione: controllare fine corsa, richiamare la posizione in manuale.
- **F1046/F1047/F1048/F1049/F1050**: Limite di coppia motore raggiunto. Il motore ha incontrato troppa resistenza. Sulla HMI: il motore corrispondente diventa rosso. Azione: controllare inceppamenti, fare test in manuale.
- **F1052**: Gruppo teglie non corretto. Più di 3 teglie sul trasportatore di ingresso. Sulla HMI: allarme sulla zona di raccolta. Azione: rimuovere la teglia in eccesso.

---

## CAPITOLO 5 - FORNO (OVEN) - Sezione Più Complessa

### 5.1 Pagina Principale Forno

La pagina principale del Forno mostra la rappresentazione del forno con le sue zone:

**Struttura del Forno**: Il forno BKR-G-L 4000x32 ha 6 zone di cottura. Le pietre (correnti) trasportate da catene scorrono attraverso tutte le zone dall'ingresso all'uscita. Il forno ha 2 bruciatori principali (Zona 1 e Zona 3) che riscaldano le 6 zone attraverso circolazione di aria calda.

Componenti visibili sulla pagina HMI:
1. **Catene di Pietre (Stone Chains - motore 100M1)**: Trasportano le pietre di cottura attraverso il forno. Un indicatore mostra la velocità corrente e lo stato.
2. **Bruciatore Zona 1 (150EBR0)**: Riscalda le zone 1 e 2. Gli stati possibili del bruciatore sulla HMI sono:
   - **Off (Grigio)**: Bruciatore spento.
   - **Purging (Giallo)**: Fase di spurgo - ventilazione della camera prima dell'accensione.
   - **Flame On (Arancione/Rosso)**: Fiamma accesa, bruciatore in funzione.
   - **Reduction (Blu)**: Fase di riduzione - il bruciatore si sta spegnendo gradualmente.
   - **Fault (Rosso lampeggiante)**: Guasto - il bruciatore è in errore. Verificare il codice errore.
   - **Disabled (Grigio scuro)**: Bruciatore disabilitato manualmente.
3. **Bruciatore Zona 3 (160EBR0)**: Riscalda le zone 3, 4, 5 e 6. Stessi stati del bruciatore Zona 1.
4. **Ventilatori di Ricircolazione (Hot Fumes Recirculation Fans)**: Ventilatore zona 1 (114M2) e zona 3 (116M2). Fanno circolare l'aria calda nella camera di cottura. Stato: verde = in rotazione, grigio = fermo.
5. **Ventilatori Camino (Chimney Fans)**: Scaricano i fumi in eccesso. Operano anche quando il circuito EM è aperto.
6. **Serrande/Damper (Valvole modulanti)**: Ogni zona ha serrande che regolano il flusso d'aria calda. La posizione delle serrande è mostrata in percentuale (0-100%). Controllate automaticamente dal PLC in base alla ricetta.
7. **Temperature**: Ogni zona mostra la temperatura attuale letta dalle termocoppie. Il colore indica:
   - **Verde**: Temperatura nel range del setpoint.
   - **Giallo**: Temperatura in avvicinamento al setpoint.
   - **Rosso**: Sovratemperatura o sottortemperatura.

### 5.2 Stato Generale del Forno sulla HMI

Lo stato del forno è mostrato nell'header della pagina. I possibili stati sono:
- **OFF**: Forno completamente spento. Bruciatori off, catene ferme.
- **Heating (Riscaldamento)**: Il forno sta riscaldando verso il setpoint della ricetta. I bruciatori sono accesi, le temperature salgono.
- **Ready (Pronto)**: Tutte le zone hanno raggiunto il setpoint. Il forno è pronto per la cottura.
- **Cooling (Raffreddamento)**: Il forno si sta raffreddando dopo lo spegnimento dei bruciatori.
- **Overtemperature (Sovratemperatura)**: Una o più zone hanno superato il limite sicuro. Il forno regola automaticamente le serrande per ridurre la temperatura.

### 5.3 Navigazione nelle Sotto-Pagine del Forno

Dal menu pop-up della pagina Forno si accede a:

#### 5.3.1 Pagina Temperature Zone
Mostra in dettaglio le temperature di tutte e 6 le zone:
- Temperatura attuale (letta dalle termocoppie).
- Setpoint attivo (dalla ricetta corrente).
- Differenza tra attuale e setpoint (delta).
- Temperatura delle pietre (sensore 1000PT1).
- Grafico a barre per confronto visivo rapido.

#### 5.3.2 Pagina Serrande (Dampers)
Mostra la posizione di ogni serranda per ogni zona (0-100%). Le serrande sono controllate da blocchi analogici PROFINET:
- Zone 1, 2, 3: Blocchi 1030E, 1031E, 1032E.
- Zone 4, 5, 6: Blocchi 1050E, 1051E, 1052E.
Se un blocco analogico perde la comunicazione PROFINET (allarmi F2025-F2030), le serrande corrispondenti non vengono più comandate e il forno potrebbe non regolare correttamente la temperatura.

#### 5.3.3 Pagina Bruciatori (Burners)
Mostra lo stato dettagliato di ciascun bruciatore:
- Stato corrente (Off/Purging/Flame On/Reduction/Fault/Disabled).
- Temperatura camera di combustione.
- Codice errore del bruciatore (se in Fault). Riferirsi al manuale del bruciatore Weishaupt per i codici errore specifici.
- Contatore ore di funzionamento.
- Pulsante per accensione/spegnimento (con livello accesso adeguato).

#### 5.3.4 Pagina Pulizia (Cleaning/Brush)
Il forno ha un sistema di pulizia delle pietre all'uscita:
- **Escova de Pedras (Stone Brush - motore 102M2)**: Spazzola rotante che pulisce le pietre.
- **Attuatore Escova (Brush Actuator - 80U1)**: Posiziona la spazzola a contatto con le pietre.
- **Nastro Pulizia (Cleaning Belt - motore 104M1)**: Nastro che rimuove i residui dalla spazzola.
Dalla pagina è possibile controllare la posizione della spazzola, verificare il livello di usura, e verificare gli allarmi relativi (F2141, F2142).

#### 5.3.5 Pagina Lubrificazione Catene (Chain Lubrication)
- Pompa di lubrificazione (132M1): Lubrifica le catene di pietre.
- Livello olio (sensore 1001SL4): Se basso, allarme F2129.
- Pressione olio (1001SP3): Se bassa, allarme F2130.
- Procedura: dopo la lubrificazione (allarme F2144 informativo), sollevare le ruote di lubrificazione dalle catene.

#### 5.3.6 Pagina Tensionamento Catene (Chain Tensioning)
- Pompa di tensionamento idraulico (130M1): Mantiene la corretta tensione delle catene.
- Pressione di tensionamento (sensore 1000SPA2).
- Se la pressione è sotto il limite: allarme F2120, catene ferme (100M1 inibito).
- Se la pompa funziona troppo a lungo: allarme F2121.
- Indicatori di elongazione catena (F2122, F2123): se il cilindro di tensionamento raggiunge il fine corsa, potrebbe essere necessario rimuovere maglie dalla catena.

#### 5.3.7 Ingresso Forno (Entrada)
- Lubrificazione catena a pioli: sistema automatico con allarme F02131.
- Sensore temperatura pietre (1000PT1): Misura la temperatura delle pietre all'ingresso.

#### 5.3.8 Uscita Forno (Saida)
- Spazzola di pulizia pietre con attuatore.
- Torre di segnalazione luminosa (1040TLI9).

### 5.4 Allarmi Specifici del Forno

Allarmi frequenti del forno visibili sulla HMI:
- **F2001**: Circuito EM Forno disattivato. Tutti i motori inibiti tranne ricircolazione, bruciatori e camino.
- **F2101/F2107**: Guasto bruciatore zona 1/zona 3. Il bruciatore si spegne. Controllare il codice errore specifico sull'unità bruciatore.
- **F2102/F2108**: Temperatura pericolosa raggiunta nella camera di combustione (rilevata dal termoregolatore Jumo). Bruciatore si spegne di sicurezza.
- **F2104/F2110**: Sovratemperatura bruciatore (rilevata dal bruciatore stesso). Bruciatore si spegne.
- **F2131-F2136**: Sovratemperatura zone 1-6. Temperature della camera di cottura oltre il setpoint memorizzato (memo SP). Le serrande si regolano automaticamente. Ridurre il setpoint o caricare prodotto.
- **F2120**: Pressione di tensionamento catene troppo bassa. Catene di pietre ferme.
- **F2129**: Livello olio lubrificazione basso. Riempire il serbatoio olio.

---

## CAPITOLO 6 - DESENFORNADOR (SCARICATORE FORNO / OVEN UNLOADER)

### 6.1 Pagina Principale Desenfornador

La pagina principale del Desenfornador mostra:

1. **Retrátil (Reciprocator - motore 816M2)**: Il meccanismo che entra nel forno per estrarre le teglie dalle pietre. Movimento avanti/indietro.
2. **Movimento Su/Giù Retrátil (UP/DOWN - motore 820M2)**: Posiziona il reciprocator all'altezza corretta per estrarre le teglie.
3. **Tela Intermediária (Intermediate Belt - motore 1061SF8)**: Nastro intermedio che riceve le teglie dal reciprocator.
4. **Trasportatore a Rulli di Uscita**: Trasporta le teglie verso la linea successiva.
5. **Sistema di Scarico Forzato Prodotto**: Permette di scaricare manualmente il prodotto dal forno in caso di emergenza o manutenzione.

### 6.2 Ciclo di Scaricamento

**Ciclo Automatico**:
1. Il reciprocator si posiziona all'altezza corretta (UP/DOWN).
2. Il reciprocator avanza nel forno (FWD).
3. I denti del reciprocator catturano le teglie.
4. Il reciprocator si ritira (BWD) portando le teglie fuori dal forno.
5. Le teglie vengono depositate sulla tela intermedia.
6. La tela intermedia le trasferisce al trasportatore a rulli.
7. Il ciclo si ripete per tutte le teglie pronte.

### 6.3 Scarico Forzato del Prodotto

Lo scarico forzato è una funzione speciale disponibile sulla pagina del Desenfornador con 8 elementi:
1. Pulsante di attivazione scarico forzato (richiede livello di accesso adeguato).
2. Indicatore di posizione del reciprocator.
3. Indicatore del numero di teglie rimanenti nel forno.
4. Contatore teglie scaricate.

Procedura per lo Scarico Forzato:
1. Portare il selettore ciclo su MAN (Manuale).
2. Attivare la funzione "Scarico Forzato" dal pulsante dedicato.
3. Il reciprocator eseguirà cicli continui per svuotare il forno.
4. Monitorare il contatore teglie per verificare il completamento.
5. Quando il forno è vuoto, disattivare la funzione.

### 6.4 Allarmi Specifici Desenfornador

- **F3001**: Circuito EM Desenfornador disattivato. Controllare e-stop e porte.
- **F3044**: Reciprocator non in posizione di lavoro. Il fine corsa non è raggiunto.
- **F3046/F3047**: Limite di coppia motore raggiunto. Il reciprocator ha incontrato resistenza eccessiva. Controllare inceppamenti meccanici, fare test in manuale.

---

## CAPITOLO 7 - PAGINA RICETTE (RECIPES)

### 7.1 Concetto di Ricetta

Una ricetta è un insieme di parametri di cottura che definisce:
- **Temperatura setpoint** per ciascuna delle 6 zone del forno.
- **Velocità delle catene di pietre** (100M1) - determina il tempo di cottura.
- **Posizione delle serrande** - distribuzione del calore.
- **Parametri aggiuntivi**: tempi, ritardi.

Le ricette sono memorizzate nel PLC e possono essere gestite dall'HMI.

### 7.2 Procedura per Creare una Nuova Ricetta

Livello di accesso richiesto: 3 (Supervisore/Tecnico)

Procedura:
1. Accedere alla pagina Ricette dall'HOME page.
2. Premere il pulsante "Nuova Ricetta" o "New Recipe".
3. Inserire un nome per la ricetta (max 20 caratteri).
4. Impostare i parametri per ciascuna zona:
   - Temperatura zona 1 (esempio: 230°C).
   - Temperatura zona 2 (esempio: 240°C).
   - Temperatura zona 3 (esempio: 250°C).
   - Temperatura zona 4 (esempio: 245°C).
   - Temperatura zona 5 (esempio: 235°C).
   - Temperatura zona 6 (esempio: 220°C).
5. Impostare la velocità delle catene.
6. Confermare e salvare premendo "Save" o "Salva".

### 7.3 Procedura per Selezionare una Ricetta

Livello di accesso richiesto: 2 o superiore

Procedura:
1. Accedere alla pagina Ricette.
2. Scorrere la lista delle ricette disponibili.
3. Toccare la ricetta desiderata per selezionarla.
4. Premere "Seleziona" o "Select".
5. La ricetta selezionata viene evidenziata.

### 7.4 Procedura per Attivare una Ricetta

Livello di accesso richiesto: 2 o superiore

Procedura:
1. Assicurarsi che la ricetta desiderata sia selezionata.
2. Premere il pulsante "Attiva" o "Activate".
3. Confermare l'attivazione nel pop-up di conferma.
4. I setpoint di temperatura vengono inviati al PLC.
5. Lo stato del forno passa a "Heating" se i bruciatori sono accesi.
6. Verificare che le temperature inizino ad avvicinarsi ai setpoint.

NOTA IMPORTANTE: Attivare una ricetta NON accende automaticamente i bruciatori. I bruciatori devono essere accesi separatamente dalla pagina Forno/Bruciatori.

### 7.5 Procedura per Salvare Modifiche a una Ricetta

Livello di accesso richiesto: 3

Procedura:
1. Selezionare la ricetta da modificare.
2. Modificare i parametri desiderati.
3. Premere "Salva" o "Save".
4. Se la ricetta è attualmente attiva, i nuovi setpoint vengono applicati immediatamente.

### 7.6 Procedura per Leggere i Parametri di una Ricetta

Procedura (disponibile a tutti i livelli):
1. Accedere alla pagina Ricette.
2. Selezionare la ricetta da leggere.
3. I parametri vengono visualizzati sullo schermo:
   - Temperature setpoint per ogni zona.
   - Velocità catene.
   - Parametri aggiuntivi.
4. Se non si hanno i permessi di modifica, i campi sono in sola lettura.

### 7.7 Procedura per Rinominare una Ricetta

Livello di accesso richiesto: 3

Procedura:
1. Selezionare la ricetta da rinominare.
2. Premere il pulsante "Rinomina" o "Rename".
3. Inserire il nuovo nome (max 20 caratteri).
4. Confermare.

### 7.8 Procedura per Eliminare una Ricetta

Livello di accesso richiesto: 3

Procedura:
1. Selezionare la ricetta da eliminare.
2. Premere "Elimina" o "Delete".
3. Confermare nel pop-up di conferma.
4. La ricetta viene rimossa dalla lista.
5. NON è possibile eliminare la ricetta attualmente attiva.

---

## CAPITOLO 8 - PAGINA TREND

### 8.1 Descrizione

La pagina Trend mostra grafici storici delle temperature nel tempo. È uno strumento di diagnostica essenziale per:
- Verificare la stabilità delle temperature durante la cottura.
- Identificare derive termiche o oscillazioni anomale.
- Confrontare le temperature effettive con i setpoint.
- Documentare il profilo di cottura per il controllo qualità.

### 8.2 Utilizzo della Pagina Trend

Funzionalità disponibili:
- **Selezione zone**: Attivare/disattivare la visualizzazione di ciascuna zona (1-6).
- **Intervallo temporale**: Selezionare l'intervallo (1 ora, 4 ore, 8 ore, 24 ore).
- **Zoom**: Zoomare su un periodo specifico toccando e trascinando sullo schermo.
- **Cursore**: Toccare un punto del grafico per leggere il valore esatto di temperatura e il timestamp.
- **Esportazione**: Esportare i dati del trend (se disponibile con il livello di accesso adeguato).

---

## CAPITOLO 9 - PAGINA ALLARMI

### 9.1 Struttura della Pagina Allarmi

La pagina Allarmi mostra tutti gli allarmi in una lista ordinata con:
- **Codice allarme** (esempio: F2101).
- **Descrizione dell'allarme** (in portoghese/inglese).
- **Data e ora** di attivazione.
- **Stato**: Attivo (rosso), Riconosciuto (giallo), Risolto (verde).
- **Categoria**: General, Oven Loader, Oven, Oven Unloader, Motors.

### 9.2 Navigazione e Filtri

Funzionalità della pagina allarmi:
- **Filtro per Sezione**: Mostrare solo allarmi dell'Enfornador, Forno, o Desenfornador.
- **Filtro per Stato**: Mostrare solo allarmi attivi, o anche gli storici.
- **Ricerca**: Cercare per codice allarme specifico.
- **Storico**: Accedere allo storico allarmi per analisi.
- **Reset Allarme**: Selezionare un allarme e premere RESET (dalla pagina allarmi o dal pulsante RESET nell'header).

### 9.3 Procedura per Gestire un Allarme sulla HMI

Procedura standard:
1. Quando un allarme appare, la barra allarmi in basso sulla HOME page mostra il codice e la descrizione.
2. Toccare la barra allarmi per andare alla pagina Allarmi dettagliata.
3. Leggere il codice allarme e la descrizione.
4. Andare alla pagina della sezione corrispondente per verificare visivamente il problema:
   - Allarmi F1xxx: andare alla pagina Enfornador.
   - Allarmi F2xxx: andare alla pagina Forno.
   - Allarmi F3xxx: andare alla pagina Desenfornador.
   - Allarmi Fxxx (senza prefisso): allarmi generali, verificare dalla HOME page.
   - Allarmi FMxxxx: allarmi motori, verificare lo stato motori.
5. Risolvere la causa dell'allarme (vedi procedura specifica per ciascun tipo di allarme).
6. Premere RESET sulla HMI.
7. Se l'allarme si ripresenta: la causa non è stata risolta completamente. Ripetere la diagnosi.

---

## CAPITOLO 10 - PAGINA CONSUMO ELETTRICO (Electrical Consumption)

La pagina Consumo Elettrico mostra:
- Consumo istantaneo in kW.
- Consumo giornaliero in kWh.
- Consumo mensile.
- Grafici a barre per confronto tra giorni/settimane.

Questa pagina è utile per:
- Monitorare l'efficienza energetica del forno.
- Identificare consumi anomali che potrebbero indicare problemi (esempio: un motore che consuma più del normale potrebbe avere un cuscinetto guasto).

---

## CAPITOLO 11 - PULSANTI FISICI (Non HMI) E LORO RELAZIONE CON L'HMI

### 11.1 Pulsantiera OP1 (Pannello Principale)

La pulsantiera OP1 si trova sul pannello elettrico principale e ha 4 pulsanti:
1. **Pulsante E-Stop (Rosso a fungo)**: Arresto di emergenza di tutta la macchina. Premendolo: allarme F001-520SBE1, tutti i circuiti EM si aprono. Sulla HMI: tutti gli indicatori EM diventano rossi. Per reset: ruotare il fungo, poi premere RESET sull'HMI.
2. **Pulsante E-Stop HMI (Rosso a fungo)**: Specifico per il pannello HMI. Allarme F002-872SBE1. Stessa procedura di reset.
3. **Pulsante RESET (Blu)**: Equivalente al pulsante RESET sull'HMI. Può essere usato per resettare gli allarmi anche senza toccare lo schermo.
4. **Pulsante Conferma/Acknowledge**: Per confermare operazioni specifiche.

### 11.2 Pulsantiera PL1 (Lato Servizio Enfornador)

La pulsantiera PL1 si trova sul lato servizio dell'Enfornador e ha 5 elementi:
1. **Pulsante E-Stop (Rosso a fungo)**: Arresto di emergenza locale dell'Enfornador. Allarme F1002-521SBE1. Sulla HMI: indicatore EM Enfornador diventa rosso.
2. **Selettore Ciclo a Chiave (Off / MAN / AUT)**: Selettore fisico che corrisponde al selettore ciclo mostrato sull'HMI. La posizione del selettore fisico si riflette nell'indicatore HMI.
3. **Pulsante START (Verde)**: Equivalente al pulsante START sull'HMI per l'Enfornador.
4. **Pulsante STOP (Rosso)**: Equivalente al pulsante STOP sull'HMI per l'Enfornador.
5. **Pulsante RESET (Blu)**: Reset allarmi equivalente al RESET sulla HMI.

### 11.3 Pulsantiera PL2 (Lato Servizio Desenfornador)

La pulsantiera PL2 si trova sul lato servizio del Desenfornador e ha 3 elementi:
1. **Pulsante E-Stop (Rosso a fungo)**: Arresto di emergenza locale del Desenfornador. Allarme F3002-521SBE7. Sulla HMI: indicatore EM Desenfornador diventa rosso.
2. **Selettore Ciclo a Chiave (Off / MAN / AUT)**: Selettore fisico per il ciclo del Desenfornador.
3. **Pulsante START (Verde)**: Avvia il ciclo del Desenfornador.

### 11.4 Accesso dalla Porta (Door Access) - 2 Pulsanti con Procedura a 8 Passi

Per accedere alle aree protette della macchina (porte dell'Enfornador o Desenfornador), è necessaria una procedura di sicurezza a 8 passi:

1. **Portare il selettore ciclo su 0 (Off)** sia sulla pulsantiera locale sia sull'HMI.
2. **Premere il pulsante STOP** sulla pulsantiera locale per assicurarsi che tutti i movimenti siano fermi.
3. **Attendere l'arresto completo** di tutti i motori della sezione. Verificare sull'HMI che tutti i motori siano in stato "Fermo" (grigio).
4. **Premere il pulsante di richiesta accesso** sulla pulsantiera vicino alla porta. Un indicatore luminoso segnala che la richiesta è stata accettata.
5. **Attendere la conferma sull'HMI**: Il sistema verifica che tutti i movimenti siano fermi e che sia sicuro aprire la porta.
6. **Lo sblocco magnetico della porta si attiva**: La porta può essere aperta.
7. **Entrare nell'area protetta**. Il sistema di sicurezza impedisce qualsiasi avvio automatico o manuale mentre la porta è aperta. Sulla HMI: allarme di porta aperta (F1005/F1006/F1007 per Enfornador, F3005/F3006 per Desenfornador).
8. **Al termine**: Uscire dall'area, chiudere la porta, verificare che l'allarme di porta aperta si cancelli, portare il selettore su MAN o AUT, premere RESET, premere START.

---

## CAPITOLO 12 - PROCEDURE OPERATIVE COMUNI DALL'HMI

### 12.1 Come Avviare la Macchina (Procedura Completa)

Procedura di avvio completo del forno:
1. Verificare che il pannello principale sia alimentato (interruttore principale ON).
2. Verificare che tutti i pulsanti E-Stop siano disinseriti (ruotati).
3. Verificare che tutte le porte siano chiuse.
4. Sulla HMI: verificare che tutti gli indicatori EM siano verdi.
5. Premere RESET sulla HMI per cancellare eventuali allarmi residui.
6. Selezionare la ricetta desiderata dalla pagina Ricette e attivarla.
7. Accendere i bruciatori dalla pagina Forno/Bruciatori.
8. Attendere che il forno raggiunga lo stato "Heating" e poi "Ready".
9. Portare il selettore ciclo dell'Enfornador su AUT.
10. Portare il selettore ciclo del Desenfornador su AUT.
11. Premere START per ciascuna sezione.
12. La macchina è in funzione automatica - le teglie vengono caricate, cotte e scaricate automaticamente.

### 12.2 Come Spegnere la Macchina

Procedura di spegnimento:
1. Completare il ciclo di cottura in corso (oppure eseguire Scarico Forzato se necessario).
2. Spegnere i bruciatori dalla pagina Forno/Bruciatori.
3. Portare i selettori ciclo su 0 (Off).
4. Attendere il raffreddamento del forno.
5. NON spegnere il pannello principale finché la temperatura non è sotto i 100°C - i ventilatori di ricircolazione e camino devono continuare a funzionare durante il raffreddamento.

### 12.3 Come Resettare un Allarme

Procedura di reset allarme:
1. Identificare l'allarme dalla barra allarmi o dalla pagina Allarmi.
2. Risolvere la causa dell'allarme:
   - Se E-Stop: ruotare il fungo per disinserirlo.
   - Se porta aperta: chiudere la porta.
   - Se sovratemperatura: attendere che la temperatura scenda.
   - Se guasto motore: verificare il motore e risolvere il problema.
3. Premere il pulsante RESET (sulla HMI o sulla pulsantiera fisica).
4. L'allarme deve scomparire dalla barra degli allarmi attivi.
5. Se l'allarme NON scompare: la causa non è stata risolta. Ripetere la diagnosi.
6. Dopo il reset, se si vuole riavviare: portare il selettore su MAN o AUT e premere START.

### 12.4 Come Passare da Automatico a Manuale

Procedura:
1. Premere STOP per fermare il ciclo automatico in corso.
2. Portare il selettore ciclo da AUT a MAN.
3. In modalità manuale, ogni motore può essere comandato singolarmente toccando il pulsante corrispondente sulla HMI.
4. Fare attenzione: in manuale non ci sono sequenze automatiche di sicurezza. L'operatore è responsabile dei movimenti.

### 12.5 Come Verificare lo Stato dei Motori

Dalla pagina della sezione corrispondente:
- **Verde**: Motore in funzione, nessun problema.
- **Grigio**: Motore fermo, nessun allarme.
- **Rosso**: Motore in allarme. Toccare l'indicatore del motore per vedere il codice allarme.
- **Giallo/Arancione**: Motore in stato intermedio (es. attesa comando).

Per maggiori dettagli, andare alla pagina Info della sezione per vedere: contatori ore, stato drive, codici errore specifici.

---

## CAPITOLO 13 - CODICI ALLARME COMPLETI (ORGANIZZATI PER SEZIONE)

### 13.1 Allarmi Generali (F001-F042)

| Codice | Descrizione | Causa | Reazione | Rimedio |
|--------|-------------|-------|----------|---------|
| F001-520SBE1 | E-Stop Pannello Principale premuto | Pulsante emergenza premuto | Tutte le sezioni inibite (auto/manuale) | Verificare, disinserire e-stop, reset HMI |
| F002-872SBE1 | E-Stop HMI premuto | Pulsante emergenza HMI premuto | Tutte le sezioni inibite | Verificare, disinserire, reset |
| F004-520SBE1 | Guasto pulsante E-Stop Pannello Principale | Malfunzionamento pulsante | Sezioni inibite | Controllare cablaggio, integrità pulsante |
| F005-872SBE1 | Guasto pulsante E-Stop HMI | Malfunzionamento pulsante | Sezioni inibite | Controllare cablaggio, integrità pulsante |
| F011 | Guasto circuito sicurezza EM Ch1 | Malfunzionamento uscita sicurezza | Uscite in stato sicuro. Enfornador, forno, desenfornador inibiti | Controllare potenziali esterni, cablaggio, contattori. Sostituire modulo sicurezza |
| F012 | Guasto circuito sicurezza EM Ch2 | Malfunzionamento uscita sicurezza | Come F011 | Come F011 |
| F013 | Guasto feedback circuito EM | Contattore sicurezza non corrisponde | Contattori in stato sicuro | Ispezionare integrità contattore, cablaggio |
| F014-56FU1 | Soppressore picchi tensione scattato | Sovratensione | — | Controllare problemi elettrici sulla linea |
| F015-57QF2 | Interruttore aria condizionata pannello | Sovracorrente/cortocircuito | Unità AC off | Controlli standard protezione |
| F017-62QF1 | Guasto interruttore circuito elettronico 1 | Canale scattato per sovracorrente | Enfornador, Forno, Desenfornador inibiti | Identificare canale tramite LED, controlli standard |
| F018-63QF1 | Guasto interruttore circuito elettronico 2 | Canale scattato | Come F017 | Come F017 |
| F021-506B7 | Guasto comunicazione lettore chiave pannello | PROFINET mancante | Impossibile leggere chiave accesso | Controllare cavo ethernet, verificare nodo alimentato |
| F022-875B7 | Guasto comunicazione lettore chiave HMI | PROFINET mancante | Impossibile leggere chiave accesso | Controllare cavo ethernet |
| F023 | Guasto comunicazione PN/PN Coupler macchina a monte | PROFINET mancante | Nessuno scambio dati con linea a monte. Enfornador anomalo | Controllare cavo ethernet |
| F024 | Guasto comunicazione PN/PN Coupler macchina a valle | PROFINET mancante | Nessuno scambio dati con linea a valle. Desenfornador anomalo | Controllare cavo ethernet |
| F031 | E-Stop macchina a monte premuto | E-stop premuto a monte | Enfornador inibito | Verificare, reset e-stop a monte |
| F033 | Guasto pulsante E-Stop macchina a monte | Malfunzionamento pulsante | Enfornador inibito | Controllare cablaggio, integrità pulsante |
| F035-530KM5_6 | Guasto circuito EM1 macchina a monte | Malfunzionamento uscita sicurezza | Uscite in stato sicuro | Controllare potenziali, cablaggio, contattori |
| F036-530KM7_8 | Guasto circuito EM macchina a valle | Malfunzionamento | Uscite in stato sicuro | Controllare potenziali, cablaggio |
| F041 | Porta area pulizia Kortlever aperta | Porta aperta | Enfornador inibito | Verificare, chiudere porta |
| F042 | Guasto porta area pulizia Kortlever | Malfunzionamento porta | Enfornador inibito | Controllare cablaggio, sensore porta |

### 13.2 Allarmi Enfornador (F1001-F1103)

| Codice | Descrizione | Causa | Reazione | Rimedio |
|--------|-------------|-------|----------|---------|
| F1001 | Circuito EM Enfornador disattivato | E-stop, porte aperte, emergenza | Tutti i motori Enfornador inibiti | Verificare tutti gli e-stop e porte, reset |
| F1002 | E-Stop porta lato servizio Enfornador | Pulsante premuto | Enfornador inibito | Verificare, disinserire e-stop |
| F1003 | E-Stop porta lato opposto 1 Enfornador | Pulsante premuto | Enfornador inibito | Verificare, disinserire |
| F1004 | E-Stop porta lato opposto 2 Enfornador | Pulsante premuto | Enfornador inibito | Verificare, disinserire |
| F1005 | Porta lato L13 Enfornador aperta | Porta aperta | Enfornador inibito | Verificare, chiudere porta |
| F1006 | Porta 1 lato PP1 Enfornador aperta | Porta aperta | Enfornador inibito | Chiudere porta |
| F1007 | Porta 2 lato PP1 Enfornador aperta | Porta aperta | Enfornador inibito | Chiudere porta |
| F1021 | Guasto comunicazione IO-Link Master Enfornador | PROFINET mancante | Enfornador inibito | Controllare cavo ethernet |
| F1031 | Pressione pneumatica Enfornador bassa | Pressione sotto limite | Enfornador potrebbe funzionare in modo anomalo | Verificare valvola principale, pressione, tubo aria |
| F1036 | Interruttore alimentazione JB2 Enfornador scattato | Sovracorrente/cortocircuito | Pannello JB2 non alimentato, Enfornador inibito | Controlli standard protezione |
| F1041 | JB2 Enfornador scollegato | Connettore XCJB2 staccato | Enfornador inibito | Collegare i connettori |
| F1042 | Connettore motore rulli ingresso scollegato | Connettore XC120 staccato | Motore corrispondente inibito | Collegare i connettori |
| F1043 | Connettore motore rulli uscita scollegato | Connettore XC122 staccato | Motore corrispondente inibito | Collegare i connettori |
| F1044 | Pala Enfornador non in posizione di lavoro | Fine corsa non raggiunto | Enfornador inibito | Controllare posizionamento, fine corsa, integrità sensore |
| F1045 | Tela intermedia non in posizione di lavoro | Fine corsa non raggiunto | Motore corrispondente inibito | Controllare posizionamento, fine corsa |
| F1046 | Limite coppia catena denti ingresso | Coppia massima raggiunta | Motore inibito | Controllare inceppamenti teglie |
| F1047 | Limite coppia catena denti uscita | Coppia massima raggiunta | Motore inibito | Controllare inceppamenti teglie |
| F1048 | Limite coppia movimento avanti/indietro pala | Coppia massima raggiunta | Motore inibito | Controllare inceppamenti meccanici |
| F1049 | Limite coppia nastro pala | Coppia massima raggiunta | Motore inibito | Controllare inceppamenti |
| F1050 | Limite coppia movimento su/giù pala | Coppia massima raggiunta | Motore inibito | Controllare inceppamenti |
| F1052 | Gruppo teglie non corretto | Più di 3 teglie sul trasportatore | Operazione automatica inibita per rulli 120M2 | Rimuovere teglia in eccesso |
| F1053 | Tempo limite trasferimento rulli uscita | Tempo massimo raggiunto | Operazione automatica inibita per rulli 122M2 | Controllare inceppamenti |
| F1054-F1059 | Fine corsa di sicurezza pala (varie direzioni) | Fine corsa overtravel raggiunto | Operazione automatica inibita | Controllare posizioni, meccanica, fine corsa. In manuale, spostare nella direzione opposta |
| F1060 | Tempo limite salita tela intermedia | Tempo massimo salita nosebar raggiunto | Tela intermedia anomala | Controllare meccanica, alimentazione aria per cilindri, sensore magnetico |
| F1061 | Tempo limite discesa tela intermedia | Tempo massimo discesa nosebar raggiunto | Tela intermedia anomala | Come F1060 |

### 13.3 Allarmi Forno (F2001-F2164)

| Codice | Descrizione | Causa | Reazione | Rimedio |
|--------|-------------|-------|----------|---------|
| F2001 | Circuito EM Forno disattivato | E-stop premuto | Motori Forno inibiti (eccetto ricircolazione, bruciatori, camino) | Verificare tutti gli e-stop, reset |
| F2003-F2006 | E-Stop vari lati Forno premuti | Pulsanti premuti | Forno inibito (eccetto ricircolazione, bruciatori, camino) | Verificare, disinserire |
| F2011-F2014 | Guasti pulsanti E-Stop Forno | Malfunzionamento | Forno inibito | Controllare cablaggio, integrità pulsante |
| F2015-F2016 | Guasto circuito sicurezza EM Forno Ch1/Ch2 | Uscita sicurezza malfunzionante | Uscite in stato sicuro | Controllare potenziali, cablaggio, contattori |
| F2017 | Guasto feedback circuito EM Forno | Contattore non corrisponde | Contattori in stato sicuro | Ispezionare integrità contattore |
| F2021-F2031 | Guasti comunicazione PROFINET IO-Link Master Forno | Comunicazione persa | Vari componenti inibiti | Controllare cavo ethernet e alimentazione nodo |
| F2036-F2038 | Interruttori protezione Forno scattati | Sovracorrente/cortocircuito | Componenti non alimentati | Controlli standard protezione |
| F2041-F2043 | Connettori motori/attuatori Forno scollegati | Connettore staccato | Motore/attuatore inibito | Collegare i connettori |
| F2101 | Guasto bruciatore zona 1 (150EBR0) | Fault bruciatore | Bruciatore zona 1 spento | Controllare codice errore sull'unità, consultare manuale bruciatore |
| F2102 | Temperatura pericolosa bruciatore zona 1 (Jumo) | Camera combustione oltre limite | Bruciatore zona 1 spento | Ridurre setpoint, controllare termocoppia, controllare bruciatore |
| F2103 | Rotazione ventilatore ricircolazione zona 1 (114M2) | Motore gira ma ventilatore no | Bruciatore zona 1 spento | Controllare cinghia trapezioidale, sensore rotazione |
| F2104 | Sovratemperatura bruciatore zona 1 | Camera combustione oltre limite | Bruciatore zona 1 spento | Ridurre setpoint, controllare termocoppia |
| F2106 | Filtro ventilatore bruciatore zona 1 intasato | Filtri aria combustione intasati | Bruciatore zona 1 anomalo | Pulire filtri, controllare pressostato |
| F2107 | Guasto bruciatore zona 3 (160EBR0) | Fault bruciatore | Bruciatore zona 3 spento | Controllare codice errore, consultare manuale |
| F2108 | Temperatura pericolosa bruciatore zona 3 (Jumo) | Camera combustione oltre limite | Bruciatore zona 3 spento | Ridurre setpoint, controllare termocoppia |
| F2109 | Rotazione ventilatore ricircolazione zona 3 (116M2) | Motore gira ma ventilatore no | Bruciatore zona 3 spento | Controllare cinghia, sensore rotazione |
| F2110 | Sovratemperatura bruciatore zona 3 | Camera combustione oltre limite | Bruciatore zona 3 spento | Ridurre setpoint, controllare termocoppia |
| F2120 | Pressione tensionamento catene bassa | Sotto limite sicurezza | Catene pietre (100M1) ferme | Controllare pompa idraulica tensionamento |
| F2121 | Pompa tensionamento funziona troppo a lungo | Tempo eccessivo o attivazioni troppo frequenti | Pompa 130M1 inibita | Controllare pompa e sistema idraulico |
| F2122-F2123 | Elongazione catena rilevata (lato servizio/opposto) | Cilindro tensionamento a fine corsa | Catene anomale | Rimuovere maglie catena, controllare sensore |
| F2129 | Livello olio lubrificazione catene basso | Mancanza olio | Pompa lubrificazione 132M1 inibita | Riempire serbatoio olio, controllare sensore livello |
| F2130 | Pressione olio lubrificazione bassa | Pressione bassa con pompa in funzione | Lubrificazione anomala | Controllare pompa lubrificazione, sensore |
| F2131-F2136 | Sovratemperatura zone 1-6 | Temperatura camera cottura oltre memo SP | Serrande regolate automaticamente | Aumentare memo SP, ridurre setpoint combustione, caricare prodotto se forno vuoto |
| F2141 | Gruppo spazzole non in posizione di lavoro | Fine corsa non raggiunto | Spazzola e nastro pulizia inibiti | Controllare posizionamento, fine corsa |
| F2142 | Limite superiore spazzola pulizia raggiunto | Spazzola consumata | Spazzola 102M1 inibita | Ridurre posizione lavoro via HMI, sostituire spazzola |
| F2144 | Lubrificazione catene completata (informativo) | Ciclo completato | Pompa si ferma | Sollevare ruote lubrificazione dalle catene |

### 13.4 Allarmi Desenfornador (F3001-F3101)

| Codice | Descrizione | Causa | Reazione | Rimedio |
|--------|-------------|-------|----------|---------|
| F3001 | Circuito EM Desenfornador disattivato | E-stop, porte aperte | Tutti i motori Desenfornador inibiti | Verificare tutti gli e-stop e porte |
| F3002 | E-Stop porta lato PP1 Desenfornador | Pulsante premuto | Desenfornador inibito | Verificare, disinserire e-stop |
| F3003 | E-Stop porta lato L13 Desenfornador | Pulsante premuto | Desenfornador inibito | Verificare, disinserire |
| F3005-F3006 | Porte Desenfornador aperte | Porta aperta | Desenfornador inibito | Verificare, chiudere porta |
| F3036 | Interruttore alimentazione JB3 scattato | Sovracorrente | JB3 non alimentato, Desenfornador inibito | Controlli standard |
| F3041 | JB3 Desenfornador scollegato | Connettore staccato | Desenfornador inibito | Collegare connettori |
| F3044 | Reciprocator non in posizione di lavoro | Fine corsa non raggiunto | Motori corrispondenti inibiti | Controllare posizionamento, fine corsa |
| F3045 | Tela intermedia non in posizione | Fine corsa non raggiunto | Motore inibito | Controllare posizionamento |
| F3046 | Limite coppia reciprocator | Coppia massima raggiunta | Motore inibito | Controllare inceppamenti meccanici |
| F3047 | Limite coppia movimento su/giù reciprocator | Coppia massima raggiunta | Motore inibito | Controllare inceppamenti |
| F3054-F3057 | Fine corsa sicurezza reciprocator (varie direzioni) | Overtravel raggiunto | Operazione automatica inibita | Controllare posizioni, meccanica. In manuale spostare nella direzione opposta |
| F3101 | Guasto comunicazione hub digitale Desenfornador | IO-Link perso | Desenfornador inibito | Controllare cavo, integrità, porta IO-Link |

### 13.5 Allarmi Motori (Pattern Generico FMxxxx)

Tutti i motori hanno 4 tipi di allarmi parametrici:

| Pattern | Tipo | Causa | Rimedio |
|---------|------|-------|---------|
| FMxx0x - Disjuntor QM desarmado | Interruttore motore scattato | Sovracorrente o cortocircuito | Controllare consumo, cavi, dispositivi, corrente di protezione |
| FMxx0x - Falha PROFINET | Guasto comunicazione drive | PROFINET perso con il drive | Controllare cavo ethernet e alimentazione nodo |
| FMxx0x - Falha do Inversor | Guasto drive (inverter) | Errore nel drive motore | Controllare codice errore sul drive, consultare manuale drive |
| FMxx0x - Disconnector OFF | Sezionatore motore in OFF | Sezionatore in posizione OFF | Portare sezionatore in posizione ON |

---

## CAPITOLO 14 - FAQ OPERATIVE (DOMANDE FREQUENTI PANNELLO HMI)

### Come accedo alle ricette dal pannello HMI?
Dalla HOME page, premere il pulsante "Ricette" o "Recipes". Si apre la pagina con la lista delle ricette disponibili. Per modificare una ricetta serve il livello di accesso 3 (chiave Supervisore).

### Come resetto un allarme dal pannello?
1. Risolvere prima la causa dell'allarme (es. chiudere porta, disinserire e-stop). 2. Premere il pulsante RESET (blu) sulla HMI o sulla pulsantiera fisica. 3. Se l'allarme non si cancella, la causa non è risolta.

### Come capisco quale e-stop è premuto?
Dalla pagina Allarmi, il codice dell'allarme indica quale e-stop: F001 = pannello principale, F002 = HMI, F1002/F1003/F1004 = porte Enfornador, F2003-F2006 = lati Forno, F3002/F3003 = porte Desenfornador.

### Come cambio la temperatura di una zona del forno?
1. Accedere alla pagina Ricette. 2. Selezionare la ricetta attiva. 3. Modificare il valore della temperatura della zona desiderata (serve livello 3). 4. Salvare. Se la ricetta è attiva, il nuovo setpoint viene applicato immediatamente.

### Come so se il forno è pronto per la cottura?
Dalla pagina Forno, verificare che lo stato sia "Ready" (Pronto). Questo significa che tutte le 6 zone hanno raggiunto il setpoint della ricetta attiva. Se lo stato è "Heating", il forno sta ancora riscaldando.

### Come passo dalla modalità automatica alla manuale?
1. Premere STOP. 2. Spostare il selettore ciclo da AUT a MAN (sia sulla HMI che sulla pulsantiera fisica se presente). 3. In manuale ogni motore si comanda singolarmente.

### Come verifico lo stato di un motore specifico?
Dalla pagina della sezione (Enfornador, Forno, Desenfornador), ogni motore ha un indicatore colorato. Verde = funzionante, Grigio = fermo, Rosso = allarme. Toccare l'indicatore per dettagli.

### Come accedo alla zona macchina per manutenzione?
Seguire la procedura a 8 passi del Capitolo 11.4: selettore su 0, STOP, attendere arresto, pulsante accesso, conferma HMI, sblocco porta, entrare, al termine chiudere e reset.

### Come leggo le temperature attuali del forno?
Dalla pagina Forno, ogni zona mostra la temperatura attuale. Per una vista dettagliata con delta e setpoint, accedere alla sotto-pagina "Temperature Zone" dal menu pop-up.

### Come verifico il consumo elettrico?
Dalla HOME page, premere il pulsante "Consumo" per accedere alla pagina Consumo Elettrico con kW istantanei e kWh giornalieri.

### Cosa faccio se il bruciatore è in Fault?
Andare alla pagina Forno > Bruciatori. Leggere il codice errore del bruciatore. Provare un reset (max 2 tentativi). Se persiste, consultare il manuale del bruciatore Weishaupt per il codice specifico. Controllare elettrodo di accensione e ionizzazione.

### Come interpreto i colori degli stati motore?
Verde = motore in funzione normale. Grigio = motore fermo, nessun allarme. Rosso = motore in allarme (controllare codice). Giallo = stato intermedio o avvertenza.

### Come so che la pala dell'Enfornador funziona correttamente?
Dalla pagina Enfornador, la pala mostra la posizione encoder per i 3 assi (FWD/BWD, Belt, UP/DOWN). Se tutti gli indicatori sono verdi e la pala si muove nel ciclo automatico senza allarmi, funziona correttamente.
