# RText Scan 1.1

Takes a photo of a printed text and turns it into text, on the console, without internet. And it shares the clipboard and the screenshots with a PC.

Never tried on a real Vita: only on a PC and in an emulator.

## How to use it

- Scan text: frame a few lines, Cross takes the photo. Then Cross saves, Square copies, Circle discards
- SELECT in the camera: the PC reads the photo instead of the Vita
- Read a picture: the text of a screenshot already on the card
- Settings: English, Italian, French, German, Spanish

## Always on

- The plugin RText Link, for QuickMenuReborn by Ibrahim778. Always on, Install, then restart the Vita
- Hold PS and tick RText Link: the clipboard is shared with the PC, also while you play
- Second tick: every screenshot (PS+START) goes to the PC, where you draw a box around the text
- Excluded apps: while one of them is open the plugin sleeps
- It also works alone: the Quick Menu shows a code to write on the PC

## On the PC

- github.com/SilverCrow2323/spdw-lab, folder rtext-scan/pc: .deb, AppImage, Windows setup, Python script
- PC and Vita on the same network. The code is written once

## To paste

- PasteUnlock by GrapheneCt, it is in AutoPlugin. Hold a finger on the text field, let go, Paste

## Careful

- The camera is 640x480 without autofocus: a few big lines, not a page. Handwriting is not read
- What went back and forth stays readable in ux0:data/RTextScan/history.txt, passwords that you copy too
- If the plugin stops the Vita at the start, it stays off the next time. Or hold L while it starts and delete rtext_link.suprx from the QuickMenuReborn folder

SPDW Factory. GPL-3.0, source in rtext-scan/RTextScan-source.zip

## Diary

- 1.1, 30/12/2026. The plugin for the Quick Menu, screenshots and photos read by the PC, excluded apps, history, five languages, packages for the PC. Result: to be tried
- 1.0, 30/12/2026. First version: camera, saved texts, clipboard with the PC while the app is open. Result: not written down
