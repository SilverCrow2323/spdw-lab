# Tai Zeppelin 3.0

The recovery that opens before the plugins. Now it finds the problem, says why it happened and repairs it.

## What changes

- A menu with sections: Start, Diagnosis, Plugins, config.txt and boot_config.txt, Files, Memory and SD, Options
- For every problem: what is wrong, why, what the repair does
- It knows what AutoPlugin knows: names, descriptions, conflicts with their reason, order, plugins needed, firmware
- It opens by itself also after a still screen, or when there are new errors
- It repairs by itself when nobody answers. A plugin goes off in config.txt only if it has stopped two starts
- The order of the plugins can be changed: Triangle on a plugin, Move
- config.txt with Square, boot_config.txt with Triangle, edited line by line
- Back to the config that started well, and undo the last change
- Find the plugin that gives trouble: half of the plugins at every start

## How to try it

1. Copy ur0:tai/config.txt and boot_config.txt to a PC
2. Install it from here and restart holding Square
3. First only look: every row is explained on the right
4. Then a small change: move a plugin, save, restart

## Watch out

- It works in the kernel, before everything else. If the Vita does not start: turn it on holding L, then put back the previous version from AutoPlugin
- In boot_config.txt the lines of the system are locked. A wrong plugin there stops the Vita before this menu
- henkaku and the driver of the memories are never turned off by an automatic repair
- Every change leaves a copy in ur0:tai/zeppelin: config.bak, boot_config.bak
- The descriptions that come with this test are in Italian: AutoPlugin will write them in your language from its next version

## What to send

A photo of the first page, and from ur0:tai/zeppelin: boot.1.txt and repairs.txt

SPDW Factory. MIT

## Diary

- 3.0 test 1, 31/12/2026. Menu with sections, diagnosis with the reason, repairs, order, editor, copies, search for the plugin. Tried only on a PC. Result: to be tried
- 2.0.1, 28/12/2026. File manager, memories over USB, check of the SD, report of every start, conflicts. Result: the menu opens at start and works
