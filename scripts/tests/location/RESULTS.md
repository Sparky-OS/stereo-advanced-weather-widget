# Results

One line per row of rows.tsv. Coordinates are the last position the row saw (a widget row: the widget's saved latitude and longitude); a row with several lists them in order. Accuracy is what GeoClue or Qt Positioning reported, in metres. Times count from the start of the client (GeoClue rows) or from the moment the Plasma shell answered (widget rows; "widget +N s" is the widget's own clock from its start). Every location service was answered by a stand-in on the test machine that knows only public test places (Paris, Versailles, Canberra, London): the place names come from its stand-in for Nominatim, and no row shows where the machine is.

| Row | What | Source | Tier | Latitude, longitude | Accuracy (m) | Place shown | First position | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B1a | static file, Paris, accuracy 10 m | Static location | - | 48.86560, 2.32120 | 10 | - | 0.0 s | pass (0 m from the known place) |
| B1b | static file, Paris, accuracy 25000 m | Static location | - | 48.86560, 2.32120 | 25000 | - | 0.1 s | pass (0 m from the known place) |
| B1c | static file, Canberra, accuracy 10 m | Static location | - | -35.30810, 149.12450 | 10 | - | 0.0 s | pass (0 m from the known place) |
| B1d | static file, Canberra, accuracy 25000 m | Static location | - | -35.30810, 149.12450 | 25000 | - | 0.0 s | pass (0 m from the known place) |
| B1e | static file, Paris, accuracy 10 m, client asks city level | Static location | - | 48.85855, 2.32120 | 3010 | - | 0.0 s | pass (784 m from the known place) |
| B2a | NMEA socket, a fix at Versailles, HDOP 0.9 | GPS GGA+RMC | - | 48.80490, 2.12040 | 0 | - | 0.5 s | pass (0 m from the known place) |
| B2b | NMEA socket, a fix at Versailles, HDOP 7 | GPS GGA+RMC | - | 48.80490, 2.12040 | 50 | - | 0.5 s | pass (0 m from the known place) |
| B2c | NMEA socket, moving from Versailles to Paris | GPS GGA+RMC | - | 48.80490, 2.12040; 48.80491, 2.12042; …; 48.86511, 2.31957; 48.86560, 2.32120 | 0 | - | 0.5 s | pass (0 m from the known place) |
| B2d | NMEA socket, fix lost for 30 s, regained at Paris | GPS GGA+RMC | - | 48.80490, 2.12040; 48.86560, 2.32120 | 0 | - | 0.6 s | pass (0 m from the known place) |
| B2e | NMEA socket, 30 s of sentences with a bad checksum naming Canberra | GPS GGA+RMC | - | 48.80490, 2.12040; -35.30810, 149.12450; 48.80490, 2.12040 | 0 | - | 0.6 s | fail: gave -35.3081, 149.1245, 16939.1 km from the known place |
| B3a | network NMEA through Avahi (_nmea-0183._tcp), no TXT record | GPS GGA+RMC | - | 48.80490, 2.12040 | 0 | - | 0.5 s | pass (0 m from the known place) |
| B3b | network NMEA through Avahi, TXT accuracy=exact | GPS GGA+RMC | - | 48.80490, 2.12040 | 0 | - | 0.5 s | pass (0 m from the known place) |
| B4a | control: no source enabled | - | - | - | - | - | none (no LocationUpdated) | pass |
| B4b | control: GeoClue's IP source, answered by a stand-in (Paris, 25000 m) | GeoIP (ichnaea) | - | 48.85660, 2.35220 | 25000 | - | 0.2 s | pass (0 m from the known place) |
| B4c | IP stand-in first, then an NMEA fix at Versailles after 90 s | GeoIP (ichnaea), then GPS GGA+RMC | - | 48.85660, 2.35220; 48.80490, 2.12040 | 25000, 0 | - | 0.1 s | pass (0 m from the known place) |
| H1 | Qt Positioning's nmea plugin, nmea.source=socket://, a fix at Versailles | Qt plugin nmea, 15 positions | - | 48.80490, 2.12040 | None (not valid) | - | 1.1 s | pass (0 m from the known place) |
| H2 | Qt Positioning's nmea plugin, nmea.source=file:// (simulation) | Qt plugin nmea, 15 positions | - | 48.80490, 2.12040 | None (not valid) | - | 1.0 s | pass (0 m from the known place) |
| H3 | an unnamed PositionSource (the widget's tier 2): which plugin Qt picks, GeoClue at Paris, NMEA on TCP at Versailles | Qt plugin geoclue2, 2 positions | - | 48.86560, 2.32120 | 10 | - | 0.0 s | pass (0 m from the known place) |
| H4 | what a QML program reads from the geoclue2 plugin for an NMEA fix (horizontalAccuracy) | Qt plugin geoclue2, 15 positions | - | 48.80490, 2.12040 | 0 | - | 0.6 s | pass (0 m from the known place) |
| H5 | what a QML program reads from the geoclue2 plugin for an IP answer (horizontalAccuracy) | Qt plugin geoclue2, 1 position | - | 48.85660, 2.35220 | 25000 | - | 0.1 s | pass (0 m from the known place) |
| H6 | an unnamed PositionSource on a system without the geoclue2 plugin, NMEA on TCP: does it reach the nmea plugin? | Qt plugin (no name given) not valid | - | - | - | - | none | pass |
| H7 | the geoclue2 plugin made active and asked for one update at once, as the widget does: how many positions for one fix | Qt plugin geoclue2, 3 positions | - | 48.86560, 2.32120 | 10 | - | 0.0 s | pass (0 m from the known place) |
| C1-author | tier 1, the static file at Paris (10 m) | nominatim.openstreetmap.org 2 | 1 (GeoClue2) | 48.86560, 2.32120 | 10 | 'Paris, France' | 0.0 s (widget +1.7 s) | pass (0 m from the known place) |
| C1-fork | tier 1, the static file at Paris (10 m) | nominatim.openstreetmap.org 3 | 1 (GeoClue2) | 48.86560, 2.32120 | 10 | 'Paris, France' | 0.1 s (widget +1.8 s) | pass (0 m from the known place) |
| C2-author | tier 1, the static file at Canberra (10 m) | nominatim.openstreetmap.org 2 | 1 (GeoClue2) | -35.30810, 149.12450 | 10 | 'Canberra, Australia' | 0.1 s (widget +4.8 s) | pass (0 m from the known place) |
| C2-fork | tier 1, the static file at Canberra (10 m) | nominatim.openstreetmap.org 2 | 1 (GeoClue2) | -35.30810, 149.12450 | 10 | 'Canberra, Australia' | 0.0 s (widget +1.9 s) | pass (0 m from the known place) |
| C3-author | tier 1, NMEA through GeoClue's socket, a fix at Versailles | nominatim.openstreetmap.org 1 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | 'Versailles, France' | 0.7 s (widget +4.3 s) | pass (0 m from the known place) |
| C3-fork | tier 1, NMEA through GeoClue's socket, a fix at Versailles | nominatim.openstreetmap.org 1 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | 'Versailles, France' | 0.2 s (widget +2.7 s) | pass (0 m from the known place) |
| C4-author | tier 1, network NMEA through Avahi, a fix at Versailles | nominatim.openstreetmap.org 1 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | 'Versailles, France' | 0.2 s (widget +3.6 s) | pass (0 m from the known place) |
| C4-fork | tier 1, network NMEA through Avahi, a fix at Versailles | nominatim.openstreetmap.org 1 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | 'Versailles, France' | 0.2 s (widget +2.4 s) | pass (0 m from the known place) |
| C5-author | tier 1, GeoClue's IP source (stand-in: Paris, 25000 m) | api.beacondb.net 1, nominatim.openstreetmap.org 1 | 1 (GeoClue2) | 48.85660, 2.35220 | 25000 | 'Paris, France' | 0.0 s (widget +1.4 s) | pass (0 m from the known place) |
| C5-fork | tier 1, GeoClue's IP source (stand-in: Paris, 25000 m) | api.beacondb.net 1, nominatim.openstreetmap.org 1 | 1 (GeoClue2) | 48.85660, 2.35220 | 25000 | 'Paris, France' | 0.0 s (widget +1.6 s) | pass (0 m from the known place) |
| C6-author | GeoClue not installed (no D-Bus service): tiers 2 and 3, ipwho.is stand-in at Paris | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 0.0 s (widget +2.1 s) | pass (0 m from the known place) |
| C6-fork | GeoClue not installed (no D-Bus service): tiers 2 and 3, ipwho.is stand-in at Paris | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 0.0 s (widget +1.9 s) | pass (0 m from the known place) |
| C7-author | GeoClue refuses Plasma by configuration: tiers 2 and 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 0.0 s (widget +2.2 s) | pass (0 m from the known place) |
| C7-fork | GeoClue refuses Plasma by configuration: tiers 2 and 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 0.0 s (widget +2.1 s) | pass (0 m from the known place) |
| C8-author | no location agent in the session: tiers 2 and 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 15.0 s (widget +17.7 s) | pass (0 m from the known place) |
| C8-fork | no location agent in the session: tiers 2 and 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 15.0 s (widget +17.9 s) | pass (0 m from the known place) |
| C9-author | GeoClue with no source enabled: tiers 2 and 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 15.0 s (widget +17.3 s) | pass (0 m from the known place) |
| C9-fork | GeoClue with no source enabled: tiers 2 and 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 15.0 s (widget +17.1 s) | pass (0 m from the known place) |
| C10-author | a position that moves while the widget runs (Versailles, then to Paris from 150 s to 270 s) | nominatim.openstreetmap.org 2 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | 'Versailles, France' | 0.0 s (widget +1.9 s) | fail (16.2 km from the known place) |
| C10-fork | a position that moves while the widget runs (Versailles, then to Paris from 150 s to 270 s) | nominatim.openstreetmap.org 2 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | 'Versailles, France' | 0.0 s (widget +1.8 s) | fail (16.2 km from the known place) |
| C11-author | the author's question: IP stand-in first (Paris, 25000 m), an NMEA fix at Versailles from 90 s | api.beacondb.net 1, nominatim.openstreetmap.org 4 | 1 (GeoClue2) | 48.85660, 2.35220 | 25000 | 'Paris, France' | 0.0 s (widget +1.4 s) | fail (17.9 km from the known place) |
| C11-fork | the author's question: IP stand-in first (Paris, 25000 m), an NMEA fix at Versailles from 90 s | api.beacondb.net 1, nominatim.openstreetmap.org 4 | 1 (GeoClue2) | 48.85660, 2.35220 | 25000 | 'Paris, France' | 0.0 s (widget +1.4 s) | fail (17.9 km from the known place) |
| C12-author | no Qt geoclue2 plugin, NMEA on TCP: tier 2 cannot be given a source; tier 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 15.1 s (widget +17.5 s) | pass (0 m from the known place) |
| C12-fork | no Qt geoclue2 plugin, NMEA on TCP: tier 2 cannot be given a source; tier 3 | ipwho.is 1 | 3 (ipwho.is) | 48.85660, 2.35220 | - | 'Paris, Île-de-France, France' | 15.0 s (widget +17.2 s) | pass (0 m from the known place) |
| C13-author | tier 1 fix at Versailles, the reverse lookup refused (403, as Nominatim answered the live row) | nominatim.openstreetmap.org 3 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | '' | 0.4 s (widget +1.4 s) | fail: shows "No location set" with the position saved (0 m from the known place) |
| C13-fork | tier 1 fix at Versailles, the reverse lookup refused (403, as Nominatim answered the live row) | nominatim.openstreetmap.org 1 | 1 (GeoClue2) | 48.80490, 2.12040 | 0 | '' | 0.0 s (widget +1.8 s) | fail: shows "No location set" with the position saved (0 m from the known place) |
| C14-author | tier 1, the static file at Wellington, a place the lookup knows no name for ("Unable to geocode") | nominatim.openstreetmap.org 3 | 1 (GeoClue2) | -41.28650, 174.77620 | 10 | '' | 0.0 s (widget +1.4 s) | fail: shows "No location set" with the position saved (0 m from the known place) |
| C14-fork | tier 1, the static file at Wellington, a place the lookup knows no name for ("Unable to geocode") | nominatim.openstreetmap.org 3 | 1 (GeoClue2) | -41.28650, 174.77620 | 10 | '' | 0.0 s (widget +1.3 s) | fail: shows "No location set" with the position saved (0 m from the known place) |

## The fixes, red and green

The widget fixes are two patches against the author's 1.9.2 (in the fork as commits on its `order796` branch): one position per detection (rows C1, C3, C5 green, run with that patch alone) and a detected position counted as a place when its name lookup fails (rows C13, C14 green, run with both); the GeoClue fix is a patch against GeoClue 2.8.2, built from Debian's source package. Red rows are the rows above; green rows ran the same sources with the fixed builds.

| Row | Build | Lookups of the place name | Place saved | "No location set" shown | Result |
| --- | --- | --- | --- | --- | --- |
| C1-author-fixed-1 | author 1.9.2 + one-position patch | 1 | 48.8656, 2.3212 'Paris, France' | no | pass |
| C1-author-fixed-2 | author 1.9.2 + one-position patch | 1 | 48.8656, 2.3212 'Paris, France' | no | pass |
| C1-fork-fixed-1 | fork order796 (one-position commit) | 1 | 48.8656, 2.3212 'Paris, France' | no | pass |
| C1-fork-fixed-2 | fork order796 (one-position commit) | 1 | 48.8656, 2.3212 'Paris, France' | no | pass |
| C13-author-fixed-1 | author 1.9.2 + both patches | 1 | 48.8049, 2.1204 (no name) | no | pass |
| C13-fork-fixed-1 | fork order796 (both commits) | 1 | 48.8049, 2.1204 (no name) | no | pass |
| C14-author-fixed-1 | author 1.9.2 + both patches | 1 | -41.2865, 174.7762 (no name) | no | pass |
| C14-fork-fixed-1 | fork order796 (both commits) | 1 | -41.2865, 174.7762 (no name) | no | pass |
| C3-author-fixed-1 | author 1.9.2 + one-position patch | 1 | 48.8049, 2.1204 'Versailles, France' | no | pass |
| C3-author-fixed-2 | author 1.9.2 + one-position patch | 1 | 48.8049, 2.1204 'Versailles, France' | no | pass |
| C3-fork-fixed-1 | fork order796 (one-position commit) | 1 | 48.8049, 2.1204 'Versailles, France' | no | pass |
| C3-fork-fixed-2 | fork order796 (one-position commit) | 1 | 48.8049, 2.1204 'Versailles, France' | no | pass |
| C5-author-fixed-1 | author 1.9.2 + one-position patch | 1 | 48.8566, 2.3522 'Paris, France' | no | pass |
| C5-author-fixed-2 | author 1.9.2 + one-position patch | 1 | 48.8566, 2.3522 'Paris, France' | no | pass |
| C5-fork-fixed-1 | fork order796 (one-position commit) | 1 | 48.8566, 2.3522 'Paris, France' | no | pass |
| C5-fork-fixed-2 | fork order796 (one-position commit) | 1 | 48.8566, 2.3522 'Paris, France' | no | pass |
| B2a-geoclue-fixed | GeoClue 2.8.2 + checksum patch | 25 positions, 0 away from Versailles | 48.8049, 2.1204 | - | pass |
| B2e-geoclue-fixed | GeoClue 2.8.2 + checksum patch | 50 positions, 0 away from Versailles | 48.8049, 2.1204 | - | pass |

## The live row

One row asked Nominatim itself, by the widget's own client, through an allow-list proxy that let only `nominatim.openstreetmap.org` through, at most one request a second: the author's 1.9.2, an NMEA fix at Versailles.
Requests through the proxy: 1 to Nominatim, from the widget; the only other request was the rig's own check, before the row, that the proxy refuses ipwho.is.
Nominatim answered HTTP 403 with "Access denied. See https://operations.osmfoundation.org/policies/nominatim/"; the widget saved 48.8049, 2.1204 with no name and showed "No location set".
Whether the refusal was for the widget's User-Agent or for the test machine's address was not tested: one request was made, as the test's bound allows.
