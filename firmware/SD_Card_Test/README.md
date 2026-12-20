# RP2040 microSD card test

## Wiring

Disconnect USB while wiring. Orient the clone with USB-C at the top, as in the supplied pinout. Use the GPIO labels printed on the board.

| microSD breakout | RP2040 clone | Location in the pinout |
| --- | --- | --- |
| 3V3 | 3V3 | Right header, between GP23 and GP29 |
| CS | GP5 | Left header |
| MOSI | GP3 | Left header |
| CLK | GP2 | Left header |
| MISO | GP4 | Left header |
| GND | GND | Left header, between GP5 and GP6 |

Use short jumpers and power the breakout from the clone’s 3.3 V pin. Insert the Samsung EVO Plus 32 GB card before powering up. The standard filesystem for a 32 GB SDHC card is FAT32. [SD Association capacity and filesystem reference](https://www.sdcard.org/developers/sd-standard-overview/capacity-sd-sdhc-sdxc-sduc/)

## Build, flash, and test

Open this folder as a PlatformIO project or run these commands from it.

```sh
pio run
pio run -t upload
pio device monitor
```

For the first flash, you can also hold BOOT while plugging in USB, then copy `.pio/build/rp2040_clone/firmware.uf2` to the `RPI-RP2` drive. Open the monitor after the board reboots.

On Windows, if `arm-none-eabi-ar.exe` reports `Bad Image` for `libdep.a`, move that file out of the toolchain’s `lib/bfd-plugins` directory and rebuild. The archiver scans that directory for loadable plugins and can mistake the static archive for one. [GNU Binutils issue discussion](https://sourceware.org/pipermail/binutils/2025-May/141091.html)

With the USB serial monitor at 115200 baud, type `t`. The firmware mounts the card, creates `/PICO_SD.TMP`, verifies its contents after closing and reopening it, then removes it. A successful test prints `PASS`. Type `t` again to repeat. If power is interrupted during the test, check for a leftover `/PICO_SD.TMP` before running it again. The firmware uses exclusive creation to protect an existing file with that name.

If initialization fails, check the 3V3 and ground connections, the four SPI wires, and that the card is fully seated. If the card responds but its filesystem fails to mount, check it in a computer and back up any files before reformatting.
