# UMAO! 0.3.1 beta

Prima si chiamava UMA Diver: si installa sopra.

Mostra i giochi e le app che sono in uma0: (Vita, homebrew, PSP e PS1), li avvia e crea le loro bolle nella LiveArea. ux0: resta montato dov'è.

Un gioco Vita riceve i suoi file da uma0, il log lo conferma, ma può ancora fermarsi alla prima immagine o chiudersi con C1-2758-2. La 0.3.1 registra anche cosa succede dopo, e lo mostra in START, Diagnosi.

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
