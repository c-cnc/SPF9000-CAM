# Postprozessoren

Nur wer das Programm ausgibt, braucht das.

## Ohne 4. Achse

Autodesks Post `linuxcnc` aus der Post-Bibliothek, mit:

- **Safe Retracts = Clearance Height.** Nie G53: das fährt hier mit `G53 G0 Z0` nach **unten**.
- Glättung: **G64 with PQ**.

## Mit B-Achse: `linuxcnc-SPF9000-Milling-B.cps`

**An der Maschine noch nicht gefahren.**

- Nur mit der Maschine `maschine/SPF9000-B.mch`.
- Nullpunkt X und Z genau auf der Drehachse.
- Vorschubart „pro Minute“, TCP aus. `G93` rechnet der Post selbst.
- Vor jedem Schwenken fährt Z auf Maschinenkoordinate 180: Werkzeuglänge prüfen.
- Der Post teilt Sätze nicht nach.

## NC-Programm prüfen

```
pip install numpy
python tools/nc_pruefen.py teil.ngc --z 4
```

Liest nur. Zeigt je Operation Werkzeug, Toleranz (`G64`), Schnittwerte und Verfahrbereich. Kein Ersatz für die Simulation.
