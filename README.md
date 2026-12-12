# Kurdî TV – Senderliste

Diese Liste lädt die App **Kurdî TV** (Fire TV und Samsung-Fernseher) beim Start.
Ändert sich hier etwas, haben es alle Geräte beim nächsten Start der App.

- `kanallar.json`: Sender, Serien und Filme. Nur offizielle Quellen, die die Sender selbst frei ausliefern.
- `check.py`: prüft jede Nacht alle Einträge (GitHub Actions, `Sender prüfen`).
  Fällt ein Sender zweimal hintereinander aus, wird er ausgeblendet; läuft er wieder, kommt er zurück.
  Bei jeder Änderung entsteht ein Issue, damit eine Benachrichtigung kommt.
- `status.json`: Ergebnis der letzten Prüfung.

Sender, die ihren Stream nur auf der eigenen Website erlauben oder das Einbetten bei YouTube verbieten,
werden nicht aufgenommen.

## Namensnennung (frei lizenzierte Inhalte)

Die Fernsehfilme in „Fîlmên Kanal 7“ und „Haci Sînema“ stammen von **Kanal 7** und stehen unter
[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Die Dateien werden direkt von
[Wikimedia Commons](https://commons.wikimedia.org/w/index.php?search=%22Kanal+7+TV+Filmi%22&title=Special:MediaSearch&type=video)
abgespielt. Alle übrigen Inhalte sind offizielle Livestreams oder offizielle YouTube-Einbettungen der Rechteinhaber.

## Eigene Sender (Haci Sînema, Haci Kurdî, Haci Rêzefîlm, Haci Dîn, Haci Belgesel)

Der Sendeplan steht unter `programs` in `kanallar.json`. Die App rechnet nach der Uhr aus, was gerade läuft
(Sendestart 1.12.2026, 4:00 Uhr), deshalb zeigen alle Geräte dasselbe Programm. Kein Server nötig.
