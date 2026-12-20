// Raetis – gemeinsames Verhalten aller Seiten. Kein Tracking, keine Cookies, kein Speicher im Browser, keine Bibliotheken.
// Bewegung: nur transform/opacity/clip-path; jede Wirkung hat einen Endzustand für prefers-reduced-motion.
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
const fein = matchMedia('(hover: hover) and (pointer: fine)').matches;
const scrollZeit = window.CSS && CSS.supports('animation-timeline: view()');
document.documentElement.classList.add('js');

// Kopf: Linie beim Scrollen, Menü auf dem Handy
const kopf = document.querySelector('.kopf');
const nav = document.getElementById('hauptnav');
const mk = document.querySelector('.menue-knopf');
let kopfZu = false;
addEventListener('scroll', () => {
  const g = scrollY > 8;
  if (kopf && g !== kopfZu) { kopfZu = g; kopf.classList.toggle('gescrollt', g); }
}, { passive: true });
if (mk && nav) {
  mk.addEventListener('click', () => {
    const offen = nav.classList.toggle('offen');
    mk.setAttribute('aria-expanded', String(offen));
    mk.querySelector('span').textContent = offen ? 'Schließen' : 'Menü';
  });
  addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('offen')) { mk.click(); mk.focus(); } });
}

// Einblenden beim Scrollen (einmal); Staffelung kommt aus --i im Markup
const zeigen = document.querySelectorAll('.zeige');
if ('IntersectionObserver' in window) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
  zeigen.forEach(z => io.observe(z));
} else zeigen.forEach(z => z.classList.add('da'));

// Aussage: Wörter werden beim Scrollen hell (CSS-Scroll-Timeline; ohne Unterstützung bleibt der Text fertig)
const aussage = document.querySelector('[data-wortweise]');
if (aussage && scrollZeit && !ruhig) {
  const woerter = [];
  const lauf = knoten => [...knoten.childNodes].forEach(k => {
    if (k.nodeType === 3) {
      const teile = k.textContent.split(/(\s+)/);
      const frag = document.createDocumentFragment();
      teile.forEach(t => {
        if (!t) return;
        if (/^\s+$/.test(t)) { frag.appendChild(document.createTextNode(t)); return; }
        const s = document.createElement('span'); s.className = 'w'; s.textContent = t; woerter.push(s); frag.appendChild(s);
      });
      k.replaceWith(frag);
    } else if (k.nodeType === 1) lauf(k);
  });
  lauf(aussage);
  woerter.forEach((w, i) => {
    const a = 6 + (i / woerter.length) * 40;
    w.style.animationRange = `cover ${a.toFixed(1)}% cover ${(a + 9).toFixed(1)}%`;
  });
  aussage.classList.add('wortweise');
}

// Text-Scramble für ausgewählte Überschriften (einmal, kurz)
const ZEICHEN = 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789[]/<>_';
function scramble(el) {
  const ziel = el.dataset.text || el.textContent;
  el.dataset.text = ziel;
  el.setAttribute('aria-label', ziel);
  const n = ziel.length; let f = 0; const dauer = Math.min(34, 14 + n * 0.6);
  const kinder = document.createElement('span'); kinder.setAttribute('aria-hidden', 'true');
  el.textContent = ''; el.appendChild(kinder);
  (function schritt() {
    let s = '';
    for (let i = 0; i < n; i++) {
      const fertig = f >= (i / n) * dauer + 4;
      const c = ziel[i];
      s += fertig || c === ' ' ? c : ZEICHEN[(Math.random() * ZEICHEN.length) | 0];
    }
    kinder.textContent = s;
    if (f++ < dauer + 6) requestAnimationFrame(schritt); else { el.textContent = ziel; el.removeAttribute('aria-label'); }
  })();
}
const scr = document.querySelectorAll('[data-scramble]');
if (!ruhig && 'IntersectionObserver' in window) {
  const io2 = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { scramble(e.target); io2.unobserve(e.target); } }), { threshold: .6 });
  scr.forEach(s => io2.observe(s));
}

// Spotlight auf Karten und Kacheln (nur Maus)
if (fein && !ruhig) {
  let ziel = null, px = 0, py = 0, geplant = false;
  document.addEventListener('pointermove', e => {
    const k = e.target.closest && e.target.closest('.spot');
    if (!k) return;
    ziel = k; px = e.clientX; py = e.clientY;
    if (geplant) return; geplant = true;
    requestAnimationFrame(() => {
      geplant = false;
      const r = ziel.getBoundingClientRect();
      ziel.style.setProperty('--mx', (px - r.left) + 'px');
      ziel.style.setProperty('--my', (py - r.top) + 'px');
    });
  }, { passive: true });
}

// Magnetische Knöpfe (nur die zwei Haupt-Aktionen), über die eigene translate-Eigenschaft
if (fein && !ruhig) {
  document.querySelectorAll('[data-magnet]').forEach(b => {
    const st = 0.22;
    b.addEventListener('pointermove', e => {
      const r = b.getBoundingClientRect();
      b.classList.add('magnet-an');
      b.style.translate = `${((e.clientX - r.left - r.width / 2) * st).toFixed(1)}px ${((e.clientY - r.top - r.height / 2) * st).toFixed(1)}px`;
    });
    b.addEventListener('pointerleave', () => { b.classList.remove('magnet-an'); b.style.translate = ''; });
  });
}

// Videos: nur abspielen, wenn sichtbar; Poster verborgener Reiter erst bei Bedarf laden; Fortschrittslinie
const videos = [...document.querySelectorAll('video[data-auto]')];
const posterLaden = v => { if (v.dataset.poster) { v.poster = v.dataset.poster; delete v.dataset.poster; } };
videos.forEach(v => { if (ruhig) { v.controls = true; } });
if ('IntersectionObserver' in window && videos.length) {
  const nah = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { videos.forEach(posterLaden); nah.disconnect(); } }), { rootMargin: '600px 0px' });
  nah.observe(videos[0]);
  if (!ruhig) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      const v = e.target;
      if (e.isIntersecting && !v.closest('[hidden]') && !v.dataset.pausiert) v.play().catch(() => {}); else v.pause();
    }), { threshold: .35 });
    videos.forEach(v => io.observe(v));
  }
} else videos.forEach(posterLaden);
document.querySelectorAll('.video-steuer').forEach(btn => {
  const v = btn.parentElement.querySelector('video');
  const balken = btn.parentElement.querySelector('.video-zeit i');
  const zeige = () => { btn.innerHTML = v.paused ? '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9-5.5z" fill="currentColor"/></svg>' : '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5h3v11H3zM8 1.5h3v11H8z" fill="currentColor"/></svg>'; btn.setAttribute('aria-label', v.paused ? 'Video abspielen' : 'Video anhalten'); };
  btn.addEventListener('click', () => { if (v.paused) { delete v.dataset.pausiert; v.play(); } else { v.dataset.pausiert = '1'; v.pause(); } });
  let laeuft = false;
  const tick = () => { if (!laeuft) return; if (balken && v.duration) balken.style.transform = `scaleX(${(v.currentTime / v.duration).toFixed(4)})`; requestAnimationFrame(tick); };
  v.addEventListener('play', () => { zeige(); if (!laeuft) { laeuft = true; requestAnimationFrame(tick); } });
  v.addEventListener('pause', () => { zeige(); laeuft = false; });
  zeige();
});

// Reiter (Produkt-Tour): Marke gleitet per clip-path, Schein in der Farbe des Wegs, dezente Neigung zur Maus
const SCHEIN = { l: 'rgba(243,181,74,.16)', c: 'rgba(140,210,240,.17)', n: 'rgba(227,236,234,.07)' };
document.querySelectorAll('[role="tablist"]').forEach(liste => {
  const tabs = [...liste.querySelectorAll('[role="tab"]')];
  const marke = liste.querySelector('.reiter-marke');
  const buehne = liste.parentElement.querySelector('.tour-buehne');
  function markeSetzen(t, sofort) {
    if (!marke) return;
    const L = liste.getBoundingClientRect(), r = t.getBoundingClientRect();
    const radius = matchMedia('(max-width: 640px)').matches ? '12px' : '999px';
    marke.style.width = L.width + 'px'; marke.style.height = L.height + 'px';
    if (sofort) marke.style.transition = 'none';
    marke.style.clipPath = `inset(${(r.top - L.top).toFixed(1)}px ${(L.right - r.right).toFixed(1)}px ${(L.bottom - r.bottom).toFixed(1)}px ${(r.left - L.left).toFixed(1)}px round ${radius})`;
    if (sofort) { marke.getBoundingClientRect(); marke.style.transition = ''; }
    liste.classList.add('mit-marke');
  }
  if (marke) {
    marke.style.transform = 'none';
    marke.style.transition = ruhig ? 'none' : `clip-path var(--d-lang) var(--ease-out)`;
  }
  function waehle(t, fokus) {
    tabs.forEach(x => {
      const an = x === t; x.setAttribute('aria-selected', String(an)); x.tabIndex = an ? 0 : -1;
      const p = document.getElementById(x.getAttribute('aria-controls'));
      p.hidden = !an;
      const v = p.querySelector('video');
      if (v) { posterLaden(v); if (an && !ruhig && !v.dataset.pausiert) { v.currentTime = 0; v.play().catch(() => {}); } else v.pause(); }
    });
    if (buehne) buehne.style.setProperty('--schein-farbe', SCHEIN[t.dataset.ton] || SCHEIN.n);
    markeSetzen(t);
    if (fokus) t.focus();
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => waehle(t));
    t.addEventListener('keydown', e => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (d) { e.preventDefault(); waehle(tabs[(i + d + tabs.length) % tabs.length], true); }
      if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); waehle(tabs[e.key === 'Home' ? 0 : tabs.length - 1], true); }
    });
  });
  const aktiv = () => tabs.find(t => t.getAttribute('aria-selected') === 'true') || tabs[0];
  if (buehne) buehne.style.setProperty('--schein-farbe', SCHEIN[aktiv().dataset.ton] || SCHEIN.n);
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(() => markeSetzen(aktiv(), true));
  new ResizeObserver(() => markeSetzen(aktiv(), true)).observe(liste);
  if (buehne && fein && !ruhig) {
    buehne.addEventListener('pointermove', e => {
      const f = buehne.querySelector('.tour-feld:not([hidden]) .neigung'); if (!f) return;
      const r = buehne.getBoundingClientRect();
      const nx = (e.clientX - r.left) / r.width - 0.5, ny = (e.clientY - r.top) / r.height - 0.5;
      f.style.transform = `perspective(1600px) rotateX(${(-ny * 3).toFixed(2)}deg) rotateY(${(nx * 4).toFixed(2)}deg)`;
    });
    buehne.addEventListener('pointerleave', () => buehne.querySelectorAll('.neigung').forEach(f => { f.style.transform = ''; }));
  }
});

// Bildlupe
const lupe = document.querySelector('dialog.lupe');
if (lupe) {
  const img = lupe.querySelector('img'), txt = lupe.querySelector('p');
  document.querySelectorAll('[data-gross]').forEach(b => b.addEventListener('click', () => {
    img.src = b.dataset.gross; img.alt = b.querySelector('img').alt; txt.textContent = b.dataset.text || '';
    lupe.showModal();
  }));
  lupe.addEventListener('click', e => { if (e.target === lupe || e.target.closest('.zu')) lupe.close(); });
}

// Weg einer Anfrage: Schritt nach Scrollposition, Kamera fährt über die echten Aufnahmen, Protokoll zieht nach
const weg = document.querySelector('.weg');
if (weg) {
  const schritte = [...weg.querySelectorAll('.schritt')];
  const spur = weg.querySelector('.spur i');
  const bild = weg.querySelector('.buehne-bild');
  const kameras = Object.fromEntries([...weg.querySelectorAll('.kamera')].map(k => [k.dataset.name, k]));
  const sucher = weg.querySelector('.sucher');
  const ecken = sucher ? [...sucher.querySelectorAll('i')] : [];
  const etikett = sucher && sucher.querySelector('b');
  const zeilen = [...weg.querySelectorAll('.protokoll-zeilen li')];
  const zeilenListe = weg.querySelector('.protokoll-zeilen');
  const zaehler = weg.querySelector('[data-schritt]');
  const adresse = weg.querySelector('[data-adresse]');
  const buehne = weg.querySelector('.buehne');
  let aktiv = -1, aktKamera = null;
  // Bühnenbilder erst laden, wenn die Erzählung naht (spart Startgewicht)
  const nachladen = () => weg.querySelectorAll('img[data-src]').forEach(im => { im.srcset = im.dataset.srcset; im.src = im.dataset.src; delete im.dataset.src; delete im.dataset.srcset; });
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { nachladen(); io.disconnect(); } }, { rootMargin: '400px 0px' }); io.observe(weg); } else nachladen();

  function kameraWerte(i) {
    const [x, y, w, h] = schritte[i].dataset.fokus.split(/\s+/).map(Number);
    const schmal = bild.clientWidth < 560;
    const s = Math.min(Math.max(Math.min(0.86 / w, 0.8 / h), 1), schmal ? 2.1 : 1.8);
    const cx = x + w / 2, cy = y + h / 2;
    const X = Math.min(Math.max(0.5 - cx * s, 1 - s), 0), Y = Math.min(Math.max(0.5 - cy * s, 1 - s), 0);
    return { x, y, w, h, s, X, Y };
  }
  const transform = (k, faktor = 1) => {
    const s = k.s * faktor, X = Math.min(Math.max(0.5 - (k.x + k.w / 2) * s, 1 - s), 0), Y = Math.min(Math.max(0.5 - (k.y + k.h / 2) * s, 1 - s), 0);
    return `translate(${(X * 100).toFixed(2)}%, ${(Y * 100).toFixed(2)}%) scale(${s.toFixed(3)})`;
  };
  function sucherSetzen(k) {
    if (!sucher) return;
    const W = bild.clientWidth, H = bild.clientHeight, p = 6, e = 18;
    const l = (k.x * k.s + k.X) * W - p, t = (k.y * k.s + k.Y) * H - p;
    const r = l + k.w * k.s * W + 2 * p, b = t + k.h * k.s * H + 2 * p;
    const L = Math.max(4, l), T = Math.max(4, t), R = Math.min(W - 4, r), B = Math.min(H - 4, b);
    const pos = [[L, T], [R - e, T], [L, B - e], [R - e, B - e]];
    ecken.forEach((el, i) => { el.style.transform = `translate(${pos[i][0].toFixed(1)}px, ${pos[i][1].toFixed(1)}px)`; });
    if (etikett) {
      const ew = etikett.offsetWidth, eh = etikett.offsetHeight;
      const ex = Math.min(Math.max(L, 6), W - ew - 6);
      const ey = T - eh - 8 > 4 ? T - eh - 8 : Math.min(B + 8, H - eh - 6);
      etikett.style.transform = `translate(${ex.toFixed(1)}px, ${ey.toFixed(1)}px)`;
    }
  }
  function setze(n) {
    if (n === aktiv) return;
    aktiv = n;
    schritte.forEach((s, i) => s.classList.toggle('aktiv', i === n));
    const name = schritte[n].dataset.bild;
    const k = kameras[name];
    const werte = kameraWerte(n);
    if (k) {
      if (k !== aktKamera) {
        Object.values(kameras).forEach(x => x.classList.toggle('an', x === k));
        if (!ruhig) { k.style.transition = 'none'; k.style.transform = transform(werte, 0.88); k.getBoundingClientRect(); k.style.transition = ''; }
        aktKamera = k;
        if (adresse && k.dataset.adresse) adresse.textContent = k.dataset.adresse;
      }
      k.style.transform = transform(werte);
    }
    if (etikett) etikett.textContent = schritte[n].dataset.etikett || '';
    sucherSetzen(werte);
    let letzte = 0;
    zeilen.forEach((z, i) => { const s = +z.dataset.s; z.classList.toggle('an', s <= n); z.classList.toggle('jetzt', s === n); if (s <= n) letzte = i; });
    if (zeilenListe && zeilen[0]) zeilenListe.style.transform = `translateY(${-Math.max(0, letzte - 3) * zeilen[0].offsetHeight}px)`;
    if (zaehler) zaehler.textContent = String(n + 1).padStart(2, '0') + ' / ' + String(schritte.length).padStart(2, '0');
  }
  let geplant = false;
  function messen() {
    geplant = false;
    const vh = innerHeight;
    const stapel = getComputedStyle(buehne).position === 'sticky' && buehne.getBoundingClientRect().width > weg.getBoundingClientRect().width * 0.8;
    const linie = stapel ? (() => { const bb = buehne.getBoundingClientRect().bottom; return bb + (vh - bb) * 0.3; })() : vh * 0.52;
    const tops = schritte.map(s => s.getBoundingClientRect().top);
    let n = 0;
    tops.forEach((t, i) => { if (t < linie) n = i; });
    const erst = tops[0], letzt = tops[tops.length - 1];
    const f = Math.min(1, Math.max(0, (linie - erst) / Math.max(1, letzt - erst)));
    if (spur) spur.style.transform = `scaleY(${f.toFixed(4)})`;
    setze(n);
  }
  const anfordern = () => { if (!geplant) { geplant = true; requestAnimationFrame(messen); } };
  addEventListener('scroll', anfordern, { passive: true });
  new ResizeObserver(() => { const n = aktiv; aktiv = -1; setze(Math.max(0, n)); anfordern(); }).observe(bild);
  messen();
}

// Architektur: sechs Bereiche
const plan = document.querySelector('.arch-plan');
if (plan) {
  const daten = JSON.parse(document.getElementById('arch-daten').textContent);
  const svg = plan.querySelector('svg.leitungen');
  const mods = [...plan.querySelectorAll('.modul')];
  const det = document.querySelector('.arch-detail');
  const wechsel = det.querySelector('.inhalt-wechsel');
  const kanten = [];
  Object.entries(daten).forEach(([k, d]) => d.darf.forEach(z => kanten.push([k, z])));
  function zeichne() {
    const pr = plan.getBoundingClientRect();
    svg.setAttribute('viewBox', `0 0 ${pr.width} ${pr.height}`);
    svg.innerHTML = '';
    kanten.forEach(([a, b]) => {
      const ea = plan.querySelector(`[data-m="${a}"]`).getBoundingClientRect();
      const eb = plan.querySelector(`[data-m="${b}"]`).getBoundingClientRect();
      const ax = ea.left + ea.width / 2 - pr.left, ay = ea.top + ea.height / 2 - pr.top;
      const bx = eb.left + eb.width / 2 - pr.left, by = eb.top + eb.height / 2 - pr.top;
      let x2 = bx, y2 = by;
      if (b === 'core') { x2 = Math.min(Math.max(ax, eb.left - pr.left + 20), eb.right - pr.left - 20); y2 = eb.top - pr.top; }
      const my = (ay + y2) / 2;
      const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      p.setAttribute('d', `M${ax},${ay} C${ax},${my} ${x2},${my} ${x2},${y2}`);
      p.dataset.a = a; p.dataset.b = b;
      svg.appendChild(p);
    });
    markiere(aktiv, false, true);
  }
  let aktiv = 'privacy', wechselZeit = 0;
  function inhalt(d) {
    det.querySelector('h3').textContent = d.name;
    det.querySelector('.rolle').textContent = d.rolle;
    det.querySelector('ul').innerHTML = d.punkte.map(x => `<li>${x}</li>`).join('');
    det.querySelector('.darf').innerHTML = d.darf.length ? `Darf aufrufen: <b>${d.darf.map(z => daten[z].name).join(', ')}</b>. ${d.notiz || ''}` : (d.notiz || '');
  }
  function markiere(k, perKlick, sofort) {
    const neu = k !== aktiv;
    aktiv = k;
    const d = daten[k];
    plan.classList.add('fokus');
    mods.forEach(m => { m.setAttribute('aria-pressed', String(m.dataset.m === k)); m.classList.toggle('abh', d.darf.includes(m.dataset.m)); });
    svg.querySelectorAll('path').forEach(p => { const an = p.dataset.a === k; p.classList.toggle('an', an && !ruhig); p.classList.toggle('aus', !an); p.style.stroke = an && ruhig ? 'var(--cloud)' : ''; });
    // Ansage nur bei Klick/Tastatur, nicht bei jedem Überfahren mit der Maus
    wechsel.setAttribute('aria-live', perKlick ? 'polite' : 'off');
    if (sofort || ruhig || !neu) { inhalt(d); return; }
    clearTimeout(wechselZeit);
    wechsel.classList.add('raus');
    wechselZeit = setTimeout(() => { inhalt(daten[aktiv]); wechsel.classList.remove('raus'); }, 140);
  }
  mods.forEach(m => {
    m.addEventListener('click', () => markiere(m.dataset.m, true));
    if (fein) m.addEventListener('pointerenter', () => markiere(m.dataset.m, false));
  });
  new ResizeObserver(zeichne).observe(plan);
  zeichne();
}

// Betriebsarten
const arten = document.querySelector('.arten');
if (arten) {
  const tx = JSON.parse(document.getElementById('arten-daten').textContent);
  const bild = arten.querySelector('.art-bild');
  const text = arten.querySelector('.art-text');
  let zeit = 0;
  function inhalt(d) {
    text.querySelector('h3').textContent = d.titel;
    text.querySelector('p').textContent = d.text;
    text.querySelector('dl').innerHTML = d.fakten.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('');
  }
  function setze(k, erst) {
    const d = tx[k];
    if (erst || ruhig) inhalt(d);
    else {
      clearTimeout(zeit);
      text.style.transition = 'opacity 140ms ease'; text.style.opacity = '0';
      zeit = setTimeout(() => { inhalt(d); text.style.transition = 'opacity 220ms ease'; text.style.opacity = '1'; }, 140);
    }
    bild.querySelectorAll('[data-weg]').forEach(w => w.classList.toggle('gesperrt', !d.wege.includes(w.dataset.weg)));
    bild.querySelectorAll('[data-sperre]').forEach(s => s.classList.toggle('an', d.sperren.includes(s.dataset.sperre)));
    bild.querySelectorAll('.fluss').forEach(f => f.style.display = d.wege.includes(f.dataset.weg) && !ruhig ? '' : 'none');
  }
  arten.querySelectorAll('input[name=art]').forEach(i => i.addEventListener('change', () => setze(i.value)));
  setze(arten.querySelector('input[name=art]:checked').value, true);
}

// Seiten-Navigation (aktiver Abschnitt) für Funktionen und Doku
const tocLinks = [...document.querySelectorAll('.seitennav a, .doku-toc a')];
if (tocLinks.length) {
  const ziele = tocLinks.map(a => document.getElementById(decodeURIComponent(a.hash.slice(1)))).filter(Boolean);
  let tick = false;
  const markiere = () => {
    tick = false;
    const grenze = innerHeight * 0.3;
    let akt = null;
    for (const z of ziele) if (z.getBoundingClientRect().top < grenze) akt = z;
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) akt = ziele[ziele.length - 1];
    tocLinks.forEach(a => a.classList.toggle('aktiv', !!akt && a.hash === '#' + akt.id));
  };
  addEventListener('scroll', () => { if (!tick) { tick = true; requestAnimationFrame(markiere); } }, { passive: true });
  markiere();
}

// Doku: Auswahl auf dem Handy, Kopieren von Codeblöcken
const dm = document.querySelector('.doku-mobil select');
if (dm) dm.addEventListener('change', () => { location.href = dm.value; });
document.querySelectorAll('.inhalt pre').forEach(pre => {
  if (!navigator.clipboard) return;
  const b = document.createElement('button'); b.className = 'kopier'; b.type = 'button'; b.textContent = 'Kopieren';
  b.addEventListener('click', async () => { await navigator.clipboard.writeText(pre.querySelector('code')?.innerText || pre.innerText); b.textContent = 'Kopiert'; setTimeout(() => b.textContent = 'Kopieren', 1600); });
  pre.appendChild(b);
});
