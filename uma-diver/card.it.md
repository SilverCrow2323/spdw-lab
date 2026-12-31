# UMAO! 1.0

Prima si chiamava UMA Diver: si installa sopra.

Mostra i giochi e le app che sono in uma0: (Vita, homebrew, PSP e PS1), li avvia e crea le loro bolle nella LiveArea. ux0: resta montato dov'è.

**Gli homebrew partono da uma0:.** Dalla 0.5.1 anche i giochi Vita cifrati.

Da sola la Vita non apre un gioco cifrato che sta su uma0: (80010016, cioè C1-2758-2). Con la 0.3 lo montava senza errori e lo chiudeva subito dopo. Questa volta il gioco non riceve uma0:, ma un'unità del plugin (umo0:) che si può solo leggere e prende ogni file da uma0:. Lo stesso principio fa partire giochi cifrati in app0stream, dove i file arrivano da un PC.

- Metodo A: tutto dall'unità del plugin. È quello di partenza
- Metodo B: eboot.bin dalla bolla su ux0:, il resto dall'unità del plugin
- Si cambia da START, "Giochi cifrati". Vale dal prossimo avvio del gioco, senza riavviare
- Se nessuno dei due va: Triangolo, Copia tutto su ux0

Se era acceso il plugin di una versione precedente, riavvia la Vita prima di provare.

## Come si usa

- X avvia, Triangolo apre le azioni, START il menu, SELECT cambia vista
- Un gioco Vita ha bisogno della sua bolla: la crea l'app, sono pochi MB su ux0:. Il gioco resta in uma0:
- PSP e PS1: servono Adrenaline, AdrBubbleBooter e la bolla di RetroFlow o Vita Launcher

## Il plugin

- È dentro l'app, qui si installa solo l'app
- Prima prova: START, "Accendi il plugin fino al riavvio". config.txt non cambia, e per spegnerlo basta riavviare
- Quando un gioco è partito da uma0: almeno una volta, START, "Installa il plugin in modo permanente". L'app fa una copia di config.txt e aggiunge una sola riga
- L'app non lo disinstalla. Per toglierlo spegni la sua riga da AutoPlugin, oppure a mano: ur0:tai/umabridge.skprx sotto *KERNEL
- Se la Vita non si avvia: tieni premuto L all'accensione

## Attenzione

- L'app non elimina nessun file
- Eliminare una bolla dalla LiveArea lo fa la Vita, non l'app: cancella anche i salvataggi su ux0:. Cosa succede al gioco in uma0: non è mai stato provato, quindi tieni una copia
- Gli homebrew che tengono i dati in ux0:data li cercano lì, non in uma0:
- rePatch non sostituisce l'eboot.bin di un gioco collegato a uma0:

## Cosa mandare

ur0:data/umadiver/log-2.txt

SPDW Factory. GPL-3.0

## Diario

- 1.0, 31/12/2026. Prima versione pubblica. Grafica come AutoPlugin, menu a pagina intera, quattro caratteri e quattro dimensioni del testo, Metodo A e B per i giochi cifrati, apertura con il cavallo che balla. Il plugin è quello della 0.5.1. Esito: grafica nuova da provare
- 0.5.1 beta, 31/12/2026. L'unità del plugin si accende anche quando ux0: e uma0: sono dello stesso tipo: nomi e dimensioni dei file letti prima, letture fuori dalla coda del sistema. Il secondo modo ora è eboot.bin da ux0:. Esito: funziona, un gioco cifrato parte da uma0:
- 0.5 beta, 31/12/2026. Giochi cifrati: il plugin crea un'unità in sola lettura che si presenta come la memory card e legge da uma0:, e c'è un secondo modo di riserva. Nel log quanti file ha letto il gioco e l'ultimo errore. Provata su PC con un finto sistema. Esito: non va, ma l'unità non è mai entrata in gioco. PCSB01075 si chiude nello stesso secondo; il log dice ux0 202, uma0 203: per la Vita sono quasi uguali, quindi l'idea di partenza era sbagliata, e un controllo contro i blocchi scartava l'unità proprio per quella somiglianza
- 0.4.1 beta, 31/12/2026. L'app è in inglese, la lingua si sceglie dal menu START. Esito: da provare
- 0.4 beta, 31/12/2026. Grafica SPDW, testo più grande, icona nuova, scheda larga con i dati del controllo già pronti. Il plugin è lo stesso. Esito: da provare
- 0.3.4 beta, 30/12/2026. Controlla il gioco: la copia su uma0:, la bolla e la licenza. Una bolla rovinata si può riscrivere. Il plugin è quello della 0.3.3. Esito: gli homebrew partono da uma0:. I giochi Vita cifrati no: la bolla e la licenza sono giuste, e lo stesso gioco parte quando la sua memoria è montata come ux0:. 31/12: con il plugin spento la Vita rifiuta due giochi diversi allo stesso modo (mount 80010016, cioè C1-2758-2), quindi non dipende dalle copie né dal plugin
- 0.3.3 beta, 30/12/2026. Tolti gli agganci al controllo dei programmi. eboot.bin arriva dalla bolla su ux0:, i file del gioco da uma0:. Esito: la Vita non si riavvia più, ma PCSB01075 dà C1-2758-2
- 0.3.2 beta, 30/12/2026. Quando la Vita controlla da dove arriva il programma del gioco, il plugin risponde con la bolla su ux0:. Nel log anche la lettura di eboot.bin e la risposta del controllo. Esito: non va. La Vita si riavvia quando parte un gioco
- 0.3.1 beta, 30/12/2026. Pagina Diagnosi, log più ricco, domanda se il gioco è partito davvero. Esito: non va. PCSB01075 non parte: la Vita apre i salvataggi e la cartella del gioco su uma0:, senza errori, e la richiude nello stesso secondo
- 0.3 beta, 30/12/2026. La seconda volta che il gioco viene montato riceve la stessa unità della prima. Esito: non va. Tre avvii di PCSB01075: i primi due fermi alla prima immagine, il terzo chiuso con C1-2758-2. Il log dice che la cartella di uma0: era quella giusta, quindi la causa era un'altra
- 0.2.1 beta, 30/12/2026. Nuovo nome, UMAO!, e nuova grafica. Esito: non va. Le bolle si creano, ma i giochi restano alla prima immagine, senza errori
- 0.2 beta, 30/12/2026. Le bolle si preparano nella sola cartella da cui la Vita le accetta. Esito: la creazione delle bolle va
- 0.1 beta, 30/12/2026. Prima versione: elenco con icone, avvio, bolle, plugin. Esito: non va. La Vita rifiuta le bolle con 80AF5500
