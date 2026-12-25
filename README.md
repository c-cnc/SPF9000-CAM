# SPF9000-CAM

Alles, um am eigenen Rechner ein Teil für die Fräse SPF9000 (LinuxCNC) in Fusion vorzubereiten.

**Stand 2026-12-25: erstes Gerüst.** Die 4. Achse (B) ist an der Maschine noch nicht gefahren. Halter- und Spannmittelmaße sind nicht nachgemessen.

## Du bereitest vor, der Betreiber fährt

1. Maschine ansehen: [maschine/](maschine/README.md) (Verfahrwege, Drehzahlen).
2. Teil in Fusion konstruieren, Aufspannung und Bahnen anlegen: [vorlagen/](vorlagen/README.md).
3. Jedes Werkzeug mit Halter anlegen: [werkzeuge/](werkzeuge/README.md).
4. Simulieren, mit Kollisionsprüfung.
5. Abgeben nach [uebergabe.md](uebergabe.md). Ausgegeben (gepostet) und gefahren wird beim Betreiber.

Die kostenlose Fusion-Lizenz für Privatnutzer kann nach Autodesks Angaben keine Werkzeugwechsel, Eilgänge oder 4. Achse ausgeben. Zum Vorbereiten reicht sie.

## Mit einem KI-Agenten

Claude Code und andere lesen [CLAUDE.md](CLAUDE.md) bzw. [AGENTS.md](AGENTS.md).

## Was erzeugt wird

`werkzeuge/halter*`, `werkzeuge/bibliothek/`, `post/*.cps`, `maschine/*.mch`, `tools/` und `linuxcnc/` entstehen beim Betreiber aus seinen Quellen. Hier nicht von Hand ändern, Fehler bitte melden.

## Lizenz

Nicht kommerziell: auch keine Teile gegen Geld damit fräsen. Namensnennung Christian Sambol. Details und Ausnahmen in [LICENSE.md](LICENSE.md).
