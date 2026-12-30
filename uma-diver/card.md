# UMAO! 0.3 beta

It was called UMA Diver: it installs over it.

Shows the games and apps that are on uma0: (Vita, homebrew, PSP and PS1), starts them and makes their bubbles in the LiveArea. ux0: stays mounted where it is.

With 0.2 the bubbles were made, but the games stopped at their first picture: the Vita mounts a game twice, and the second time it got the empty copy on ux0. The plugin of 0.3 gives it the same drive both times. Still to be tried.

If the plugin of 0.2 was on, restart the Vita before you try.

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
