# Location tests: GeoClue with a known position, and what the widget shows

These tests answer one question without GPS hardware: when GeoClue has a real position, does it hand it on accurately, and what does the widget do with it?
GeoClue is given known public places in the ways a receiver or a configuration gives them, and the widget runs in a real Plasma session on each.

## What a row does

- **GeoClue rows (B, H):** GeoClue 2 on a container's own system bus, every source off but the one under test, a small D-Bus client (and GeoClue's own `where-am-i`) recording each position with its accuracy.
  The sources: the static file `/etc/geolocation` (geoclue(5)), NMEA sentences through `[network-nmea] nmea-socket`, NMEA from the network source found through Avahi (`_nmea-0183._tcp`), and GeoClue's IP source answered by a stand-in.
  The H rows run a QML `PositionSource` against Qt Positioning's `geoclue2` and `nmea` plugins.
- **Widget rows (C):** a real `startplasma-wayland` login with the widget on the desktop and "Automatically detect location" on, once with the author's release and once with the edition's fork.
  Each row records which tier answered (the widget's own debug lines), the coordinates and place name it saved, how long it took, and a picture.
- **The NMEA feeder** writes GGA and RMC sentences with correct checksums once a second: a fixed place, a moving place, a fix lost and regained, sentences with a wrong checksum.
- **Privacy:** no row asks a real location service.
  ipwho.is, GeoClue's IP source and Nominatim are answered on the container's loopback by a stand-in that knows only the public test places (Paris, Versailles, Canberra, London); every container runs with `--network none`.

## Run

```sh
RIG=/path/to/sparky-stereo-os/skills/stereo-proof-rig/scripts \
IMAGE=the-rig-image AUTHOR_TREE=/path/to/advanced-weather-widget-at-a-release-tag \
OUT=./results scripts/tests/location/run-all.sh
```

`RIG` is the public rig of Sparky Stereo OS (`skills/stereo-proof-rig/scripts`, folders `weather-location` and `login-splash`); its `weather-location/README.md` says how the image is made and what each script does.
`ONLY='^B'` runs a subset; `CARD=none` runs without a graphics card (the widget rows then have no pictures).
The table is written to `OUT/RESULTS.md`: one line per row with the source, the tier, the coordinates, the accuracy, the place shown and pass or fail against the known place.

## The results of 2026-12-14

`RESULTS.md` beside this file is the table from Sparky Stereo OS's rig on 2026-12-14: Debian testing with the edition's published packages, GeoClue 2.8.2, Qt Positioning 6.11.2, Plasma 6.7.4, the author's 1.9.2 from its release tag and this fork's 1.9.0 package.
Its last two sections are the red and green rows of the fixes on this branch and the one row that asked Nominatim itself.

## Rows

`rows.tsv` holds one row per line: its id, kind, widget, the known place, the tolerance, what is expected and the variables the rig takes.
A widget row marked `both` runs twice, as `ID-author` and `ID-fork`.

## The hosted workflow

`.github/workflows/geoclue-rows.yml` runs the GeoClue rows that need no Plasma session (B and H) on a hosted runner, in a Debian testing container with GeoClue, Avahi and Qt Positioning from Debian.
It is not run by the edition yet.
