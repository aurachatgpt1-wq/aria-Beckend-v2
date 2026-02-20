# MANUALE OPERATIVO: COME ESEGUIRE LE VERIFICHE DIAGNOSTICHE
# Macchina: BKR-G-L 4000x32
# Questo documento insegna all'AI COME tradurre i "Remedy" del manuale
# in azioni concrete e osservabili per l'operatore.

## VERIFICHE MECCANICHE

### Come controllare un motore con allarme di coppia (torque)
Un allarme di coppia significa che il motore sta assorbendo piu corrente del previsto.
Le cause principali sono: ostruzione meccanica, cuscinetto danneggiato, disallineamento,
cinghia troppo tesa, o carico eccessivo.

Procedura diagnostica dettagliata:
1. ISPEZIONE VISIVA (senza entrare in zona):
   - Guardare attraverso le protezioni se ci sono pezzi rotti, mattoni caduti, o ostruzioni visibili
   - Cercare accumuli di prodotto (pane, teglie) che bloccano il movimento
   - Verificare se ci sono parti meccaniche piegate o fuori posizione

2. TEST MANUALE (dopo Access Request + LOTO):
   - Sulla HMI, andare alla pagina comandi manuali della zona interessata
   - Provare il movimento manuale in una direzione: il motore si muove liberamente?
   - Provare il movimento manuale nella direzione opposta
   - Se NON si muove: ostruzione meccanica o cuscinetto bloccato
   - Se si muove MA con sforzo: cuscinetto danneggiato, lubrificazione, o disallineamento
   - Se si muove BENE: il problema potrebbe essere nei parametri inverter o nel carico durante il ciclo automatico

3. ASCOLTO:
   - Durante il test manuale, ascoltare rumori anomali
   - Stridio metallico = cuscinetto o sfregamento
   - Colpi ritmici = qualcosa di allentato nel meccanismo
   - Nessun rumore ma coppia alta = possibile problema inverter

4. LETTURA INVERTER:
   - Raggiungere l'armadio elettrico e trovare l'inverter del motore
   - Leggere il codice errore sul display dell'inverter
   - Codici comuni: OC (overcurrent), OL (overload), OH (overheat)
   - Se OH: l'inverter si sta surriscaldando, controllare ventilazione armadio
   - Se OC ripetuto senza carico meccanico: possibile problema cablaggio motore

### Come controllare un sistema a catena (stone chains, peg chains)
Le catene trasportano le pietre del forno o i perni di trascinamento.

Procedura diagnostica dettagliata:
1. TENSIONE:
   - Verificare il cilindro di tensionamento idraulico (indicatore di pressione)
   - Pressione troppo bassa = catena allentata, rischio di salto
   - Pressione troppo alta = catena bloccata o cuscinetto grippato
   - Controllare livello olio nel serbatoio idraulico

2. LUBRIFICAZIONE:
   - Verificare se il sistema di lubrificazione automatico e attivo (LED sulla pompa)
   - Controllare il livello dell'olio di lubrificazione
   - Verificare se l'olio arriva effettivamente alla catena (punti di lubrificazione visibili)

3. ISPEZIONE CATENA:
   - Cercare anelli deformati o rotti
   - Verificare usura delle guide di scorrimento
   - Controllare che le pietre non siano inclinate/incastrate

### Come controllare un movimento con allarme di posizione/timeout
Un allarme di timeout significa che un asse non ha raggiunto la posizione attesa nel tempo previsto.

Procedura diagnostica dettagliata:
1. POSIZIONE ATTUALE:
   - Sulla HMI, leggere la posizione attuale dell'asse
   - Confrontare con la posizione di destinazione
   - Se non si e mosso affatto: ostruzione totale o sensore di posizione guasto
   - Se si e mosso parzialmente: ostruzione parziale o finecorsa raggiunto

2. SENSORI DI POSIZIONE:
   - Verificare se i sensori di posizione (proximity, encoder, finecorsa) hanno il LED acceso
   - LED acceso = sensore rileva un target
   - LED spento quando dovrebbe essere acceso = sensore guasto o fuori posizione
   - Controllare il gap tra sensore e target (tipicamente 2-5mm per i proximity)

3. FINECORSA:
   - Verificare che i finecorsa meccanici non siano piegati o spostati
   - Controllare se l'asse li raggiunge fisicamente
   - Un finecorsa di sicurezza (overtravel) attivo blocca il movimento per protezione

## VERIFICHE ELETTRICHE

### Come controllare la comunicazione PROFINET
Un allarme di comunicazione significa che il PLC non riesce a comunicare con un nodo remoto.

Procedura diagnostica dettagliata:
1. DISPLAY NODO:
   - Raggiungere fisicamente il pannello remoto (JB1, JB2, JB3 ecc.)
   - Se il nodo ha LED di stato: BF (Bus Fault) lampeggia = errore comunicazione
   - LED SF (System Fault) = errore di configurazione
   - Nessun LED acceso = nodo non alimentato

2. CABLAGGIO:
   - Verificare il cavo Ethernet PROFINET (verde tipicamente)
   - Controllare che i connettori siano ben inseriti (click meccanico)
   - Cercare cavi schiacciati, tagli, o connettori ossidati
   - Se possibile, provare a riconnettere il cavo (scollegare e ricollegare il connettore)

3. ALIMENTAZIONE NODO:
   - Verificare che l'alimentazione 24V del nodo remoto sia presente
   - Controllare il fusibile o il disjuntor dell'alimentazione del pannello
   - Se il disjuntor e scattato: possibile cortocircuito nel pannello

### Come controllare un inverter
L'inverter controlla la velocita e la coppia del motore.

Procedura diagnostica dettagliata:
1. DISPLAY:
   - Acceso con valore numerico = funzionamento normale
   - Codice "E" o "F" + numero = errore (annotare il codice esatto)
   - Spento = nessuna alimentazione all'inverter
   - Trattino o tratto lampeggiante = standby

2. CODICI ERRORE COMUNI INVERTER:
   - OC1/OC2/OC3 = sovracorrente (controllare motore e cablaggio)
   - OL = sovraccarico (controllare carico meccanico)
   - OH = sovratemperatura (controllare ventilazione)
   - GF = guasto a terra (controllare isolamento cavi motore)
   - SC = cortocircuito (controllare cavi motore)
   - PF = perdita di fase (controllare alimentazione)

3. LED COMUNICAZIONE:
   - LED Link fisso + LED Activity lampeggiante = comunicazione OK
   - LED Link spento = cavo non connesso o guasto
   - LED Link lampeggiante veloce = tentativo di connessione

### Come controllare un interruttore/disjuntor scattato
Un disjuntor (QF, QM) scatta per sovracorrente o cortocircuito.

Procedura diagnostica dettagliata:
1. STATO:
   - Leva in posizione intermedia (ne su ne giu) = scattato per protezione
   - Prima di riarmare: capire PERCHE e scattato
   - NON riarmare ripetutamente (pericolo!)

2. DIAGNOSTICA:
   - Se scatta subito dopo il riarmo: cortocircuito nel circuito protetto
   - Se scatta dopo qualche secondo: sovraccarico del carico connesso
   - Se scatta saltuariamente: connessione allentata o carico intermittente

3. VERIFICA CARICO:
   - Se possibile, scollegare il carico e provare a riarmare
   - Se tiene senza carico: il problema e nel dispositivo a valle
   - Se scatta anche senza carico: il problema e nel cablaggio tra disjuntor e carico

## VERIFICHE SICUREZZA

### Come controllare un pulsante di emergenza (E-Stop)
Un allarme E-Stop puo essere un pulsante premuto intenzionalmente o un guasto.

Procedura diagnostica dettagliata:
1. IDENTIFICAZIONE:
   - L'allarme indica QUALE pulsante (numero F + codice componente, es. 520SBE1)
   - Localizzare fisicamente il pulsante nella macchina
   - Mappa pulsanti: pannello principale, HMI, porte enfornador/desenfornador, forno

2. VERIFICA:
   - Il fungo rosso e premuto (dentro) = rilasciarlo ruotando in senso orario
   - Il fungo e fuori (rilasciato) = possibile guasto al contatto o al cablaggio
   - Dopo il rilascio: l'allarme dovrebbe sparire dalla HMI

3. SE IL PULSANTE E RILASCIATO MA L'ALLARME PERSISTE:
   - Potrebbe essere un guasto al contatto NC del pulsante
   - Verificare il cablaggio fino al modulo di sicurezza
   - Sostituire il pulsante se il contatto e difettoso

### Come controllare una porta/interblocco di sicurezza
Un allarme di porta significa che una porta di accesso e aperta o che il sensore non rileva la chiusura.

Procedura diagnostica dettagliata:
1. STATO PORTA:
   - La porta e fisicamente aperta = chiuderla correttamente
   - La porta e chiusa ma l'allarme persiste = problema al sensore

2. SENSORE PORTA:
   - Tipicamente microinterruttore o sensore magnetico
   - Verificare l'allineamento tra porta e sensore
   - Gap tipico: meno di 5mm per sensori magnetici
   - LED sul sensore (se presente): acceso = porta rilevata come chiusa

3. INTERBLOCCO:
   - Alcune porte hanno interblocco elettromagnetico
   - Se la porta non si sblocca dopo Access Request: verificare l'alimentazione dell'interblocco
   - Se la porta si sblocca ma il sensore non rileva: il sensore e fuori allineamento

## VERIFICHE TERMICHE

### Come controllare un allarme di temperatura (forno)
Un allarme di sovratemperatura significa che la temperatura ha superato il limite impostato.

Procedura diagnostica dettagliata:
1. LETTURA HMI:
   - Sulla pagina Forno della HMI, leggere la temperatura attuale di ogni zona
   - Confrontare con il setpoint della ricetta attiva
   - Se la lettura e impossibilmente alta (es. 999C) = sensore guasto o scollegato
   - Se la lettura e plausibile ma alta = reale sovratemperatura

2. TERMOCOPPIA:
   - Della zona camera di combustione (safety thermocouple): protegge da sovratemperatura
   - Della zona camera di cottura (baking thermocouple): regola la cottura
   - Se una lettura e molto diversa dall'altra: una delle due e probabilmente guasta

3. AZIONI CORRETTIVE:
   - Ridurre il setpoint della ricetta per la zona interessata
   - Aprire le serrande (damper) della zona per raffreddare
   - Caricare il forno con prodotto (assorbe calore) se e vuoto
   - Se il bruciatore non si spegne: problema alla valvola gas o al controllore del bruciatore

### Come controllare un allarme del bruciatore
Un allarme del bruciatore puo indicare problemi di accensione, fiamma, ventilazione, o alimentazione gas.

Procedura diagnostica dettagliata:
1. SICUREZZA GAS (PRIMA DI TUTTO):
   - C'e odore di gas? Se SI: NON toccare nulla, aerare, allontanare persone
   - La valvola principale del gas e aperta?
   - La pressione del gas in entrata e nel range (leggere il manometro)

2. TIPO DI GUASTO BRUCIATORE:
   - Se il bruciatore non accende: controllare sequenza di accensione (trasformatore, elettrodo)
   - Se il bruciatore si spegne dopo accensione: fiamma instabile (pressione gas, ventilazione)
   - Se blocco bruciatore (lockout): resettare dal controllore locale dopo aver verificato

3. VENTILATORE RICIRCOLO:
   - Il ventilatore di ricircolo fumi caldi deve girare prima dell'accensione
   - Se F2103/F2110 (rotation control): la cinghia trapezoidale e integra?
   - Verificare il sensore di rotazione sul ventilatore

4. FILTRO VENTILATORE:
   - Se F2106/F2120 (filter blockage): i filtri dell'aria di combustione sono sporchi
   - Pulire o sostituire i filtri
   - Verificare il pressostato differenziale

## PROCEDURE OPERATIVE COMUNI

### Come usare i comandi manuali dalla HMI
1. Verificare che la macchina sia in modalita MANUALE (selettore sulla HMI)
2. Andare alla pagina della zona interessata (Enfornador, Forno, Desenfornador)
3. Selezionare il motore/asse da muovere
4. Utilizzare i pulsanti JOG (+/-) per muovere manualmente
5. Il movimento si ferma quando si rilascia il pulsante
6. ATTENZIONE: in manuale la sicurezza e comunque attiva (finecorsa, E-stop)

### Come resettare un allarme
1. PRIMA: assicurarsi che la causa dell'allarme sia stata risolta
2. Sulla HMI: andare alla pagina allarmi
3. Verificare che l'allarme non sia piu attivo (potrebbe essere solo memorizzato)
4. Premere il pulsante Reset sulla HMI
5. Se l'allarme ritorna: la causa non e stata risolta
6. MAI resettare ripetutamente senza investigare

### Come verificare il ripristino corretto
1. Dopo la riparazione, testare PRIMA in manuale:
   - Fare un ciclo manuale completo del movimento interessato
   - Verificare che non ci siano rumori anomali
   - Verificare che le posizioni vengano raggiunte correttamente
2. Solo dopo il test manuale positivo, passare in automatico:
   - Mettere la macchina in AUTO
   - Monitorare il primo ciclo automatico attentamente
   - Se l'allarme ritorna: tornare in manuale e investigare ulteriormente
