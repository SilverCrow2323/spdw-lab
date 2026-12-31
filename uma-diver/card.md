# UMAO! 1.0

It was called UMA Diver: it installs over it.

Shows the games and apps that are on uma0: (Vita, homebrew, PSP and PS1), starts them and makes their bubbles in the LiveArea. ux0: stays mounted where it is.

**Homebrew starts from uma0:.** Since 0.5.1 encrypted Vita games do too.

By itself the Vita does not open an encrypted game that is on uma0: (80010016, that is C1-2758-2). With 0.3 it mounted it without errors and closed it right after. This time the game is not given uma0:, but a drive of the plugin (umo0:) that can only be read and takes every file from uma0:. The same principle starts encrypted games in app0stream, where the files come from a PC.

- Method A: everything from the drive of the plugin. It is the one at the beginning
- Method B: eboot.bin from the bubble on ux0:, the rest from the drive of the plugin
- START, "Encrypted games" changes it. It counts from the next time the game starts, without a restart
- If neither does: Triangle, Copy it all to ux0

If the plugin of an earlier version was on, restart the Vita before you try.

## How to use it

- Cross starts, Triangle opens the actions, START the menu, SELECT changes the view
- A Vita game needs its bubble: the app makes it, a few MB on ux0:. The game stays on uma0:
- PSP and PS1: they need Adrenaline, AdrBubbleBooter and the bubble of RetroFlow or Vita Launcher

## The plugin

- It is inside the app, here only the app is installed
- First try: START, "Turn the plugin on until restart". config.txt does not change, and a restart turns it off
- When a game has started from uma0: at least once: START, "Install the plugin for good". The app copies config.txt and adds a single line
- The app does not uninstall it. To take it off, turn its line off from AutoPlugin, or by hand: ur0:tai/umabridge.skprx below *KERNEL
- If the Vita does not start: hold L while turning it on

## Careful

- The app deletes no files
- Deleting a bubble from the LiveArea is done by the Vita, not by the app: it also deletes the saves on ux0:. What happens to the game on uma0: has never been tried, so keep a copy
- Homebrew that keeps its data in ux0:data looks for it there, not on uma0:
- rePatch does not replace the eboot.bin of a game linked to uma0:

## What to send

ur0:data/umadiver/log-2.txt

SPDW Factory. GPL-3.0

## Diary

- 1.0, 31/12/2026. First public version. The look of AutoPlugin, a menu on a whole page, four fonts and four sizes of the text, Method A and B for encrypted games, an opening with the horse that dances. The plugin is that of 0.5.1. Result: the new look is to be tried
- 0.5.1 beta, 31/12/2026. The drive of the plugin comes on also when ux0: and uma0: are of the same kind: names and sizes are read before, files are read outside the queue of the system. The second way is now eboot.bin from ux0:. Result: works, an encrypted game starts from uma0:
- 0.5 beta, 31/12/2026. Encrypted games: the plugin makes a drive that only reads, says it is the memory card and takes the files from uma0:, and there is a second way in reserve. The log says how many files the game has read and the last error. Tried on a PC with a pretend system. Result: does not work, but the drive was never used. PCSB01075 closes in the same second; the log says ux0 202, uma0 203: for the Vita they are almost the same, so the idea it came from was wrong, and a check against freezes kept the drive off just because of that
- 0.4.1 beta, 31/12/2026. The app is in English, the language is chosen in the START menu. Result: to be tried
- 0.4 beta, 31/12/2026. The look of SPDW, larger letters, new icon, a wide card with what the check says. The plugin is the same. Result: to be tried
- 0.3.4 beta, 30/12/2026. Check the game: the copy on uma0:, the bubble and the licence. A broken bubble can be written again. The plugin is that of 0.3.3. Result: homebrew starts from uma0:. Encrypted Vita games do not: bubble and licence are right, and the same game starts when its memory is mounted as ux0:. 31/12: with the plugin off the Vita refuses two different games in the same way (mount 80010016, that is C1-2758-2), so it is neither the copies nor the plugin
- 0.3.3 beta, 30/12/2026. The hooks on the check of programs are gone. eboot.bin comes from the bubble on ux0:, the files of the game from uma0:. Result: the Vita does not restart any more, but PCSB01075 gives C1-2758-2
- 0.3.2 beta, 30/12/2026. When the Vita checks where the program of a game comes from, the plugin answers with the bubble on ux0:. The log also has the reading of eboot.bin and the answer of the check. Result: does not work. The Vita restarts when a game is started
- 0.3.1 beta, 30/12/2026. Diagnosis page, a fuller log, the question whether the game really started. Result: does not work. PCSB01075 does not start: the Vita opens the saves and the game's folder on uma0:, without errors, and closes it in the same second
- 0.3 beta, 30/12/2026. The second time that a game is mounted it gets the drive of the first. Result: does not work. PCSB01075 started three times: twice it stayed at its first picture, then it closed with C1-2758-2. The log says that the folder on uma0: was the right one, so the cause was another
- 0.2.1 beta, 30/12/2026. A new name, UMAO!, and new pictures. Result: does not work. The bubbles are made, but the games stay at their first picture, without errors
- 0.2 beta, 30/12/2026. Bubbles are prepared in the only folder that the Vita takes them from. Result: making the bubbles works
- 0.1 beta, 30/12/2026. First version: list with icons, start, bubbles, plugin. Result: does not work. The Vita refuses the bubbles with 80AF5500
