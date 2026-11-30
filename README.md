# User Story → Testcase Generator

Dieses Programm schreibt automatisch Testfälle. Man gibt eine Userstory und ihre
Akzeptanzkriterien ein, und eine KI (GPT-5.6 Luna von OpenAI) erstellt daraus Testfälle.
Danach kann das Programm die Testfälle automatisch bewerten.

Es ist der Prototyp zur Bachelorarbeit „Entwicklung und Evaluierung eines LLM-basierten
Testfall-Generators unter Berücksichtigung von UI-Kontextinformationen“
(Universität Münster, 2026).

Jede Userstory kann auf zwei Arten generiert werden:

- **ohne UI-Kontext:** Die KI bekommt nur die Userstory.
- **mit UI-Kontext:** Die KI bekommt zusätzlich einen Plan der Oberfläche
  (`data/ui_context.json`). Daraus weiß sie, welche Seiten und Knöpfe es gibt und wie man
  dorthin kommt.

Sonst ist alles gleich, auch der Prompt.

---

## Online ausprobieren

Ohne Installation, direkt im Browser:

| App | Link |
|---|---|
| **Testcase Generator** | <https://testcase-generator-na.streamlit.app/> |
| **UMS** (Beispielanwendung) | <https://umstheapp.streamlit.app/> |

- Der **Testcase Generator** ist das Programm dieser Arbeit. Er ist mit einem Passwort
  geschützt. Das Passwort steht in der Bachelorarbeit auf Seite 60.
- **UMS** ist die fiktive Anwendung, für die die Testfälle geschrieben werden. Sie dient nur
  zur Veranschaulichung und wird in der Arbeit nicht bewertet.
- Wurde eine App länger nicht benutzt, schläft sie. Dann auf
  **„Yes, get this app back up!“** klicken und etwa eine Minute warten.

---

## 1. So benutzt man die App

Die Oberfläche ist auf Englisch. Nach dem Login sieht man oben den Generator. Darunter liegen
zwei eingeklappte Bereiche. Ein Klick auf den Titel klappt sie auf.

### Oben: der Generator (eine eigene Userstory)

1. **User Story ID** eintragen, z. B. `US-4`. Das ist optional, aber nötig, wenn eine Bewertung des Outputs durch das Tool gewünscht ist.
   Eine vollständige Bewertung des Outputs ist nur bei den Userstories aus der Arbeit möglich,
   weil nur für sie in `data/navigation_targets.json` festgelegt ist, welchen Weg und welche
   Zielstellen die Testfälle erreichen müssen. Bei anderen Userstories berechnet die App nur
   AC Coverage und Role Coverage. Für eigene Userstories eine ID ohne Zahl verwenden
   (z. B. `DEMO`), denn aus einer Zahl macht die App eine US-Nummer (aus `DEMO-1` wird `US-1`).
2. **User Story** eintragen.
3. **Acceptance Criteria** eintragen: **ein Kriterium pro Zeile**.
4. Auf **Export without UI context** oder **Export with UI context** klicken.
   Die Knöpfe sind grau, solange Userstory oder Kriterien fehlen.
5. Mit **Download PDF** die Testfälle als PDF herunterladen.
6. Optional: Mit **Evaluate current output** die Testfälle bewerten.
   Dafür braucht man eine ID. Die Navigations-Metriken gibt es nur für die 25 Userstories
   aus der Arbeit (`US-1` bis `US-25`).

#### Beispiel zum Ausprobieren

Diese kurze Userstory kann man direkt in die drei Felder kopieren. Sie stammt nicht aus der
Arbeit, passt aber zur Beispielanwendung UMS.

**User Story ID**

```
DEMO
```

**User Story**

```
As a Manager I want to search for a Team Meeting by its title so that I can find it quickly
```

**Acceptance Criteria** (ein Kriterium pro Zeile)

```
the TM dashboard has a search bar and a search button
after entering a title and clicking the search button, only Team Meetings with a matching title are shown
after clicking the reset button, all Team Meetings are shown again
```

Danach auf **Export with UI context** klicken und anschließend auf **Evaluate current output**.
Weil die Story nicht aus der Arbeit stammt, berechnet die App nur AC Coverage und
Role Coverage. Bei den beiden Navigations-Metriken erscheint ein Hinweis, dass es für diese ID
keine Navigationsziele gibt.

### Single User Story Export (eine Userstory aus der Datei)

Hier muss man nichts abtippen. Die App holt die Userstory aus `data/bulk_userstories.json`.

1. Nummer eintragen, z. B. `1` oder `US-1`.
2. Variante wählen: mit oder ohne UI-Kontext.
3. **Generate single export** klicken, danach **Download single export PDF**.
4. Optional: **Evaluate single export** zum Bewerten.

### Bulk Evaluation (das Experiment aus der Arbeit)

Damit laufen **alle** Userstories auf einmal durch, jeweils ohne und mit UI-Kontext.

> **Achtung, das kostet Geld.** Mit 25 Userstories und 5 Wiederholungen sind das
> 250 Generierungen und 2.410 Bewertungen (eine pro Kriterium). Die App zeigt vor dem Start,
> wie viele Aufrufe es höchstens werden.

1. Anzahl der Wiederholungen wählen (Standard: 5).
2. Optional eine eigene Userstory-Datei hochladen. Sonst nimmt die App
   `data/bulk_userstories.json`.
3. **Run / resume bulk evaluation** klicken.

Gut zu wissen:

- Der Lauf geht weiter, auch wenn die Seite geschlossen wird.
- Wird er abgebrochen, einfach noch einmal auf **Run / resume bulk evaluation** klicken.
  Er macht dort weiter, wo er war. Schon Bezahltes wird **nicht** noch einmal bezahlt.
- Am Ende erscheinen die Durchschnittswerte beider Varianten. Unter **Bulk Run Details**
  lässt sich jeder einzelne Durchlauf ansehen und als PDF herunterladen.
- Die Ergebnisse gibt es auch als CSV-Datei zum Download.

**Sicherung:** Der Zwischenstand liegt im Ordner `.bulk_checkpoints/`. Er sollte ab und zu
mit **Download checkpoint (current state)** heruntergeladen werden. Läuft die App auf einem
Server, kann dieser Ordner bei einem Neustart verloren gehen.

### Gespeicherte Ergebnisse ansehen (kostenlos)

Mit einer Checkpoint-Datei, z. B. `results/experiment_checkpoint.json` aus dem Experiment der Arbeit:

1. **Bulk Evaluation** aufklappen.
2. Datei bei **Upload existing bulk checkpoint / runs JSON** hochladen.
3. Einen der drei Knöpfe wählen:
   - **Show saved results (NO API CALLS):** Nur ansehen. Kostet nichts.
   - **Re-evaluate uploaded runs only (NO generation):** Neu bewerten, aber nicht neu
     generieren.
   - **Restore to continue the bulk run:** Datei zurück auf den Server legen und den Lauf
     danach fortsetzen.

---

## 2. Was die vier Zahlen bedeuten

| Metrik | Frage in einfachen Worten | Für welche Variante? |
|---|---|---|
| **AC Coverage** | Wird jedes Akzeptanzkriterium von mindestens einem Testfall getestet? Das entscheidet eine zweite KI (der „Judge“). | beide |
| **Role Coverage** | Gibt es für jede Rolle aus der Userstory (Director, Manager, Agent) einen Testfall, der sich mit ihr anmeldet? | beide |
| **Target Node Coverage** | Kommen die Testfälle an allen wichtigen Stellen der Oberfläche an, z. B. am „Create“-Knopf? | nur mit UI-Kontext |
| **Navigation Path Correctness** | Nimmt jeder Testfall den richtigen Weg zur Funktion, also die richtige Konsole und das richtige Modul? | nur mit UI-Kontext |

Alle Werte sind Prozente: 100 % heißt alles erfüllt.

Ohne UI-Kontext steht bei den zwei Navigations-Metriken **N/A**. Das ist richtig so, denn ohne
den Plan der Oberfläche gibt es nichts, womit man den Weg vergleichen könnte.

Die App zeigt außerdem einen **Overall Score** an. Er ist nur ein Durchschnitt und wird in der
Arbeit **nicht** verwendet. Man kann ihn zwischen den Varianten nicht vergleichen: Ohne
UI-Kontext mittelt er 2 Metriken, mit UI-Kontext 4.

---

## 3. Ergebnisse der Arbeit (Ordner `results/`)

Im Ordner `results/` liegen die Rohdaten des Experiments aus der Arbeit.

| Datei | Inhalt |
|---|---|
| `experiment_checkpoint.json` | Der vollständige Experiment-Lauf: alle 250 Generierungen (25 Userstories × 2 Varianten × 5 Wiederholungen) mit den unveränderten Antworten der KI und alle 2.410 Judge-Urteile mit Begründung. Daraus stammen die Ergebnisse in Kapitel 7 und Anhang D. |
| `human_review_ratings.csv` | Die 142 Urteile des menschlichen Prüfers aus der Nachbewertung (Kapitel 7.7), so wie er sie abgegeben hat. Er hat bewertet, ohne das Urteil des Judge zu kennen. |
| `human_review_comparison.csv` | Dieselben 142 Fälle mit Userstory, Variante, Durchlauf, Akzeptanzkriterium, Urteil und Begründung des Judge sowie dem Urteil des Prüfers nebeneinander. Daraus stammt Tabelle 6. |

**Ergebnisse ansehen, ohne etwas zu bezahlen:** `experiment_checkpoint.json` in der App unter
**Bulk Evaluation** hochladen und **Show saved results (NO API CALLS)** klicken (siehe
Abschnitt 1). Die App zeigt dann die Zahlen aus der Arbeit.

**Zur Nachbewertung:**

- Die Stichprobe umfasst alle 71 Urteile, in denen der Judge ein Kriterium als
  „nicht abgedeckt“ bewertet hat, und 71 zufällig ausgewählte „abgedeckt“-Urteile.
- Die Fälle sind mit `K001` bis `K142` nummeriert. Über diese Nummer gehören die beiden
  CSV-Dateien zusammen.
- In `human_review_ratings.csv` stehen die Urteile auf Englisch (`covered` / `not covered`),
  in `human_review_comparison.csv` auf Deutsch (`abgedeckt` / `nicht abgedeckt`).
- Der Prüfer hat einen Masterabschluss in Informatik und rund zwei Jahre Berufserfahrung im
  Software Testing. Seine Urteile wurden am 28.10.2026 exportiert.

---

## 4. Häufige Probleme

| Problem | Lösung |
|---|---|
| Login klappt nicht („Wrong password“) | Online: Das Passwort steht in der Bachelorarbeit auf Seite 60. Selbst gestartet: Das Passwort muss in `.streamlit/secrets.toml` stehen, nicht in der `.env` (siehe Abschnitt 7). |
| Fehler „OpenAI client not initialized“ | Der API-Key fehlt. `.env` prüfen (siehe Abschnitt 7). |
| Export-Knöpfe sind grau | Userstory **und** Akzeptanzkriterien ausfüllen. |
| **Evaluate current output** ist grau | Erst generieren und eine User Story ID eintragen. |
| **Run / resume bulk evaluation** ist grau | Der API-Key fehlt, oder die Userstory-Datei ist leer oder fehlerhaft. |
| Navigations-Metriken fehlen | Ohne UI-Kontext generiert, oder die ID gehört nicht zu `US-1` bis `US-25`. |
| Bulk-Ergebnisse nach einem Server-Neustart weg | Gesicherten Checkpoint hochladen und **Restore to continue the bulk run** klicken. |
| App zeigt „Zzzz“ oder schläft | Auf **„Yes, get this app back up!“** klicken und kurz warten. |
| Änderungen am Code erscheinen nicht | App mit Strg + C beenden und neu starten. |

---

## 5. Was liegt wo?

```
app.py                        Startet die App
data/
  bulk_userstories.json       Die 25 Userstories mit Akzeptanzkriterien
  ui_context.json             Plan der Oberfläche: Seiten, Knöpfe und wie sie zusammenhängen
  navigation_targets.json     Richtiger Weg und Zielstellen je Userstory
prompts/
  generator_system.txt        Anweisung an die KI, die Testfälle schreibt
  judge_system.txt            Anweisung an die KI, die bewertet (Judge)
assets/style.css              Aussehen der App
testcase_generator/
  config.py                   Einstellungen: Modelle, Pfade, Varianten
  generation.py               Testfälle generieren und die Antwort der KI lesen
  evaluation/                 Die vier Metriken
  experiment.py               Bulk-Lauf und Zusammenfassungen
  checkpoints.py              Zwischenstände speichern und laden
  bulk_jobs.py                Bulk-Lauf im Hintergrund
  pdf_report.py               PDF erstellen
  ui/                         Die Bereiche der Oberfläche
results/
  experiment_checkpoint.json  Experiment der Arbeit: alle Generierungen und Judge-Urteile
  human_review_ratings.csv    Urteile des menschlichen Prüfers (Nachbewertung)
  human_review_comparison.csv Urteile von Judge und Prüfer nebeneinander
tests/                        Automatische Tests
```

## 6. Wo man was ändert

- **Anweisungen an die KI:** die zwei Dateien in `prompts/`
- **Modelle und Einstellungen:** `testcase_generator/config.py`
- **Userstories, Oberflächen-Plan, richtige Wege:** die Dateien in `data/`

Wichtig: Nach einer Änderung passt ein alter Zwischenstand oft nicht mehr.

| Was geändert wird | Was beim nächsten Bulk-Lauf passiert |
|---|---|
| Userstories, Anzahl der Wiederholungen, UI-Kontext, Generator-Prompt oder Generator-Einstellungen | Alles wird neu generiert (neuer Checkpoint) |
| Judge-Prompt, Judge-Modell, Reasoning-Einstellung des Judge oder `JUDGE_VERSION` | Testfälle bleiben, nur die Bewertung wird neu gemacht |
| richtige Wege (`navigation_targets.json`) oder Bewertungs-Code | Nichts wird neu bezahlt, nur die Zahlen werden neu berechnet |

---

## 7. Selbst starten (optional)

Nur nötig, wenn man die App auf dem eigenen Rechner laufen lassen will, z. B. weil der
Online-Link nicht mehr erreichbar ist.

Man braucht Python 3.10 oder neuer und einen eigenen OpenAI-API-Key. Jeder Aufruf kostet Geld.

1. Im Projektordner ein Terminal öffnen und installieren:

   ```bash
   pip install -r requirements.txt
   ```

2. Im Projektordner eine Datei `.env` anlegen:

   ```
   OPENAI_API_KEY=sk-eigener-key
   ```

3. Im Projektordner einen Ordner `.streamlit` anlegen und darin eine Datei `secrets.toml`:

   ```toml
   APP_PASSWORD = "eigenes-passwort"
   ```

   > **Achtung:** Das Passwort gehört **nicht** in die `.env`. Dort wird es beim Login nicht
   > gefunden, und man kommt nicht rein.

4. Starten:

   ```bash
   streamlit run app.py
   ```

   Der Browser öffnet sich von selbst, meistens unter <http://localhost:8501>.
   Beenden: im Terminal **Strg + C** drücken.

---

## 8. Für Fortgeschrittene

### Wie die Metriken genau rechnen

**AC Coverage:** Der Judge bekommt pro Aufruf **ein** Kriterium, die Userstory als
Hintergrund und alle Testfälle. Er antwortet mit „abgedeckt“ oder „nicht abgedeckt“ plus
Begründung. Die Regeln stehen in `prompts/judge_system.txt`.
Grenze: Der Judge ist selbst eine KI und kann sich irren. Schlägt ein Aufruf fehl, zählt das
Kriterium nicht als 0 %. Die Bewertung bleibt dann offen und wird beim Fortsetzen nachgeholt.

**Role Coverage:** Eine Rolle ist gefordert, wenn Userstory oder Kriterien sie als Handelnde
oder in einer Rechte-Regel nennen („As a Manager“, „only a user with the role director“). Sie
ist abgedeckt, wenn ein Schritt sich ausdrücklich mit ihr anmeldet („Log in as Manager“).
Grenze: Geprüft wird nur der Login-Schritt, nicht ob die Rolle inhaltlich richtig getestet
wird.

**Navigation Path Correctness:** `required_per_testcase` in `navigation_targets.json` legt
den Basispfad fest, z. B. Coordination → Team Meeting → TM Dashboard. Ein Testfall ist
korrekt, wenn seine `ui_node_id`-Werte diese Stationen in dieser Reihenfolge enthalten und
keine erfundene ID vorkommt. Weitere Schritte davor, dazwischen oder danach sind erlaubt.
Seiten, die sich durch einen Klick öffnen, zählen mit.
Grenzen:

- Testfälle, in denen eine Rolle das Modul gar nicht öffnen darf, werden übersprungen. Sie
  werden an Stichwörtern erkannt (`NO_ACCESS_ROLES` und `NO_ACCESS_AREA_WORDS` in
  `config.py`, Formulierungen in `navigation.py`). Das kann sich irren. Deshalb gibt
  `correctness_pct_without_skipping` zusätzlich den Wert ohne Überspringen an.
- Führt ein Knopf zurück auf eine Seite des Basispfads, kann das den Pfad erfüllen, obwohl
  die Seite nicht regulär geöffnet wurde.
- US-25 hat keinen Basispfad und wird hier nicht bewertet.

**Target Node Coverage:** `required_across_story` legt die Zielstellen fest. Eine Zielstelle
gilt als erreicht, wenn sie im Weg mindestens eines Testfalls vorkommt. Berechtigungstests
mit verweigertem Zugriff oder verweigerter Aktion zählen hier nicht.

### Nachvollziehbarkeit

Jeder Checkpoint speichert:

- unter `settings` die Modelle, Einstellungen und Prüfsummen (SHA-256) von Prompts,
  UI-Kontext und richtigen Wegen;
- für jeden Durchlauf unter `generation` Zeitpunkt, Modell, Temperatur, Tokenverbrauch,
  Anzahl der Versuche und die unveränderte Antwort der KI;
- für jedes Judge-Urteil Zeitpunkt, Modell, Urteil und Begründung.

### Tests

```bash
pip install pytest
pytest
```

Die Tests brauchen keinen API-Key und kosten nichts. Statt der echten KI kommen feste
Antworten zum Einsatz.
