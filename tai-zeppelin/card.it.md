# Tai Zeppelin 3.0

Il recupero che si apre prima dei plugin. Ora trova il problema, dice perché è successo e lo corregge.

## Cosa cambia

- Menu diviso in sezioni: Avvio, Diagnosi, Plugin, config.txt e boot_config.txt, File, Memoria e SD, Opzioni
- Per ogni problema: cosa non va, perché, cosa fa la correzione
- Sa quello che sa AutoPlugin: nomi, descrizioni, conflitti con il motivo, ordine, plugin necessari, firmware
- Si apre da solo anche se la Vita è rimasta su uno schermo fermo o se ci sono errori nuovi
- Si corregge da solo quando nessuno risponde. Un plugin si spegne in config.txt solo se ha fermato due avvii
- L'ordine dei plugin si cambia: Triangolo su un plugin, Sposta
- config.txt con Quadrato, boot_config.txt con Triangolo, modificabili riga per riga
- Torna alla config partita bene, e annulla l'ultima modifica
- Trova il plugin che dà problemi: metà dei plugin a ogni avvio

## Come si prova

1. Copia sul PC ur0:tai/config.txt e boot_config.txt
2. Installa da qui e riavvia tenendo premuto Quadrato
3. Prima guarda e basta: ogni voce ha la sua spiegazione a destra
4. Poi una modifica piccola: sposta un plugin, salva, riavvia

## Attenzione

- Lavora nel kernel, prima di tutto il resto. Se la Vita non parte: accendila tenendo premuto L, poi rimetti la versione di prima da AutoPlugin
- In boot_config.txt le righe di sistema sono bloccate. Un plugin sbagliato lì ferma la Vita prima di questo menu
- henkaku e il driver delle memorie non vengono mai spenti da una correzione automatica
- Ogni scrittura lascia una copia in ur0:tai/zeppelin: config.bak, boot_config.bak
- L'ordine si cambia anche in AutoPlugin, ma dalla prossima versione

## Cosa mandare

Una foto della prima pagina, e da ur0:tai/zeppelin: boot.1.txt e repairs.txt

SPDW Factory. MIT

## Diario

- 3.0 test 1, 31/12/2026. Menu a sezioni, diagnosi con il perché, correzioni, ordine, editor, copie, caccia al plugin. Provato solo sul PC. Esito: da provare
- 2.0.1, 28/12/2026. File manager, memorie via USB, controllo della SD, rapporto di ogni avvio, conflitti. Esito: il menu si apre all'avvio e funziona
