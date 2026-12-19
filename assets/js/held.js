// Startseite: Prüfschicht-Animation. Anfragen fließen von links in die Raetis-Schicht;
// dort wird entschieden: Bernstein = bleibt im Haus, Eisblau = geht mit Platzhaltern in die Cloud.
// Der Mauszeiger wirkt als Lupe (zeigt Inhalte) und schiebt Pakete sanft beiseite.
const cv = document.getElementById('held-canvas');
if (cv) start(cv);

function start(cv) {
  const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fein = matchMedia('(hover: hover) and (pointer: fine)').matches;
  const ctx = cv.getContext('2d');
  const FARBE = { neutral: 'rgba(200,215,212,.55)', l: '#f3b54a', c: '#8cd2f0', linie: 'rgba(130,153,150,.18)' };
  const SENSIBEL = ['Gehaltsliste Lager', 'IBAN AT61 1904 …', 'Bonus Geschäftsführung', 'Krankenstand Team', 'Angebot an Kunde', 'WLAN-Passwort', 'Vertrag Lieferant', 'Kündigung Entwurf', 'Kundenliste Q4', 'Spesen laut Handbuch'];
  const HARMLOS = [['Excel-Formel SVERWEIS'], ['Deadlock erklären'], ['E-Mail höflicher'], ['Text ins Englische'], ['Gruß an Herrn Berger', 'Gruß an [PERSON_1]'], ['Protokoll gliedern'], ['Termin an maria@…', 'Termin an [EMAIL_1]'], ['Was ist DSGVO Art. 6?'], ['Regex für PLZ']];
  let W = 0, H = 0, dpr = 1, mobil = false, geom = {};
  let pakete = [], zeit = 0, letzt = 0, spawn = 0, laeuft = false, sichtbar = true;
  const maus = { x: -9999, y: -9999, an: false, auto: !fein };
  let zaehler = { l: 0, c: 0 };

  function groesse() {
    const r = cv.getBoundingClientRect();
    dpr = Math.min(devicePixelRatio || 1, 2);
    W = r.width; H = r.height;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    mobil = W < 861;
    if (mobil) {
      const txt = document.querySelector('.held-text');
      const tb = txt ? txt.getBoundingClientRect().bottom - r.top : H - 290;
      const oben = tb + 104, unten = H - 104;
      geom = { x0: -40, mx: W * 0.5, oben, unten, cloud: [W - 34, oben + 28], lokal: [W - 34, unten - 18] };
    } else {
      const oben = H * 0.16, unten = H * 0.84;
      const txt = document.querySelector('.held-text');
      const rechts = txt ? txt.getBoundingClientRect().right - r.left : W * 0.5;
      const x0 = Math.max(W * 0.42, rechts + 10);
      geom = { x0, mx: x0 + (W - x0) * 0.42, oben, unten, cloud: [W - 64, H * 0.2], lokal: [W - 64, H * 0.8] };
    }
  }

  function neu(vorwarm) {
    const sensibel = Math.random() < 0.46;
    let text, nach = null;
    if (sensibel) text = SENSIBEL[(Math.random() * SENSIBEL.length) | 0];
    else { const h = HARMLOS[(Math.random() * HARMLOS.length) | 0]; text = h[0]; nach = h[1] || null; }
    const y = geom.oben + 20 + Math.random() * (geom.unten - geom.oben - 40);
    const x = vorwarm ? geom.x0 + Math.random() * (geom.mx - geom.x0) : geom.x0 - 10 - Math.random() * 30;
    return { x, y, vx: (mobil ? 30 : 34) + Math.random() * 24, vy: 0, art: sensibel ? 'l' : 'c', klass: false, text, nach, blitz: 0, alpha: 0, w: 18 + Math.random() * 18, weg: 0 };
  }

  function init() {
    groesse();
    pakete = [];
    const n = mobil ? 9 : 20;
    for (let i = 0; i < n; i++) pakete.push(neu(true));
    if (ruhig) {
      // Standbild: einige Pakete schon hinter der Schicht verteilt
      pakete.forEach((p, i) => {
        if (i % 2 === 0) {
          p.klass = true; p.x = geom.mx + 20 + Math.random() * (W - geom.mx - 110);
          const ziel = p.art === 'l' ? geom.lokal : geom.cloud; const t = (p.x - geom.mx) / (ziel[0] - geom.mx);
          p.y = p.y + (ziel[1] - p.y) * Math.min(1, t * 1.2);
        }
        p.alpha = 1;
      });
      pakete[1].blitz = 1; pakete[2].blitz = 1;
    }
  }

  function membranX(y) {
    if (!maus.an) return geom.mx;
    const dx = maus.x - geom.mx;
    const nah = Math.max(0, 1 - Math.abs(dx) / 260);
    const b = Math.sign(dx) * Math.min(24, Math.abs(dx) * 0.2) * nah;
    return geom.mx + b * Math.exp(-((y - maus.y) ** 2) / (2 * 70 * 70));
  }

  function schritt(dt) {
    zeit += dt;
    if (maus.auto) {
      maus.an = true;
      const t = zeit * 0.22;
      maus.x = geom.mx + Math.sin(t * 1.3) * (mobil ? W * 0.32 : W * 0.16);
      maus.y = (geom.oben + geom.unten) / 2 + Math.sin(t * 2.1) * (geom.unten - geom.oben) * 0.34;
    }
    spawn -= dt;
    const ziel = mobil ? 9 : 20;
    if (spawn <= 0 && pakete.length < ziel + 4) { pakete.push(neu(false)); spawn = (mobil ? 0.9 : 0.55) + Math.random() * 0.4; }
    for (const p of pakete) {
      p.alpha = Math.min(1, p.alpha + dt * 2);
      if (!p.klass && p.x >= membranX(p.y)) {
        p.klass = true; p.blitz = 1;
        if (p.nach) { p.alt = p.text; p.text = p.nach; }
      }
      if (p.blitz > 0) p.blitz = Math.max(0, p.blitz - dt * 0.9);
      if (p.klass) {
        const z = p.art === 'l' ? geom.lokal : geom.cloud;
        const rest = Math.max(30, z[0] - p.x);
        p.vy += ((z[1] - p.y) / rest * p.vx - p.vy) * Math.min(1, dt * 3);
        if (p.x > z[0] - 10) { p.weg += dt * 3; }
      } else {
        p.vy *= 1 - Math.min(1, dt * 2);
      }
      // Lupe schiebt sanft beiseite
      if (maus.an && fein) {
        const dx = p.x - maus.x, dy = p.y - maus.y, d2 = dx * dx + dy * dy, R = 78;
        if (d2 < R * R && d2 > 1) { const d = Math.sqrt(d2), k = (1 - d / R) * 90 * dt; p.y += (dy / d) * k * 1.4; p.x += (dx / d) * k * 0.3; }
      }
      p.x += p.vx * dt; p.y += p.vy * dt;
    }
    for (const p of pakete) if (p.weg >= 1) zaehler[p.art]++;
    pakete = pakete.filter(p => p.weg < 1 && p.x < W + 40);
  }

  function rundRect(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }

  function zeichne() {
    ctx.clearRect(0, 0, W, H);
    // Punktraster, in der Lupe heller
    const s = 28, x0 = mobil ? 0 : geom.x0 - 40;
    for (let x = x0 - (x0 % s); x < W; x += s) for (let y = geom.oben - 30 - ((geom.oben - 30) % s); y < geom.unten + 30; y += s) {
      let a = 0.09;
      if (maus.an) { const d = Math.hypot(x - maus.x, y - maus.y); if (d < 160) a += (1 - d / 160) * 0.35; }
      ctx.fillStyle = `rgba(170,195,192,${a})`; ctx.fillRect(x, y, 1.4, 1.4);
    }
    // Wege zu den Zielen
    ctx.lineWidth = 1;
    for (const [z, f] of [[geom.cloud, 'rgba(140,210,240,.22)'], [geom.lokal, 'rgba(243,181,74,.22)']]) {
      ctx.strokeStyle = f; ctx.setLineDash([2, 6]); ctx.beginPath();
      ctx.moveTo(geom.mx, (geom.oben + geom.unten) / 2);
      ctx.bezierCurveTo(geom.mx + (z[0] - geom.mx) * 0.5, (geom.oben + geom.unten) / 2, z[0] - (z[0] - geom.mx) * 0.4, z[1], z[0], z[1]);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    // Membran (Raetis-Schicht)
    const g = ctx.createLinearGradient(0, geom.oben - 40, 0, geom.unten + 40);
    g.addColorStop(0, 'rgba(227,236,234,0)'); g.addColorStop(.15, 'rgba(227,236,234,.75)'); g.addColorStop(.85, 'rgba(227,236,234,.75)'); g.addColorStop(1, 'rgba(227,236,234,0)');
    ctx.strokeStyle = g; ctx.lineWidth = 1.5; ctx.beginPath();
    for (let y = geom.oben - 40; y <= geom.unten + (mobil ? 20 : 40); y += 6) { const x = membranX(y); y === geom.oben - 40 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
    ctx.stroke();
    ctx.strokeStyle = 'rgba(227,236,234,.07)'; ctx.lineWidth = 14; ctx.stroke();
    // Markierungen an der Schicht
    ctx.fillStyle = 'rgba(227,236,234,.5)';
    for (let y = geom.oben; y <= geom.unten; y += 22) { const x = membranX(y); ctx.fillRect(x - 3, y, 6, 1); }
    ctx.font = '500 12px "Raetis Mono", ui-monospace, monospace';
    ctx.fillStyle = 'rgba(227,236,234,.7)'; ctx.textAlign = 'center';
    ctx.fillText('Raetis-Prüfschicht', geom.mx, geom.oben - (mobil ? 58 : 52));
    // Ziele
    ziel(geom.cloud, FARBE.c, 'Cloud', 'mit Platzhaltern', zaehler.c, true);
    ziel(geom.lokal, FARBE.l, 'Im Haus', 'lokales Modell', zaehler.l, false);
    // Pakete
    ctx.textAlign = 'left';
    for (const p of pakete) {
      const f = p.klass ? FARBE[p.art] : FARBE.neutral;
      const a = p.alpha * (1 - p.weg) * (p.x < geom.x0 + 50 && !mobil ? Math.max(0, (p.x - geom.x0 + 10) / 60) : 1);
      if (a <= 0) continue;
      ctx.globalAlpha = a;
      if (p.blitz > 0) { ctx.strokeStyle = f; ctx.globalAlpha = a * p.blitz * 0.8; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(p.x + p.w / 2, p.y, 6 + (1 - p.blitz) * 22, 0, 7); ctx.stroke(); ctx.globalAlpha = a; }
      ctx.fillStyle = f;
      if (p.klass) { ctx.shadowColor = f; ctx.shadowBlur = 10; }
      rundRect(p.x, p.y - 3, p.w, 6, 3); ctx.fill();
      ctx.shadowBlur = 0;
      // Beschriftung: in der Lupe oder kurz nach der Entscheidung
      let lab = p.blitz > 0.15 && (!mobil || p.blitz > 0.55) ? p.blitz : 0;
      if (maus.an) { const d = Math.hypot(p.x - maus.x, p.y - maus.y); if (d < 150) lab = Math.max(lab, 1 - d / 150); }
      if (lab > 0.05) {
        ctx.globalAlpha = a * Math.min(1, lab * 1.6);
        ctx.font = '500 12px "Raetis Mono", ui-monospace, monospace';
        const t = p.text, tw = ctx.measureText(t).width;
        const bx = Math.min(p.x, W - tw - 22), by = p.y - 26;
        ctx.fillStyle = 'rgba(10,20,22,.88)'; rundRect(bx - 6, by - 13, tw + 12, 20, 5); ctx.fill();
        ctx.strokeStyle = p.klass ? f : 'rgba(130,153,150,.45)'; ctx.lineWidth = 1; ctx.stroke();
        ctx.fillStyle = p.klass ? f : 'rgba(227,236,234,.92)'; ctx.fillText(t, bx, by + 1);
      }
      ctx.globalAlpha = 1;
    }
    // Lupe
    if (maus.an && fein) {
      ctx.strokeStyle = 'rgba(227,236,234,.16)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(maus.x, maus.y, 150, 0, 7); ctx.stroke();
    }
  }

  function ziel([x, y], f, name, sub, n, oben) {
    ctx.save();
    ctx.strokeStyle = f; ctx.lineWidth = 1.2; ctx.fillStyle = 'rgba(14,26,29,.9)';
    rundRect(x - 13, y - 13, 26, 26, 6); ctx.fill(); ctx.stroke();
    ctx.fillStyle = f;
    if (oben) { ctx.beginPath(); ctx.arc(x - 3, y + 2, 4.5, 0, 7); ctx.arc(x + 3.5, y + 1, 5.5, 0, 7); ctx.fill(); }
    else { ctx.fillRect(x - 6, y - 6, 12, 3); ctx.fillRect(x - 6, y - 1, 12, 3); ctx.fillRect(x - 6, y + 4, 12, 3); }
    ctx.textAlign = 'right';
    ctx.font = '600 13px "Raetis Grotesk", system-ui, sans-serif'; ctx.fillStyle = 'rgba(227,236,234,.92)';
    const ty = oben ? y - 30 : y + 40;
    ctx.fillText(name, x + 13, ty);
    ctx.font = '500 12px "Raetis Mono", ui-monospace, monospace'; ctx.fillStyle = f;
    ctx.fillText(sub + '  ' + String(n).padStart(3, '0'), x + 13, ty + 17);
    ctx.restore();
  }

  function schleife(t) {
    if (!laeuft) return;
    const dt = Math.min(0.05, (t - letzt) / 1000 || 0.016); letzt = t;
    schritt(dt); zeichne();
    requestAnimationFrame(schleife);
  }
  function an() { if (laeuft || ruhig) return; laeuft = true; letzt = performance.now(); requestAnimationFrame(schleife); }
  function aus() { laeuft = false; }

  init();
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(() => { if (ruhig) zeichne(); });
  if (ruhig) { zeichne(); addEventListener('resize', () => { init(); zeichne(); }); return; }
  let rz; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(init, 150); });
  const huelle = cv.parentElement;
  if (fein) {
    huelle.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); maus.x = e.clientX - r.left; maus.y = e.clientY - r.top; maus.an = maus.x > (mobil ? 0 : geom.x0 - 60); });
    huelle.addEventListener('pointerleave', () => { maus.an = false; });
  }
  new IntersectionObserver(es => { sichtbar = es[0].isIntersecting; sichtbar && !document.hidden ? an() : aus(); }).observe(cv);
  document.addEventListener('visibilitychange', () => { document.hidden ? aus() : sichtbar && an(); });
  an();
}
