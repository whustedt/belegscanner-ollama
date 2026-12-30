# Belegscanner

Lokaler PDF-Belegscanner für macOS: gescannte Rechnungen, Kassenbons und andere
Dokumente durchsuchbar machen und anhand ihres Inhalts automatisch sinnvoll
benennen. Das Projekt wurde für einen Mac mini M1 mit 16 GB gemeinsamem
Arbeitsspeicher konzipiert.

**OCRmyPDF + Tesseract + Ollama + Qwen 3 8B – ohne Cloud und ohne Homebrew.**

## Funktionen

- OCR-Textschicht für gescannte PDFs (Deutsch und Englisch).
- Parallele OCR mit konfigurierbarer Anzahl von Prozessen und Jobs.
- Lokale Textextraktion mit Qwen 3 8B über die Ollama-API.
- Dateinamen mit Belegdatum, Beschreibung, Aussteller und – falls eindeutig
  vorhanden – Gesamtbetrag. Beispiel: `20261228 iPad Pro Rechnung Apple Store 1500€.pdf`.
- Abgleich des vom KI-Modell ausgewählten Datums und Betrags mit dem OCR-Text.
- Unsichere Ergebnisse in `_Pruefen/`, statt ungeprüfte Angaben zu übernehmen.
- Originale bleiben unverändert; Dateien werden nicht überschrieben.
- SHA-256-Erkennung byteidentischer Dateien und Wiederaufnahme dank lokalem
  Verarbeitungsprotokoll.
- Kein Versand von OCR-Texten an Online-KI-Dienste durch dieses Skript.

## Voraussetzungen

- macOS auf Apple Silicon (M1 oder neuer); native ARM64-Installation empfohlen.
- Ausreichend freier Speicher für das Modell (Qwen 3 8B: ca. 5,2 GB Download)
  und die PDFs sowie temporäre OCR-Dateien.
- Ollama lokal gestartet.
- Miniforge/Conda mit Python, OCRmyPDF, Tesseract und Poppler.
- Eine PDF pro Beleg – dieser Scanner trennt nicht mehrere zusammen gescannte
  Belege und verarbeitet keine losen JPG-/PNG-Dateien.

## Installation

### 1. Ollama installieren

1. [Ollama für macOS herunterladen](https://ollama.com/download/mac).
2. Die App in den Programme-Ordner installieren und öffnen.
3. Eventuelle Einrichtungsdialoge zur Kommandozeilenintegration abschließen.

Ollama läuft unabhängig von der Conda-Umgebung. Prüfe im Terminal:

```bash
ollama --version
```

Wenn die Kommandozeile noch nicht verfügbar ist, öffne die Ollama-App und
schließe deren Einrichtung ab. Ein Cloud-Konto ist für die lokale Verarbeitung
nicht nötig.

### 2. Qwen 3 8B herunterladen

```bash
ollama pull qwen3:8b
ollama list
```

Optionaler Test:

```bash
ollama run qwen3:8b
```

Mit `/bye` beendest du die interaktive Sitzung. Für den Belegscanner musst du
`ollama run` **nicht** geöffnet lassen; die lokale Ollama-App bzw. der Server
muss aber laufen. Das Python-Programm lädt das Modell bei der ersten Anfrage.

Wenn du Ollama lediglich als CLI verwendest und noch kein Server läuft, starte
in einem separaten Terminal:

```bash
ollama serve
```

Der lokale API-Endpunkt lässt sich so testen:

```bash
curl http://127.0.0.1:11434/api/tags
```

### 3. Miniforge (Conda) installieren

Lade [Miniforge](https://github.com/conda-forge/miniforge/releases/latest)
für **macOS ARM64 (Apple Silicon)** herunter, beispielsweise den
`Miniforge3-MacOSX-arm64.pkg`-Installer. Homebrew wird nicht benötigt.

Beim Installieren die Option zur Shell-Initialisierung aktivieren. Wenn du sie
vergessen hast, kannst du Conda nachträglich einrichten:

```bash
~/miniforge3/bin/conda init zsh
exec zsh
```

Falls Miniforge stattdessen in `/opt/miniforge3` installiert wurde:

```bash
/opt/miniforge3/bin/conda init zsh
exec zsh
```

Bei einer abweichenden Installation den entsprechenden Installationspfad
verwenden. Optional die automatische Aktivierung der Basisumgebung deaktivieren:

```bash
conda config --set auto_activate_base false
```

### 4. Conda-Umgebung erstellen

Öffne das Terminal im Verzeichnis dieses Projekts. Darin liegt die Datei
`environment.yml`.

```bash
conda env create -f environment.yml
conda activate belege
```

Alternativ kannst du die benötigten Pakete direkt installieren:

```bash
conda create -n belege -c conda-forge python=3.12 ocrmypdf tesseract poppler pypdfium2
conda activate belege
```

Wenn die Umgebung `belege` bereits aus einer früheren Installation existiert
und funktioniert, kannst du sie weiterverwenden. Bei Bedarf aktualisieren:

```bash
conda env update -n belege -f environment.yml
```

Installation prüfen:

```bash
python --version
ocrmypdf --version
pdftotext -v
tesseract --list-langs
```

Für die Standardeinstellung müssen mindestens `deu` und `eng` vorhanden sein;
`osd` wird für die optionale Erkennung der Seitenausrichtung benötigt.

**Falls Sprachdateien fehlen:** Lade sie aus dem offiziellen
[Tesseract-tessdata_fast-Repository](https://github.com/tesseract-ocr/tessdata_fast)
herunter. Platziere die fehlenden `.traineddata`-Dateien im bestehenden
Tessdata-Verzeichnis, dessen Pfad bei `tesseract --list-langs` ausgegeben wird.
Die vorhandenen Konfigurationsdateien im Tessdata-Verzeichnis belassen.
Danach erneut prüfen.

Die Installation erfolgt mit Conda statt nur mit pip, weil einige
Abhängigkeiten native Programme sind. Das eigene Python-Skript benötigt
keine zusätzlichen Python-Bibliotheken außerhalb dieser Umgebung.

## Benutzung

### Schnellstart mit Doppelklick (macOS)

Öffne zuerst die Ollama-App und stelle sicher, dass `qwen3:8b` heruntergeladen ist.
Das Startskript aktiviert keine Shell-Umgebung dauerhaft, sondern startet das
Programm in der Conda-Umgebung `belege`.

Einmal im Terminal im Projektordner ausführbar machen (falls erforderlich):

```bash
chmod +x start.command
```

Dann entweder `start.command` im Finder doppelklicken oder aus dem Terminal starten:

```bash
./start.command
```

Es verwendet automatisch:

| Zweck | Standardpfad |
| --- | --- |
| Eingang | `~/Belege/Eingang` |
| Fertig | `~/Belege/Fertig` |
| Prüffälle | `~/Belege/Fertig/_Pruefen` |

Die Ordner werden beim Schnellstart bei Bedarf angelegt. Kopiere deine
gescannten PDFs vorher in den Eingangsordner. Falls du zuerst startest, um die
Ordner zu erstellen, lege danach die PDFs ab und starte erneut.

Alternativ mit anderen Ordnern:

```bash
./start.command "$HOME/Steuer/Scans" "$HOME/Steuer/Fertig"
```

Wenn der Finder das Startskript blockiert, nutze den Terminalaufruf. Falls
Conda an einem ungewöhnlichen Ort installiert wurde:

```bash
BELEGSCANNER_CONDA="/pfad/zu/miniforge3/bin/conda" ./start.command
```

Weitere optionale Umgebungsvariablen: `BELEGSCANNER_ENV` (Umgebungsname),
`BELEGSCANNER_INPUT` und `BELEGSCANNER_OUTPUT` (Standardordner).

### Direkter Aufruf mit Python

```bash
conda activate belege
mkdir -p ~/Belege/Eingang ~/Belege/Fertig

python belegscanner.py ~/Belege/Eingang ~/Belege/Fertig
```

Das Standardmodell ist **Qwen 3 8B**. Es erkennt insbesondere Gesamtbeträge
in der bisherigen praktischen Nutzung zuverlässiger als die 4B-Variante.
Alternativ kann ein anderes lokal vorhandenes Modell mit `--model` gewählt werden:

```bash
python belegscanner.py ~/Belege/Eingang ~/Belege/Fertig --model qwen3:4b
```

Eine einzelne PDF verarbeiten:

```bash
python belegscanner.py ~/Belege/Eingang/Scan001.pdf ~/Belege/Fertig
```

Unterordner einbeziehen:

```bash
./start.command --recursive
```

Verdrehte oder schief gescannte Seiten korrigieren (optional; Ergebnis
visuell überprüfen):

```bash
./start.command --rotate --deskew
```

Prüffälle mit dem aktuellen Modell erneut aus den unveränderten Originalen
verarbeiten:

```bash
./start.command --retry-review
```

Die alten Prüfkopien werden dabei nicht gelöscht. Erfolgreich verarbeitete
Belege bleiben übersprungen; falls eine Ergebnisdatei fehlt, wird ihr Eingang
beim nächsten Lauf erneut verarbeitet.

Alle Optionen:

```bash
python belegscanner.py --help
# oder ohne vorheriges conda activate:
./start.command --help
```

## Performance auf dem Mac mini M1 (16 GB)

Das Programm überlappt OCR (CPU) mit lokaler KI-Auswertung (Ollama / Apple
Silicon). Es verarbeitet jeweils eine Ollama-Anfrage, um die gemeinsame
Speicherlast zu begrenzen. Es werden nur begrenzt viele OCR-Aufträge
gleichzeitig vorbereitet.

| Parameter | Standard |
| --- | --- |
| OCR-Prozesse | 3 |
| Jobs pro OCR-Prozess | 2 |
| Tesseract-Sprachen | Deutsch + Englisch |
| Tesseract-Threadlimit | 1 je OCR-Aufruf |
| Modell | qwen3:8b |
| Gleichzeitige LLM-Anfragen | 1 |
| Kontextfenster | 8192 Tokens |
| Thinking-Modus | deaktiviert |
| Modell im Speicher halten | 10 Minuten |
| PDF-Ausgabe | PDF, Optimierung 1 |

Bei Speicherdruck oder wenn dein Mac gleichzeitig andere Aufgaben erledigt,
reduziere die OCR-Parallelität:

```bash
./start.command --workers 2 --ocr-jobs 2
```

Für viele einseitige Belege können mehr parallele Prozesse mit je einem Job
eine Alternative sein:

```bash
./start.command --workers 4 --ocr-jobs 1
```

Die Einstellungen sind Ausgangswerte, kein auf dem M1 gemessener Benchmark.
Teste mit 10–20 repräsentativen Belegen und beobachte in der Aktivitätsanzeige
die Speicherauslastung.

## Was passiert mit meinen Dateien?

```text
~/Belege/
├── Eingang/                       # Originale (unverändert)
│   ├── Scan001.pdf
│   └── Scan002.pdf
└── Fertig/
    ├── 20261228 iPad Pro Rechnung Apple Store 1500€.pdf
    ├── _Pruefen/                  # Unsichere OCR-/KI-Ergebnisse
    └── _belegscanner.jsonl        # Lokales Verarbeitungsprotokoll
```

Ein vorhandener Dateiname wird durch Zusätze wie ` (2)` geschützt.
Bearbeitete Dateien werden anhand ihrer SHA-256-Prüfsumme im Protokoll
wiedererkannt. Lösche das Protokoll nicht, wenn du den Lauf fortsetzen möchtest.
Bei OCR-Fehlern bleibt das Original erhalten; die Fehlermeldung steht im
Protokoll. Erfolgreich verarbeitetes PDF und Prüffälle werden in getrennten
Ordnern abgelegt. Das Ausgabeziel muss ein separates Verzeichnis sein, dessen
Dateisystem Hardlinks unterstützt (z. B. das interne APFS-Laufwerk).

Die Validierung prüft unter anderem Datums- und Betragsangaben gegen den
erkannten Text, garantiert aber nicht, dass die KI bei mehreren Zahlen oder
Datumsangaben immer die fachlich richtige ausgewählt hat. Lange Texte werden
für die KI auf Anfang und Ende begrenzt. Bereits vorhandene Textschichten
werden bei der OCR übersprungen. Unsichere oder falsch benannte Dokumente
müssen manuell geprüft werden; der Scanner ersetzt keine Belegkontrolle.

## Datenschutz und GitHub

Die OCR und die Modellanfragen des Skripts bleiben lokal. Das Modell wird
einmalig über Ollama heruntergeladen und die Conda-Pakete werden für die
Installation aus dem Internet geladen. Das Skript nutzt den lokalen Ollama-
Endpunkt und keine Cloud-Modelle.

**Keine echten Belege, Screenshots oder Protokolle veröffentlichen!**
Die Standardordner liegen bewusst außerhalb des Git-Repositories.
Die mitgelieferte `.gitignore` schützt u. a. PDFs, Bilder, Belegordner und
JSONL-Protokolle, ist aber keine Garantie gegen versehentliche Veröffentlichung
(z. B. bereits zuvor versionierte Dateien).

### Eigenes GitHub-Repository anlegen

Lege auf GitHub ein neues leeres Repository an. Wähle zunächst privat,
wenn du dir über Inhalte oder Freigabe nicht sicher bist. Entpacke die
Projektdateien und öffne das Terminal in diesem Projektordner:

```bash
git init
git add README.md belegscanner.py start.command environment.yml .gitignore tests/
git status
git diff --cached --stat
git commit -m "Initialer Belegscanner mit Qwen 3 8B"
git branch -M main
```

Verbinde nun das eigene (leere) Repo – ersetze BENUTZERNAME und REPOSITORY:

```bash
git remote add origin https://github.com/BENUTZERNAME/REPOSITORY.git
git push -u origin main
```

Bei einem öffentlichen Repository kannst du bewusst eine passende
Open-Source-Lizenz festlegen. Diese Vorlage enthält noch keine vom Nutzer
ausgewählte Lizenz.

## Tests

```bash
conda activate belege
python -m unittest discover -s tests -v
```

Die enthaltenen Unit-Tests benutzen synthetische Daten und brauchen weder echte
Belege noch ein laufendes Sprachmodell.
Ein vollständiger End-to-End-Test mit einem lokal laufenden Qwen 3 8B und
eigenen repräsentativen Belegen ist zusätzlich empfohlen.

## Links

- [Ollama für macOS](https://ollama.com/download/mac)
- [Qwen 3 8B in der Ollama-Modellbibliothek](https://ollama.com/library/qwen3:8b)
- [Miniforge](https://github.com/conda-forge/miniforge)
- [OCRmyPDF-Dokumentation](https://ocrmypdf.readthedocs.io/)
- [Tesseract Sprachdateien](https://github.com/tesseract-ocr/tessdata_fast)
