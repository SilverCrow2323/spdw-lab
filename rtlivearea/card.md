# RtLiveArea Shin 3.0 test 2

Hides the system apps you do not use from the LiveArea, without leaving gaps. It is a new program: it takes the place of the old RtLiveArea, if it is there.

## Where it is

Settings, first page: System Applications, right below Settings Deploy.

## How to use it

- Open an app of the list and turn on "Hide from the LiveArea"
- Go back and press "Apply and Restart": the choices are used at the next start
- A hidden app always opens from here, with "Open the Application"

## Mode

- Group and Hide: the other icons close the gaps, and pages left empty go away
- Hide in Place: the gap stays where the icon was

## Hide the Selected Applications

Off, every app comes back. Your choices are kept for the next time.

## Before you take the plugin off

Turn "Hide the Selected Applications" off and press "Apply and Restart". If you take it off first, the hidden apps stay hidden.

## If something goes wrong

- The first time, copy ur0:shell/db/app.db to a PC
- The order from before is in ur0:data/rtlivearea/before.db
- After three failed starts it puts the order from before back by itself
- Hold L while you turn the Vita on: no plugin is loaded
- Last resort: Recovery Menu, Rebuild database. It brings every icon back, but their order is lost

## What to send

ur0:data/rtlivearea/log.txt

Never tried on a real Vita. Plugin by SPDW Factory.
