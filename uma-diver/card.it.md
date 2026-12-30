# UMAO! 0.3 beta

Prima si chiamava UMA Diver: si installa sopra.

Mostra i giochi e le app che sono in uma0: (Vita, homebrew, PSP e PS1), li avvia e crea le loro bolle nella LiveArea. ux0: resta montato dov'è.

Con la 0.2 le bolle si creavano, ma i giochi restavano fermi alla prima immagine: la Vita monta il gioco due volte, e la seconda riceveva la copia vuota su ux0. Il plugin della 0.3 dà la stessa unità tutte e due le volte. Da provare.

Se avevi già acceso il plugin della 0.2, riavvia la Vita prima di provare.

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
