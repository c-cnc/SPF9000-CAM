# Spannmittel

Selbstzentrierende Schraubstöcke von XinDian, Typen H67 und H90X, auf dem D52-Spannfutter der B-Achse.

Die CAD-Modelle gehören dem Hersteller und liegen deshalb **nicht** in diesem Repo.

## 1. Herunterladen

Auf der Produktseite unter „Documentation“ das 3D-Modell laden:

- [H67](https://xindianprecise.com/products/h67-self-centering-vise)
- [H90X](https://xindianprecise.com/products/h90x-self-centering-vise)

## 2. Einbauen lassen (Agent mit Fusion-Anbindung)

Fusion öffnen, Pfad der geladenen Datei einsetzen und das einem Agenten mit Fusion-Zugriff (MCP) geben:

```
Importiere <Pfad zur STEP-Datei> in ein NEUES Fusion-Dokument. Ändere keine anderen Dokumente.
Es ist ein selbstzentrierender Schraubstock für die 4. Achse der SPF9000.

- Nullpunkt: Drehachse B an der D52-Spannfläche.
- Achsen: Y+ zeigt zum Rundtisch (das Teil liegt bei Y minus), Z+ nach oben, X+ nach rechts.
- Die Backenmitte liegt auf der Drehachse (X = 0, Z = 0), der Fuß auf der D52-Fläche.
- Beide Backen als Schiebegelenke, gemeinsam über einen Parameter "Backenweg" (Weg je Backe).
- Konfigurationen: "feste Backen" und "Basis für Softjaws" (nur Grundkörper und Backenträger).

Zeig mir vor jedem Schritt, was du tust. Fehlt ein Maß oder ist die Lage unklar: fragen, nicht schätzen.
Zum Schluss: Abstand zwischen den Backen messen und nennen.
```

Zum Vergleich: mit festen Backen hat der H67 32 mm, der H90X 33 mm Abstand.

Das Dokument dann im Teil einfügen und im Setup als Spannmittel wählen. Die Anleitung ist noch nicht durchgespielt.
