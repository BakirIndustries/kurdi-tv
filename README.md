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
