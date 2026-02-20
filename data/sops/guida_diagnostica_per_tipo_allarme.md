# GUIDA DIAGNOSTICA PER TIPO DI ALLARME
# Macchina: BKR-G-L 4000x32
# Questo documento aiuta l'AI a capire COME approcciare ogni TIPO di allarme

## PRINCIPIO FONDAMENTALE

Ogni allarme e diverso. L'AI deve leggere il contesto dell'allarme dalla documentazione
e costruire dinamicamente la procedura diagnostica corretta. Non esiste una procedura
fissa applicabile a tutti gli allarmi.

## TIPI DI ALLARME E APPROCCIO DIAGNOSTICO

### TIPO 1: ALLARMI TORQUE / SOVRACCARICO MOTORE
Esempi: F3046, F3047, F3048, allarmi "Limite de Torque"
Componente: Motori (816M2, 820M2, 822M2, etc.)
Natura: Il motore ha incontrato resistenza meccanica superiore al limite

Approccio diagnostico:
- Verificare se il movimento era in corso quando si e fermato (meta ciclo? fine corsa?)
- Chiedere se c'erano rumori prima dell'arresto
- Testare movimento manuale nelle due direzioni
- Verificare guide, pattini, allineamento, ostruzioni
- Controllare accoppiamento motore-asse (giunto, cinghia)
- Verificare lubrificazione e cuscinetti

Domande chiave specifiche:
- "La macchina si e fermata a meta ciclo o a fine corsa?"
- "Hai sentito rumori anomali prima dello stop?"
- "In manuale, il movimento e fluido o incontra resistenza?"

### TIPO 2: ALLARMI TEMPERATURA / SOVRATEMPERATURA
Esempi: Allarmi zona forno, sovratemperatura camera, termocoppia
Componente: Termocoppie, resistenze, scambiatori
Natura: Temperatura fuori range (troppo alta o troppo bassa)

Approccio diagnostico:
- Leggere temperatura attuale sulla HMI (pagina Forno)
- Confrontare con setpoint della ricetta attiva
- Verificare se la lettura e plausibile o se il sensore potrebbe essere guasto
- NON aprire porte del forno se sovratemperatura
- Attendere raffreddamento se necessario
- Verificare stato bruciatori

Domande chiave specifiche:
- "Che temperatura leggi sulla HMI per questa zona?"
- "Qual e il setpoint della ricetta attiva?"
- "La temperatura sta salendo, scendendo, o e stabile?"

### TIPO 3: ALLARMI BRUCIATORE / COMBUSTIONE
Esempi: Mancata accensione, spegnimento imprevisto, errore fiamma
Componente: Bruciatori, valvole gas, elettrodi, ventilatori
Natura: Problema nel sistema di combustione

Approccio diagnostico:
- PRIMA DI TUTTO: verificare se c'e odore di gas (se si, aerare!)
- Verificare se alimentazione gas e aperta (valvola principale)
- Controllare quale bruciatore specifico e in allarme
- Tentare reset e riaccensione (max 2 tentativi)
- Se persiste: controllare elettrodo accensione e ionizzazione
- Verificare ventilazione camera di combustione

Domande chiave specifiche:
- "C'e odore di gas nella zona?"
- "La valvola gas principale e aperta?"
- "Quale bruciatore e in allarme? (numero o zona)"

### TIPO 4: ALLARMI EMERGENZA / E-STOP
Esempi: F001-520SBE1, F002-872SBE1
Componente: Pulsanti di emergenza, rele di sicurezza
Natura: Pulsante di emergenza premuto (intenzionale o accidentale)

Approccio diagnostico:
- Identificare QUALE pulsante e-stop e stato premuto (pannello principale? HMI? PL1? PL2?)
- Capire se e stato premuto intenzionalmente (c'era un pericolo?) o per errore
- Se intenzionale: risolvere prima la causa originale
- Se accidentale: verificare condizioni normali della macchina
- Ruotare il pulsante e-stop per disinserirlo
- Reset sulla HMI
- Test in manuale prima di tornare in automatico

Domande chiave specifiche:
- "Il pulsante e-stop e stato premuto intenzionalmente o per errore?"
- "Se intenzionale, cosa stava succedendo?"
- "Quale pulsante e-stop e attivo? (pannello principale, HMI, operatore)"

### TIPO 5: ALLARMI COMUNICAZIONE / BUS DI CAMPO
Esempi: Errore comunicazione inverter, perdita segnale, timeout
Componente: Inverter, PLC, cavi bus (Profinet, Profibus, EtherCAT)
Natura: Un dispositivo non risponde alla comunicazione

Approccio diagnostico:
- Identificare quale dispositivo ha perso la comunicazione
- Andare fisicamente all'inverter/dispositivo
- Leggere display e LED di stato
- Se display spento: verificare alimentazione
- Se display mostra errore: annotare codice
- Tentare ciclo di potenza (spegni/riaccendi)
- Se persiste: verificare cavo di comunicazione

Domande chiave specifiche:
- "Riesci a raggiungere l'inverter fisicamente?"
- "Il display dell'inverter e acceso? Cosa mostra?"
- "I LED di comunicazione (link/activity) sono accesi?"

### TIPO 6: ALLARMI POSIZIONE / TIMEOUT MOVIMENTO
Esempi: Timeout posizionamento, posizione non raggiunta, encoder error
Componente: Sensori di posizione, finecorsa, encoder, proximity
Natura: Un asse non ha raggiunto la posizione attesa nel tempo previsto

Approccio diagnostico:
- Verificare dove si e fermato l'asse (posizione attuale vs posizione attesa)
- Verificare se il movimento e partito o non si e mosso affatto
- Se si e mosso parzialmente: ostruzione o attrito eccessivo
- Se non si e mosso: problema elettrico o freno inserito
- Controllare sensori di posizione (proximity, finecorsa)
- Verificare se il sensore e sporco, disallineato, o danneggiato

Domande chiave specifiche:
- "L'asse si e mosso parzialmente o non si e mosso per niente?"
- "Riesci a vedere i sensori di posizione? Hanno il LED acceso?"
- "Il movimento funziona in manuale?"

### TIPO 7: ALLARMI PORTA / PROTEZIONI / SICUREZZA
Esempi: Porta aperta, barriera interrotta, protezione rimossa
Componente: Microinterruttori porta, barriere ottiche, interblocchi
Natura: Una protezione di sicurezza non e nella posizione corretta

Approccio diagnostico:
- Identificare quale porta o protezione e in allarme
- Verificare fisicamente se la porta e effettivamente aperta
- Se chiusa ma allarme attivo: microinterruttore guasto o disallineato
- Verificare che nessun oggetto interferisca con il sensore
- Controllare cablaggio del sensore

Domande chiave specifiche:
- "La porta segnalata e effettivamente aperta o chiusa?"
- "Vedi il sensore/microinterruttore sulla porta? E allineato?"
- "C'e qualcosa che interferisce con la chiusura?"

### TIPO 8: ALLARMI CATENA / NASTRO / TRASPORTO
Esempi: Rottura catena, slittamento nastro, velocita anomala
Componente: Catene, nastri trasportatori, motori trazione, tendicatena
Natura: Problema nel sistema di trasporto prodotto

Approccio diagnostico:
- Verificare visivamente la catena/nastro (rotta? allentata? fuori guida?)
- Controllare tensione (troppo lenta o troppo tesa)
- Verificare sistema di lubrificazione catena
- Controllare ruote dentate e pignoni
- Se slittamento: verificare stato della superficie di trazione

Domande chiave specifiche:
- "Riesci a vedere la catena/nastro? E integra?"
- "La tensione sembra corretta o e allentata?"
- "Il sistema di lubrificazione sta funzionando?"

## MAPPA ZONE MACCHINA PER CODICE ALLARME

Prefisso F00x: Emergenze generali (tutte le zone)
Prefisso F10xx: Enfornador - zona caricamento forno
Prefisso F20xx: Forno - zona cottura (temperatura, bruciatori, ventilazione)
Prefisso F30xx: Desenfornador - zona scarico forno
  F3044-F3057: Sottofamiglia posizionamento/meccanica desenfornador
Prefisso F50xx: Motori generali (sovraccarico, comunicazione, inverter)

## PROCEDURA DI ACCESSO MACCHINA (UNIVERSALE)

Quando l'operatore deve entrare fisicamente nella zona macchina:
1. Macchina in STOP
2. Premere Access Request (il pulsante lampeggia)
3. Attendere luce fissa (accesso sbloccato)
4. Aprire porta (stop sicurezza si attiva, e normale)
5. Verificare assenza movimenti
6. Dopo lavoro: chiudere porta, premere Access Reset
7. Test in MANUALE prima di tornare in AUTOMATICO
