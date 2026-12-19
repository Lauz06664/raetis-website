// Raetis – gemeinsames Verhalten aller Seiten. Kein Tracking, keine Cookies, kein Speicher im Browser.
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
const fein = matchMedia('(hover: hover) and (pointer: fine)').matches;
document.documentElement.classList.add('js');

// Kopf: Linie beim Scrollen, Menü auf dem Handy
const kopf = document.querySelector('.kopf');
const nav = document.getElementById('hauptnav');
const mk = document.querySelector('.menue-knopf');
addEventListener('scroll', () => kopf && kopf.classList.toggle('gescrollt', scrollY > 8), { passive: true });
if (mk && nav) {
  mk.addEventListener('click', () => {
    const offen = nav.classList.toggle('offen');
    mk.setAttribute('aria-expanded', String(offen));
    mk.querySelector('span').textContent = offen ? 'Schließen' : 'Menü';
  });
  addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('offen')) { mk.click(); mk.focus(); } });
}

// Einblenden beim Scrollen (einmal)
const zeigen = document.querySelectorAll('.zeige');
if ('IntersectionObserver' in window && !ruhig) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  zeigen.forEach(z => io.observe(z));
} else zeigen.forEach(z => z.classList.add('da'));

// Text-Scramble für ausgewählte Überschriften
const ZEICHEN = 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789[]/<>_';
function scramble(el) {
  const ziel = el.dataset.text || el.textContent;
  el.dataset.text = ziel;
  el.setAttribute('aria-label', ziel);
  const n = ziel.length; let f = 0; const dauer = Math.min(42, 16 + n);
  const kinder = document.createElement('span'); kinder.setAttribute('aria-hidden', 'true');
  el.textContent = ''; el.appendChild(kinder);
  (function schritt() {
    let s = '';
    for (let i = 0; i < n; i++) {
      const fertig = f >= (i / n) * dauer + 6;
      const c = ziel[i];
      s += fertig || c === ' ' ? c : ZEICHEN[(Math.random() * ZEICHEN.length) | 0];
    }
    kinder.textContent = s;
    if (f++ < dauer + 8) requestAnimationFrame(schritt); else { el.textContent = ziel; el.removeAttribute('aria-label'); }
  })();
}
const scr = document.querySelectorAll('[data-scramble]');
if (!ruhig && 'IntersectionObserver' in window) {
  const io2 = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { scramble(e.target); io2.unobserve(e.target); } }), { threshold: .6 });
  scr.forEach(s => io2.observe(s));
}

// Spotlight auf Karten
if (fein && !ruhig) {
  document.addEventListener('pointermove', e => {
    const k = e.target.closest && e.target.closest('.spot');
    if (!k) return;
    const r = k.getBoundingClientRect();
    k.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    k.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }, { passive: true });
}

// Magnetische Knöpfe
if (fein && !ruhig) {
  document.querySelectorAll('[data-magnet]').forEach(b => {
    const st = 0.28;
    b.addEventListener('pointermove', e => {
      const r = b.getBoundingClientRect();
      const x = (e.clientX - r.left - r.width / 2) * st, y = (e.clientY - r.top - r.height / 2) * st;
      b.style.transform = `translate(${x}px, ${y}px)`;
    });
    b.addEventListener('pointerleave', () => { b.style.transform = ''; });
  });
}

// Reiter (Produkt-Tour) + Videos nur abspielen, wenn sichtbar
const videos = new Set();
function videoSteuer(v) {
  videos.add(v);
  if (ruhig) { v.removeAttribute('autoplay'); v.controls = true; return; }
}
document.querySelectorAll('video[data-auto]').forEach(videoSteuer);
function sichtbarAbspielen() {
  if (ruhig || !('IntersectionObserver' in window)) return;
  const io = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target;
    if (e.isIntersecting && !v.closest('[hidden]') && !v.dataset.pausiert) v.play().catch(() => {}); else v.pause();
  }), { threshold: .35 });
  videos.forEach(v => io.observe(v));
}
sichtbarAbspielen();
document.querySelectorAll('.video-steuer').forEach(btn => {
  const v = btn.parentElement.querySelector('video');
  const zeige = () => { btn.innerHTML = v.paused ? '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9-5.5z" fill="currentColor"/></svg>' : '<svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5h3v11H3zM8 1.5h3v11H8z" fill="currentColor"/></svg>'; btn.setAttribute('aria-label', v.paused ? 'Video abspielen' : 'Video anhalten'); };
  btn.addEventListener('click', () => { if (v.paused) { delete v.dataset.pausiert; v.play(); } else { v.dataset.pausiert = '1'; v.pause(); } });
  v.addEventListener('play', zeige); v.addEventListener('pause', zeige); zeige();
});
document.querySelectorAll('[role="tablist"]').forEach(liste => {
  const tabs = [...liste.querySelectorAll('[role="tab"]')];
  function waehle(t, fokus) {
    tabs.forEach(x => {
      const an = x === t; x.setAttribute('aria-selected', String(an)); x.tabIndex = an ? 0 : -1;
      const p = document.getElementById(x.getAttribute('aria-controls'));
      p.hidden = !an;
      const v = p.querySelector('video');
      if (v) { if (an && !ruhig && !v.dataset.pausiert) { v.currentTime = 0; v.play().catch(() => {}); } else v.pause(); }
    });
    if (fokus) t.focus();
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => waehle(t));
    t.addEventListener('keydown', e => {
      const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (d) { e.preventDefault(); waehle(tabs[(i + d + tabs.length) % tabs.length], true); }
    });
  });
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

// Ablauf: Schritt aktiv beim Scrollen, Terminalzeilen nachziehen
const schritte = [...document.querySelectorAll('#ablauf .schritt')];
const zeilen = [...document.querySelectorAll('.terminal .z')];
if (schritte.length) {
  const setze = n => {
    schritte.forEach((s, i) => s.classList.toggle('aktiv', i === n));
    zeilen.forEach(z => { const s = +z.dataset.s; z.classList.toggle('an', s <= n); z.classList.toggle('jetzt', s === n); });
  };
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) setze(schritte.indexOf(e.target)); }), { rootMargin: '-45% 0px -50% 0px' });
    schritte.forEach(s => io.observe(s));
  }
  setze(0);
}

// Architektur: sechs Bereiche
const plan = document.querySelector('.arch-plan');
if (plan) {
  const daten = JSON.parse(document.getElementById('arch-daten').textContent);
  const svg = plan.querySelector('svg.leitungen');
  const mods = [...plan.querySelectorAll('.modul')];
  const det = document.querySelector('.arch-detail');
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
      // Ziel Core: senkrecht nach unten auf den Bus
      let x2 = bx, y2 = by;
      if (b === 'core') { x2 = Math.min(Math.max(ax, eb.left - pr.left + 20), eb.right - pr.left - 20); y2 = eb.top - pr.top; }
      const my = (ay + y2) / 2;
      const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      p.setAttribute('d', `M${ax},${ay} C${ax},${my} ${x2},${my} ${x2},${y2}`);
      p.dataset.a = a; p.dataset.b = b;
      svg.appendChild(p);
    });
    markiere(aktiv);
  }
  let aktiv = 'privacy';
  function markiere(k) {
    aktiv = k;
    const d = daten[k];
    plan.classList.add('fokus');
    mods.forEach(m => { m.setAttribute('aria-pressed', String(m.dataset.m === k)); m.classList.toggle('abh', d.darf.includes(m.dataset.m)); });
    svg.querySelectorAll('path').forEach(p => { const an = p.dataset.a === k; p.classList.toggle('an', an && !ruhig); p.classList.toggle('aus', !an); if (an && ruhig) p.style.stroke = 'var(--cloud)'; else p.style.stroke = ''; });
    det.querySelector('h3').textContent = d.name;
    det.querySelector('.rolle').textContent = d.rolle;
    det.querySelector('ul').innerHTML = d.punkte.map(x => `<li>${x}</li>`).join('');
    det.querySelector('.darf').innerHTML = d.darf.length ? `Darf aufrufen: <b>${d.darf.map(z => daten[z].name).join(', ')}</b>. ${d.notiz || ''}` : (d.notiz || '');
  }
  mods.forEach(m => {
    m.addEventListener('click', () => markiere(m.dataset.m));
    if (fein) m.addEventListener('pointerenter', () => markiere(m.dataset.m));
  });
  new ResizeObserver(zeichne).observe(plan);
  zeichne();
}

// Betriebsarten
const arten = document.querySelector('.arten');
if (arten) {
  const tx = JSON.parse(document.getElementById('arten-daten').textContent);
  const bild = arten.querySelector('.art-bild');
  function setze(k) {
    const d = tx[k];
    arten.querySelector('.art-text h3').textContent = d.titel;
    arten.querySelector('.art-text p').textContent = d.text;
    arten.querySelector('.art-text dl').innerHTML = d.fakten.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('');
    bild.querySelectorAll('[data-weg]').forEach(w => w.classList.toggle('gesperrt', !d.wege.includes(w.dataset.weg)));
    bild.querySelectorAll('[data-sperre]').forEach(s => s.classList.toggle('an', d.sperren.includes(s.dataset.sperre)));
    bild.querySelectorAll('.fluss').forEach(f => f.style.display = d.wege.includes(f.dataset.weg) && !ruhig ? '' : 'none');
  }
  arten.querySelectorAll('input[name=art]').forEach(i => i.addEventListener('change', () => setze(i.value)));
  setze(arten.querySelector('input[name=art]:checked').value);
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
