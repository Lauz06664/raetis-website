#!/usr/bin/env python3
"""Übernimmt geprüfte Aufnahmen aus roh-5.0/ in assets/ und schreibt _quellen/daten/durchgang.json.  Aufruf: python3 uebernehmen.py"""
import json
import pathlib
import shutil

HIER = pathlib.Path(__file__).resolve().parent
ROH, WURZEL = HIER / "roh-5.0", HIER.parent.parent
TITEL = [("01-allgemein", "Allgemeine Fachfrage", "Stefan Pichler", ""),
         ("02-kundenmail", "Mail an eine Kundin", "Stefan Pichler", ""),
         ("03-rueckfrage", "Rückfrage zur Mail", "Stefan Pichler", "„Die Mail“ steht nur im Verlauf. Raetis versteht den Bezug und lässt auch die Rückfrage im Haus."),
         ("04-gleicher-chat", "Neues Thema im selben Chat", "Stefan Pichler", "Nur diese eine Frage ging an die nachgestellte Cloud, nicht die Mail davor."),
         ("05-dokument-rechte", "Gehaltsliste, mit Zugriff", "Karin Obermüller", "Karin ist in der Gruppe Personal und darf die Gehaltsliste sehen."),
         ("06-dokument-ohne-recht", "Gehaltsliste, ohne Zugriff", "Stefan Pichler", "Dieselbe Frage. Stefan ist nicht in der Gruppe Personal; die Liste kommt gar nicht erst in die Suche."),
         ("07-rechnen", "Einfache Rechnung", "Stefan Pichler", "Menge mal Preis rechnet Raetis selbst vor. Rabatte und mehrere Posten nicht.")]


def main():
    for name in ("chat-lokal", "chat-cloud", "open-webui", "verwaltung", "raetis-produktvideo"):
        for endung in (".mp4", ".webm", "-poster.webp"):
            shutil.copy(ROH / (name + endung), WURZEL / "assets/video" / (name + endung))
    shutil.copy(ROH / "raetis-produktvideo.de.vtt", WURZEL / "assets/video/raetis-produktvideo.de.vtt")
    for alt in (WURZEL / "assets/shots").glob("*.webp"):
        if (ROH / alt.name).exists():
            shutil.copy(ROH / alt.name, alt)
    fragen = json.loads((ROH / "raetis-produktvideo.json").read_text("utf-8"))["fragen"]
    assert len(fragen) == len(TITEL)
    ziel, anfragen = WURZEL / "assets/durchgang", []
    for alt in ziel.glob("*.webp"):
        alt.unlink()
    for nr, (f, (bild, titel, person, hinweis)) in enumerate(zip(fragen, TITEL), 1):
        a = f["angaben"]
        lokal = a["Ziel"] == "lokal"
        for b in ("-1280.webp", "-390.webp"):
            shutil.copy(ROH / (bild + b), ziel / (bild + b))
        anfragen.append({"nr": nr, "id": bild[3:], "titel": titel, "benutzer": person, "frage": f["frage"], "ziel": "lokal" if lokal else "cloud",
                         "begruendung": a["Begründung"], "modell": a["Modell"], "quellen": a["Quellen"],
                         "kosten": a["Kosten"].replace("0.000100", "0,000100") + ("" if lokal else ", hier nicht bezahlt"),
                         "dauer_s_raetis": float(a["Bearbeitungszeit"].split()[0].replace(",", ".")), "antwort_ausschnitt": f["antwort"],
                         "hinweis": hinweis or ("" if lokal else "Die Entscheidung „Cloud“ ist echt. Geantwortet hat ein lokales Modell, "
                                                "damit für die Aufnahme nichts an einen Anbieter geht."),
                         "bilder": {"1280": bild + "-1280.webp", "390": bild + "-390.webp"}})
    meta = {"produkt": "Raetis 5.0.0", "commit": "10e0422", "aufgenommen": "2026-12-29, Mac mini, Chrome 159", "modell_lokal": "Gemma 4 E4B",
            "cloud": "Keine echte Cloud: openrouter.ai ist nur im Prozess der Testfirma auf eine lokale Attrappe mit Gemma 4 E4B umgeleitet.",
            "daten": "erfundene Firma Bogenwerk Metallbau GmbH"}
    (WURZEL / "_quellen/daten/durchgang.json").write_text(json.dumps({"meta": meta, "anfragen": anfragen}, ensure_ascii=False, indent=1) + "\n", "utf-8")


if __name__ == "__main__":
    main()
