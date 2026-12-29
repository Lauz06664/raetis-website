#!/usr/bin/env python3
"""Nimmt die Videos der Website am echten Raetis auf: ein Drehbuch (JSON) wird im Browser abgespielt.

  python3 aufnehmen.py zugang.json drehbuch.json ausgabe/ [szene ...]

zugang.json (nie ins Repo!): {"url": "http://127.0.0.1:8895", "owui": "http://127.0.0.1:3895",
                              "personen": {"anna": {"login": "…", "passwort": "…", "firma": "…"}}}
Braucht: pip install playwright imageio-ffmpeg; playwright install chromium   (oder CHROME=/pfad/zu/chrome)

Ergebnis je Szene: <name>.mp4, <name>.webm, <name>-poster.webp, <name>.de.vtt und <name>.json (echte Werte je Frage).
Schritt „bild“ (Durchgang): <bild>-1280.webp und -390.webp. Schritt „foto“ (Standbild einer Seite): <foto>-1600.webp und -900.webp.
Es wird nichts nachgestellt: Nur lange Wartezeiten werden auf MAX_WARTEN gekürzt, die echte Dauer steht im Untertitel und im JSON.
"""
import base64
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright

MAX_WARTEN = 1.4            # Sekunden, auf die eine Wartezeit im Video gekürzt wird
FPS = 25
ZEIGER = """(() => { const setz = () => { if (document.getElementById('zz')) return; const z = document.createElement('div'); z.id = 'zz';
 z.innerHTML = '<svg width="22" height="22" viewBox="0 0 22 22"><path d="M3 2v15l4-3.6 2.7 6 2.6-1.2-2.7-5.8H15z" fill="#111" stroke="#fff" stroke-width="1.4"/></svg>';
 const s = z.style; s.position='fixed'; s.zIndex=2147483647; s.pointerEvents='none'; s.left='0'; s.top='0';
 const [x,y] = (sessionStorage.zz || '640,430').split(','); s.transform = `translate(${x}px,${y}px)`; document.documentElement.append(z); };
 if (document.documentElement) setz(); document.addEventListener('DOMContentLoaded', setz); })()"""


def ffmpeg():
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


class Szene:
    def __init__(self, browser, zugang, plan, ordner):
        self.zugang, self.plan, self.ordner = zugang, plan, ordner
        self.breite, self.hoehe = plan.get("breite", 1280), plan.get("hoehe", 800)
        self.kontext = browser.new_context(viewport={"width": self.breite, "height": self.hoehe}, device_scale_factor=2, locale="de-AT",
                                           timezone_id="Europe/Vienna", color_scheme=plan.get("farbe", "light"), ignore_https_errors=True)
        self.kontext.add_init_script(ZEIGER)
        self.seite = self.kontext.new_page()
        self.bilder, self.text, self.kurz, self.werte = [], [], [], []
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.laeuft = False

    # ---- Aufnahme
    def start(self):
        self.cdp = self.kontext.new_cdp_session(self.seite)

        def bild(e):
            self.cdp.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})
            if self.laeuft:
                p = self.tmp / ("%06d.png" % len(self.bilder))
                p.write_bytes(base64.b64decode(e["data"]))
                self.bilder.append((time.monotonic(), p))
        self.cdp.on("Page.screencastFrame", bild)
        self.laeuft = True
        self.cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1, "maxWidth": 2 * self.breite, "maxHeight": 2 * self.hoehe})
        self.t0 = time.monotonic()

    def warte(self, s):
        self.seite.wait_for_timeout(int(s * 1000))

    def untertitel(self, text):
        self.text.append((time.monotonic(), text))

    # ---- Bedienung
    def zeige(self, wo, klick=False, dauer=0.45):
        wo.scroll_into_view_if_needed()
        self.seite.wait_for_timeout(60)
        b = wo.bounding_box()
        x, y = b["x"] + min(b["width"] / 2, 260), b["y"] + b["height"] / 2
        self.seite.evaluate("""([x,y,d]) => { const z = document.getElementById('zz'); if (!z) return; z.style.transition = `transform ${d}s cubic-bezier(.3,.1,.2,1)`;
            z.style.transform = `translate(${x}px,${y}px)`; sessionStorage.zz = x + ',' + y; }""", [x, y, dauer])
        self.warte(dauer + 0.1)
        self.seite.mouse.move(x, y)
        if klick:
            self.seite.mouse.click(x, y)

    def anmelden(self, person):
        p = self.zugang["personen"][person]
        s = self.seite
        if s.locator("form[action='/logout'] button").count():
            s.locator("form[action='/logout'] button").first.click()
        s.goto(self.zugang["url"] + "/")
        for name, wert in (("firma", p.get("firma")), ("mandant", p.get("firma")), ("org", p.get("firma")), ("login", p["login"]),
                           ("benutzer", p["login"]), ("passwort", p["passwort"])):
            f = s.locator("input[name='%s']:not([type=hidden])" % name)
            if wert and f.count():
                f.first.fill(wert)
        s.locator("form button").first.click()
        s.wait_for_selector("#frage")

    def tippe(self, feld, text, tempo=0.024):
        self.zeige(feld, klick=True, dauer=0.35)
        kopf, rest = text[:110], text[110:]
        for z in kopf:
            self.seite.keyboard.type(z)
            self.warte(tempo)
        if rest:
            feld.evaluate("(f, t) => { f.value += t; f.dispatchEvent(new Event('input', {bubbles: true})); f.scrollTop = f.scrollHeight; }", rest)
        self.warte(0.35)

    def frage(self, a):
        s = self.seite
        vorher = s.locator("article.antwort:not(.laeuft)").count()
        if a.get("neu"):
            self.zeige(s.locator("a.neuerchat"), klick=True)
            s.wait_for_selector("#leer, #frage")
            vorher = 0
            self.warte(0.4)
        if a.get("vorher"):
            self.untertitel(a["vorher"])
        self.tippe(s.locator("#frage"), a["frage"], a.get("tempo", 0.024))
        self.zeige(s.locator("#senden"), klick=True, dauer=0.3)
        von = time.monotonic()
        s.wait_for_function("n => document.querySelectorAll('article.antwort:not(.laeuft)').length > n && !document.querySelector('article.laeuft')",
                            arg=vorher, timeout=300000)
        bis = time.monotonic()
        self.kurz.append((von, bis))
        w = self.lies_werte(a["frage"], bis - von)
        self.werte.append(w)
        text = a["nachher"].format(dauer=w["dauer"], modell=w["angaben"].get("Modell", ""))
        self.untertitel(text)
        self.warte(a.get("lesen", 2.6))
        if a.get("bild"):
            self.bildschirmfoto(a["bild"])
        if a.get("warum"):
            s_ = s.locator("article.antwort details.herkunft > summary").last
            self.zeige(s_, klick=True)
            self.warte(0.3)
            if isinstance(a["warum"], str):
                self.untertitel(a["warum"])
            s.locator("article.antwort").last.evaluate("e => e.scrollIntoView({block: 'end', behavior: 'smooth'})")
            self.warte(a.get("warum_lesen", 3.2))

    def lies_werte(self, frage, gemessen):
        l = self.seite.locator("article.antwort").last
        angaben = dict(l.locator("table.angaben tr").evaluate_all("r => r.map(x => [x.children[0].textContent, x.children[1].textContent])"))
        return {"frage": frage, "antwort": l.locator(".antworttext").inner_text(),
                "marke": l.locator(".status").first.text_content() if l.locator(".status").count() else "", "angaben": angaben,
                "dauer": angaben.get("Bearbeitungszeit", "%.1f s" % gemessen), "gemessen_s": round(gemessen, 2)}

    def bildschirmfoto(self, name):
        """Standbilder für den Durchgang (Schreibtisch und Handy), außerhalb des Videos."""
        self.laeuft, pause = False, time.monotonic()
        z = "document.getElementById('zz').style.display = '%s'"
        self.seite.evaluate(z % "none")
        self.seite.screenshot(path=str(self.ordner / (name + "-1280.png")))
        self.seite.set_viewport_size({"width": 390, "height": 844})
        self.seite.wait_for_timeout(400)
        self.seite.locator("article.antwort").last.evaluate("e => e.scrollIntoView({block: 'end'})")
        self.seite.screenshot(path=str(self.ordner / (name + "-390.png")))
        self.seite.set_viewport_size({"width": self.breite, "height": self.hoehe})
        self.seite.wait_for_timeout(400)
        self.seite.evaluate(z % "")
        self._webp(name + "-1280", 1280)
        self._webp(name + "-390", 780)
        self.kurz.append((pause, time.monotonic(), 0.0))
        self.laeuft = True

    def _webp(self, name, breite, quelle=None):
        quelle = self.ordner / ((quelle or name) + ".png")
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(quelle), "-vf", "scale=%d:-2:flags=lanczos" % breite, "-c:v", "libwebp",
                        "-quality", "86", str(self.ordner / (name + ".webp"))], check=True)

    def foto(self, a):
        """Standbild einer Seite, z. B. der Verwaltung; „ziel“ steht dann oben im Bild."""
        self.laeuft, pause = False, time.monotonic()
        if a.get("seite"):
            self.seite.goto(self.zugang["url"] + a["seite"])
        if a.get("ziel"):
            self.seite.locator(a["ziel"]).first.evaluate("e => window.scrollTo(0, e.getBoundingClientRect().top + scrollY - 84)")
        self.seite.evaluate("document.getElementById('zz')?.remove()")
        self.warte(0.4)
        self.seite.screenshot(path=str(self.ordner / (a["name"] + ".png")))
        self._webp(a["name"] + "-1600", 1600, a["name"])
        self._webp(a["name"] + "-900", 900, a["name"])
        self.kurz.append((pause, time.monotonic(), 0.0))
        self.laeuft = not self.plan.get("nur_fotos")

    def owui(self, a):
        """Anmelden vor der Aufnahme, Frage stellen, auf das Ende der Antwort warten."""
        s = self.seite
        feld = s.locator("#chat-input").first
        self.untertitel(a.get("vorher", ""))
        self.tippe(feld, a["frage"])
        self.seite.keyboard.press("Enter")
        von = time.monotonic()
        s.wait_for_selector(a.get("fertig", "button[aria-label='Kopieren'], button[aria-label='Copy']"), timeout=300000)
        s.wait_for_timeout(500)
        self.kurz.append((von, time.monotonic()))
        self.werte.append({"frage": a["frage"], "antwort": s.locator(".chat-assistant").last.inner_text(), "gemessen_s": round(time.monotonic() - von, 2)})
        self.untertitel(a["nachher"].format(dauer="%.1f s" % (time.monotonic() - von)))
        self.warte(a.get("lesen", 4))

    def schritt(self, a):
        s = self.seite
        art = a["art"]
        if art == "frage":
            self.frage(a)
        elif art == "owui":
            self.owui(a)
        elif art == "foto":
            self.foto(a)
        elif art == "text":
            self.untertitel(a["text"])
            self.warte(a.get("dauer", 2.5))
        elif art == "anmelden":
            von = time.monotonic()
            self.untertitel(a.get("text", ""))
            self.laeuft = False
            self.anmelden(a["person"])
            self.warte(0.3)
            self.laeuft = True
            self.kurz.append((von, time.monotonic(), 0.3))
            s.evaluate("document.body.style.outline = '0'")
            self.warte(a.get("dauer", 1.2))
        elif art == "klick":
            if a.get("text"):
                self.untertitel(a["text"])
            self.zeige(s.locator(a["ziel"]).first, klick=True)
            self.warte(a.get("dauer", 1.5))
        elif art == "rolle":
            s.evaluate("([z, y]) => { const e = z ? document.querySelector(z) : document.scrollingElement; e.scrollTo({top: y, behavior: 'smooth'}); }",
                       [a.get("ziel"), a["y"]])
            self.warte(a.get("dauer", 1.8))
        else:
            raise SystemExit("Unbekannter Schritt: " + art)

    def spiele(self):
        s = self.seite
        if self.plan.get("person"):
            self.anmelden(self.plan["person"])
        if self.plan.get("owui_person"):
            p = self.zugang["personen"][self.plan["owui_person"]]
            s.goto(self.zugang["owui"] + "/auth")
            s.locator("input[type=email], input[name=email], input[autocomplete=username]").first.fill(p.get("owui_login", p["login"]))
            s.locator("input[type=password]").first.fill(p.get("owui_passwort", p["passwort"]))
            s.locator("button[type=submit]").first.click()
            s.wait_for_selector("#chat-input", timeout=60000)
            s.wait_for_timeout(1500)
        if self.plan.get("seite"):
            s.goto(self.zugang["url"] + self.plan["seite"])
        self.warte(0.5)
        if self.plan.get("nur_fotos"):
            for a in self.plan["schritte"]:
                self.schritt(a)
            self.kontext.close()
            return
        self.start()
        self.warte(self.plan.get("vorlauf", 0.8))
        for a in self.plan["schritte"]:
            self.schritt(a)
        self.warte(self.plan.get("nachlauf", 0.8))
        self.ende = time.monotonic()
        self.laeuft = False
        self.cdp.send("Page.stopScreencast")
        self.fertig()
        self.kontext.close()

    # ---- Schnitt
    def video_zeit(self, t):
        """Zeit im Video: Wartezeiten (und Umbauten) sind gekürzt."""
        v = t - self.t0
        for von, bis, *ziel in self.kurz:
            soll = min(ziel[0] if ziel else MAX_WARTEN, bis - von)
            if t >= bis:
                v -= (bis - von) - soll
            elif t > von:
                v -= (t - von) * (1 - soll / (bis - von))
        return max(0.0, v)

    def fertig(self):
        name = self.plan["name"]
        ende = self.video_zeit(self.ende)
        zeiten = [(self.video_zeit(t), p) for t, p in self.bilder]
        liste = []
        for (t, p), (n, _) in zip(zeiten, zeiten[1:] + [(ende, None)]):
            if n - t > 0.004:
                liste.append("file '%s'\nduration %.4f" % (p, n - t))
        liste.append("file '%s'" % zeiten[-1][1])
        (self.tmp / "liste.txt").write_text("\n".join(liste))
        b, h = self.plan.get("ausgabe", [1600, 1000])
        # Weiße Fläche statt schwarzer Balken, falls Seitenverhältnis minimal abweicht
        roh = ["-f", "concat", "-safe", "0", "-i", str(self.tmp / "liste.txt"), "-vf", "fps=%d,scale=%d:%d:flags=lanczos,format=yuv420p" % (FPS, b, h), "-an",
               "-t", "%.2f" % ende]      # das doppelt angehängte letzte Bild zählt sonst mit seiner Dauer noch einmal
        ziel = str(self.ordner / name)
        farbe = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
        for args in (["-c:v", "libx264", "-preset", "slow", "-crf", "24", "-movflags", "+faststart"] + farbe + [ziel + ".mp4"],
                     ["-c:v", "libvpx-vp9", "-crf", "36", "-b:v", "0", "-row-mt", "1", "-cpu-used", "2"] + farbe + [ziel + ".webm"]):
            subprocess.run([ffmpeg(), "-v", "error", "-y"] + roh + args, check=True)
        poster = self.plan.get("poster")
        poster = self.video_zeit(self.text[poster][0]) + 1.5 if isinstance(poster, int) else ende - 0.3
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-ss", "%.2f" % poster, "-i", ziel + ".mp4", "-frames:v", "1", "-c:v", "libwebp", "-quality", "82",
                        ziel + "-poster.webp"], check=True)
        vtt, zeilen = ["WEBVTT\nKind: subtitles\nLanguage: de\n"], [(self.video_zeit(t), x) for t, x in self.text] + [(ende, "")]
        for (t, x), (n, _) in zip(zeilen, zeilen[1:]):
            if x and n - t > 0.2:
                vtt.append("%d\n%s --> %s\n%s\n" % (len(vtt), _zeit(t), _zeit(n - 0.02), x))
        (self.ordner / (name + ".de.vtt")).write_text("\n".join(vtt), "utf-8")
        (self.ordner / (name + ".json")).write_text(json.dumps({"dauer_s": round(ende, 1), "fragen": self.werte}, ensure_ascii=False, indent=1), "utf-8")
        shutil.rmtree(self.tmp)
        print("%-22s %5.1f s, %d Bilder, mp4 %d kB, webm %d kB" % (name, ende, len(zeiten), os.path.getsize(ziel + ".mp4") // 1024,
                                                                  os.path.getsize(ziel + ".webm") // 1024))


def _zeit(t):
    return "%02d:%02d:%06.3f" % (t // 3600, t % 3600 // 60, t % 60)


def main():
    zugang, drehbuch, ordner = (json.loads(pathlib.Path(sys.argv[1]).read_text("utf-8")), json.loads(pathlib.Path(sys.argv[2]).read_text("utf-8")),
                                pathlib.Path(sys.argv[3]))
    ordner.mkdir(parents=True, exist_ok=True)
    nur = set(sys.argv[4:])
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--hide-scrollbars", "--force-color-profile=srgb"])
        for plan in drehbuch["szenen"]:
            if not nur or plan["name"] in nur:
                Szene(browser, zugang, plan, ordner).spiele()
        browser.close()


if __name__ == "__main__":
    main()
