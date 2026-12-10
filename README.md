# Dell Activity Light

A small web page (and optional Windows app) that controls the **Activity light** on the lid of the
**Dell Chromebook 11 3180**, the light with seven colors that Dell made for classroom use.

> Tested on the **Dell Chromebook 11 3180**. Other Dell Chromebooks with an Activity light might work, but that is not confirmed. See [Other Dell models](#other-dell-models).

It works from any computer that runs Windows (or Chrome OS / Linux) with Chrome or Edge, because the
page talks to the light directly over USB HID using the browser's WebHID feature.

> Unofficial hobby project. It is not made by or affiliated with Dell. "Dell" and "Chromebook" belong to their owners.

## Features

- Seven solid colors and off, with keyboard shortcuts (`1`-`7`, `0` / `Esc`, `Space`)
- Classroom presets: raise hand (blue), answer question (red), discussion (yellow)
- Status light: busy, free, away, and a blinking "on air"
- Effects: disco, rainbow, slow fade, police, strobe, fire flicker
- Music mode that follows the bass (microphone or computer audio)
- Breathing fade (software dimming, experimental)
- Timer / Pomodoro, alarm, and Morse code
- Windows 7 "Aero" look with Bright, Dark or system mode, color presets and custom colors
- Remembers your settings and last color

Flashing patterns (police, strobe, disco) can bother people who are sensitive to flashing lights.

## Use it

**Easiest: open the page.** Serve or open `index.html` in Chrome or Edge 89 or newer
(WebHID needs a top-level page, so don't open it in a preview pane), click **Connect to light**,
and pick the device. If you host the folder on GitHub Pages it works over https too.

**Windows app (about 1.7 MB).** Build the small launcher below, or download a release.
It opens the page as its own app window in Chrome or Edge, so Chrome or Edge must be installed.

## Other Dell models

The page looks for the USB device `04d8:0b28` (the 3180's light). If your model's light has a different ID or different colors, open **Other Dell model (advanced)** in the page. There you can:

1. Type another vendor and product ID (in hex, like `04d8` and `0b28`), or tick *Show every USB device* and pick the light from the list.
2. Press **Connect to light**, then **Test the colors**. The light cycles red, green, blue, yellow, magenta, cyan, white, then off, and the status bar shows the color it is trying.

On Windows, you can find the ID in Device Manager under the device's Properties, Details, *Hardware Ids* (for example `VID_04D8&PID_0B28`).
If you get another model working (or find that the colors differ), please open an issue and say which model and what you saw.

## How it talks to the light

The light is a USB HID device, vendor ID `0x04D8`, product ID `0x0B28`. A command is a 64-byte report:

| Byte | Meaning |
|------|---------|
| 0 | `0x11` (report ID) |
| 1 | color: 1 red, 2 green, 3 blue, 4 yellow, 5 magenta, 6 cyan, 7 white, 8 off |
| 2 | checksum: `(21*b0*b0 + 19*b1 - 3*b3) mod 255` |
| 3 | a random byte |
| 4-63 | `0xFF` |

The command format comes from community reverse-engineering of the light, not from Dell documentation.
Dell's own guide to the LEDs: <https://www.dell.com/support/kbdoc/en-us/000139067>.

## Build the Windows launcher

Needs [Go](https://go.dev/) 1.21 or newer, plus Python 3 with Pillow (only to embed the icon).

```sh
cp index.html launcher/index.html
cd launcher
python3 mksyso.py ../assets/icon.png        # makes the icon resources (.syso files)
mkdir -p ../dist
GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags "-s -w -H windowsgui" -o ../dist/DellActivityLight.exe .
GOOS=windows GOARCH=386   CGO_ENABLED=0 go build -trimpath -ldflags "-s -w -H windowsgui" -o ../dist/DellActivityLight-32bit.exe .
```

The launcher embeds `index.html`, writes it to `%LOCALAPPDATA%\DellActivityLight`, and opens it with
`chrome.exe --app=...` (or `msedge.exe`). The program is unsigned, so Windows SmartScreen may warn the first time.

## Topics

`chromebook` `dell` `led` `webhid` `usb-hid` `windows` `golang` `aero` `pomodoro` `morse-code`

## Files

- `index.html` is the whole app (one file, no dependencies)
- `launcher/` is the tiny Windows launcher
- `assets/` holds the app icon and the three classroom icons (original drawings)
