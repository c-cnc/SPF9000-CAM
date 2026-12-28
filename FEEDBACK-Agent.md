# Feedback nach dem ersten CAM-Durchlauf mit einem Agenten

Stand 2026-12-28. Teil: runde Adapterplatte aus ST52, beidseitig gefräst, mit Passungen, Bohrbild und M10. Hier steht, was **nicht im Repo stand** und erst herausgefunden werden musste.

## Die fünf wichtigsten Punkte

1. Die Werkzeugbibliothek hier entspricht nicht der Fusion-Cloud-Bibliothek „SPF9000 Werkzeuge“, mit der gearbeitet wurde.
2. Eine Anleitung zur Fusion-Anbindung (MCP) fehlt.
3. Schnittwerte für Stahl sind lückenhaft, CAM-Vorlagen fehlen.
4. Die Spannmittel, die wirklich benutzt werden, sind nicht beschrieben.
5. Es fehlt eine Prüfroutine für Bahnen, die per Skript angelegt wurden.

## Von Anfang bis Ende

| Schritt | Selbst herausfinden musste ich | Vorschlag fürs Repo |
|---|---|---|
| Fusion ansprechen | Lokaler MCP-Server `http://127.0.0.1:27182/mcp`, Werkzeuge `fusion_mcp_execute` (Python, `def run(_context: str)`) und `fusion_mcp_read`. Ich habe mir dafür einen kleinen Client geschrieben. Lange Aufrufe laufen in Zeitüberschreitungen, das Skript läuft in Fusion weiter. | `docs/fusion-mcp.md` und das Client-Skript unter `tools/` |
| Teil finden | Modell und Zeichnung liegen in der Fusion-Cloud, nicht im Repo. | In `CLAUDE.md`: Projekt, Ordner, Name der Fertigungsdatei, Original nie ändern |
| Teil bewerten | Zeichnung und bestelltes Rohteil passten nicht zusammen (Werkstoff, Maß). Eine Toleranzangabe „in einer Aufspannung“ ging geometrisch nicht. | Checkliste: Zeichnung gegen Bestellung und Aufspannbarkeit prüfen |
| Werkzeuge wählen | Die JSON-Dateien hier haben meist keinen Halter, andere T-Nummern und Namen. In der Cloud-Bibliothek tragen die Voreinstellungen eine Herkunft (praxis, gefahren, rechnung, annahme). | Cloud-Bibliothek samt Haltern und Herkunft hierher exportieren |
| Schnittwerte | Für Stahl fehlen Werte für HSS-Bohrer, Bohrfräsen, Gewindefräser M10 und 6er Fasenfräser. Ein Bohrer Ø4,5 fehlt ganz. | Werte nach dem ersten Fahren eintragen. Regel ergänzen: Vorschläge nur auf Wunsch, im Operationsnamen `VORSCHLAG` |
| Vorlieben | Bei Stahl möglichst 6 mm (günstig, viele da). Fasen mit dem 6er 90° 3-Schneider, der 90° APXT lässt sich noch schlecht einmessen. | Abschnitt „Werkzeugwahl“ in `werkzeuge/README.md` |
| Spannen | Vorhanden: NCG Gripos, RP80, Paletten mit M8 und Pratzen. Softjaws aus Flachstahl 40×10 hochkant. Rundes Rohteil in der ersten Aufspannung: lieber zwei Flats als Softjaws. | `spannmittel/README.md` um diese Mittel mit Maßen und Fusion-Modell ergänzen |
| Setups | Gedrehter Nullpunkt ging nur mit `axesZX`. Modell, Rohteil und Spannmittel können leer oder nur halb gewählt sein (nur eine Backe). | Vorlage mit fertigen Setups, Auswahl nach jeder Änderung auslesen |
| 2D-Konturen | Ketten liefen mehrfach auf der falschen Seite, ohne Warnung. Eine gewählte Kante zog die ganze Schleife mit. 2D-Ringtaschen räumten in Zapfen hinein. | Schruppen als 3D-Adaptiv, jede 2D-Bahn prüfen |
| Gewindefräsen | Die modellierte Fläche ist das Kernloch, ohne `pitchDiameterOffset` bewegt sich der Fräser fast nicht. Einzahnig: `doMultipleThreads` aus. Kontrolle: Enddurchmesser = 2 × Bahnradius + Fräser-Ø. | In die Fusion-Anleitung |
| Bahnen prüfen | Bildschirmfotos verdecken viel. Zuverlässig: mit `dump.cps` in einen Temp-Ordner ausgeben und Koordinaten auswerten. | `tools/bahnen_pruefen.py`: Seite, Tiefe, Abstand zu Backen |
| Stabilität | Fusion ist einmal beim Löschen und Neuanlegen von Körpern per Skript abgestürzt. | Vor Umbauten speichern, in kleinen Schritten arbeiten |
| Übergabe | `uebergabe.md` verlangt `.f3z`, der API-Export ergab `.f3d`. Schnittwerte und ihre Herkunft haben keine Zeile. | Zettel um Werte, Herkunft und eine Zeile je Aufspannung erweitern. Export klären |

## Noch offen aus diesem Durchlauf

- Keine Abtrag- und Kollisionssimulation.
- Die Backen sind nur Klötze, Halter sind nicht nachgemessen.
- Das Archiv ist eine `.f3d`. Ob das eingefügte Teil darin vollständig ist, ist nicht geprüft.
