# Website bei einem Raetis-Release nachziehen

Kurzanleitung für jedes Produkt-Release (auch Fehlerbehebungen). Dauer etwa 20 Minuten. Die Website darf nie mehr
versprechen als das ausgelieferte Produkt; Funktionen eines kommenden Release erscheinen erst mit dem Tag.

1. **Produkt-Stand lesen** (Repo `aio-neu`, neuer Tag, z. B. `v4.1.0`):
   `git show v4.1.0:docs/CHANGELOG.md | head -80`, `docs/einschraenkungen.md`, gegebenenfalls `docs/cloudschutz.md`.
2. **`_quellen/produkt.json` anpassen:** `version`, `datum` (TT.MM.JJJJ), `tag`, `compliance_vorlagen`; Kernzahlen nur
   ändern, wenn das Produkt neu gemessen hat (Muster `produkt_muster` auf die neue Formulierung im Produkt-Dokument setzen).
   Neue bekannte Übertreibungen in `verboten` aufnehmen.
3. **`_quellen/bauen.py`:** `VERSION` setzen.
4. **Seiten in `_quellen/seiten/` anpassen:**
   * `changelog.html`: neuen Versionsblock oben einfügen, nur was im Tag wirklich enthalten ist. Entwürfe
     für künftige Versionen gehören nicht in dieses öffentliche Repo (auch nicht mit `hidden`).
   * Zahlen und Aussagen auf Start, Funktionen, Sicherheit, FAQ, Doku (besonders `doku-09-grenzen.html`) mit
     `einschraenkungen.md` abgleichen; Datum im Start-Hero und in `doku-01-index.html`.
5. **Bauen und prüfen:**
   ```
   python3 _quellen/bauen.py
   python3 _quellen/pruefen.py --produkt ../aio-neu          # muss „OK: 0 Abweichung(en)“ melden
   ```
   Vor dem Tag kann man mit `--ref raetis-4.1` gegen den Release-Branch prüfen.
6. **Ansehen:** `python3 -m http.server 8080` im Repo, Startseite, Versionen, Grenzen bei 375 und 1440 px.
7. **Commit, Push auf `main`.** GitHub Pages veröffentlicht nach 1–2 Minuten; die Action „Website prüfen“ muss grün sein.
   Danach `https://raetis.at/changelog.html` öffnen und die Version im Fuß prüfen.

Die Action prüft nur die Website in sich (sie hat keinen Zugriff auf das Produkt-Repo). Der Abgleich mit dem Produkt
(Schritt 5 mit `--produkt`) ist deshalb bei jedem Release Pflicht.
