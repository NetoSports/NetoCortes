// KIT de vídeo do Neto Cortes · peças prontas pra não reescrever cada filme.
// Um filme = filme.json (roteiro visual declarado) + timeline.json (narração/âncoras) + tema.js (marca) + cenas.js (só o
// que for novo). `py cortes.py filme preparar <pasta>` copia este arquivo, a marca e as fontes pra pasta do filme.
//
// Contrato com o render (lemo-opuscar core/render/video.mjs): window.READY, window.DUR, window.render(t) (async).
// Tempos no filme.json aceitam número (s) ou nome de âncora do timeline ("f1_area", "f1_area+0.4", "linha:05", "fim:05").
// Coordenadas: tela 1080x1920; desenhos sobre filmagem usam o quadro de origem (1080x1920) e acompanham zoom/punch.
(function () {
  "use strict";
  const W = window.innerWidth || 1080, H = window.innerHeight || 1920, S = W / 1080;
  const cv = document.getElementById("c") || document.body.appendChild(document.createElement("canvas"));
  cv.width = W; cv.height = H; cv.style.display = "block";
  const g = cv.getContext("2d");
  const OFF = document.createElement("canvas"); OFF.width = W; OFF.height = H; const o = OFF.getContext("2d");
  const Q = new URLSearchParams(location.search);
  const LIMPO = Q.has("limpo"), REAL = Q.has("real");

  // ------------------------------------------------------------------ matemática
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const lerp = (a, b, x) => a + (b - a) * x;
  const eo = x => 1 - Math.pow(1 - x, 3);
  const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
  const back = (x, s = 1.7) => x <= 0 ? 0 : 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);
  const bez = (a, b, c, x) => (1 - x) * (1 - x) * a + 2 * (1 - x) * x * b + x * x * c;
  function rnd(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function keys(t, ks) { // [[t, v...]] suave
    if (t <= ks[0][0]) return ks[0].slice(1);
    for (let i = 1; i < ks.length; i++) if (t <= ks[i][0]) { const x = eio(seg(t, ks[i - 1][0], ks[i][0])); return ks[i].slice(1).map((v, k) => lerp(ks[i - 1][k + 1], v, x)); }
    return ks[ks.length - 1].slice(1);
  }

  // ------------------------------------------------------------------ estado do filme
  const K = { g, o, OFF, W, H, S, LIMPO, REAL, Q, clamp, seg, lerp, eo, eio, back, bez, rnd, keys, IMG: {}, CENAS: {} };
  let A = {}, L = {}, LEG = [], F = {}, M = null, C = {};

  // tempo: número, "ancora", "ancora+0.3", "linha:05" (início da fala 05), "fim:05"
  function T(x) {
    if (x === undefined || x === null) return null;
    if (typeof x === "number") return x;
    const m = String(x).match(/^([a-z]+:)?([\w.]+?)([+-][\d.]+)?$/i);
    if (!m) throw new Error("tempo inválido: " + x);
    let v;
    if (m[1] === "linha:") v = L[m[2]][0]; else if (m[1] === "fim:") v = L[m[2]][1];
    else if (/^[\d.]+$/.test(m[2])) v = parseFloat(m[2]); else { v = A[m[2]]; if (v === undefined) throw new Error("âncora não existe: " + m[2]); }
    return v + (m[3] ? parseFloat(m[3]) : 0);
  }
  K.T = T;
  const cor = (c) => !c ? C.texto : (C[c] || c);
  K.cor = cor;

  // fontes do kit (copiadas pra pasta do filme em fontes/)
  const FONTES = [["BC", "barlow-condensed", [["600", "normal"], ["700", "normal"], ["800", "italic"], ["900", "italic"]]],
                  ["IN", "inter", [["900", "normal"]]], ["BA", "barlow", [["500", "normal"], ["700", "normal"]]]];
  (function () {
    let css = "";
    for (const [fam, arq, pesos] of FONTES) for (const [w, st] of pesos) {
      css += `@font-face{font-family:"${fam}";src:url(fontes/${arq}-latin-${w}-${st}.woff2) format("woff2");font-weight:${w};font-style:${st};unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2190-21FF,U+25A0-25FF;}`;
      css += `@font-face{font-family:"${fam}";src:url(fontes/${arq}-latin-ext-${w}-${st}.woff2) format("woff2");font-weight:${w};font-style:${st};unicode-range:U+0100-024F;}`;
    }
    const s = document.createElement("style"); s.textContent = css + "html,body{margin:0;background:#000;overflow:hidden}"; document.head.appendChild(s);
  })();
  // atalhos de fonte (use no filme.json: "fonte": "titulo")
  K.FT = { rotulo: '700 40px "BC"', sub: '600 34px "BC"', corpo: '600 38px "BC"', nome: 'italic 900 70px "BC"', grande: 'italic 900 110px "BC"',
           titulo: 'italic 900 150px "BC"', numero: 'italic 900 300px "BC"', enorme: 'italic 900 420px "BC"', frase: '900 110px "IN"', fraseP: '900 84px "IN"' };
  const fonte = (f) => K.FT[f] || f || K.FT.corpo;

  function carrega(src) { return new Promise((ok, erro) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => erro(new Error("não carregou " + src)); i.src = src; }); }
  K.carrega = carrega;

  K.iniciar = async function (extra = {}) {
    F = await fetch("filme.json").then(r => r.json());
    const tl = await fetch("timeline.json").then(r => r.json());
    A = tl.ancoras; L = A.linhas || {}; LEG = tl.legendas || [];
    K.A = A; K.L = L; K.LEG = LEG; K.F = F;
    M = window.MARCA || window.TNS || window.T433; if (!M) throw new Error("falta tema.js da marca");
    const c = M.COR;
    C = K.C = { base: c.slate, baseEsc: c.slateEsc, apoio: c.titanio, destaque: c.lima, texto: c.branco, card: "rgba(14,17,22,.9)", preto: "#080C0E",
                apoioT: "rgba(" + hexRgb(c.titanio) + ",.75)", ...(F.cores || {}) };
    for (const [k, v] of Object.entries({ ...(F.imagens || {}), ...extra })) K.IMG[k] = await carrega(v);
    for (const f of Object.values(K.FT)) await document.fonts.load(f, "AÇÃÉÍÓÚšćğ0123");
    window.DUR = A.dur;
    // fatos derivados
    K.CORTES = (F.cortes || []).map(T);
    K.CONGELAS = (F.filmagem || []).filter(s => s.congela).map(s => T(s.de));
    window.READY = true;
  };
  function hexRgb(h) { h = h.replace("#", ""); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)).join(","); }

  // ------------------------------------------------------------------ peças de desenho
  K.texto = function (txt, x, y, f, c, prog = 1, al = "left", ctx = g) {
    if (prog <= 0) return; ctx.save(); ctx.font = fonte(f); ctx.textAlign = al;
    const w = ctx.measureText(txt).width, x0 = al === "center" ? x - w / 2 : al === "right" ? x - w : x;
    ctx.beginPath(); ctx.rect(x0 - 12, y - 500, (w + 24) * eo(clamp(prog)), 620); ctx.clip(); ctx.fillStyle = cor(c); ctx.fillText(txt, x, y); ctx.restore();
  };
  K.etiqueta = function (x, y, txt, sub, c, prog, ctx = g) {
    if (prog <= 0) return; c = cor(c || "destaque");
    ctx.save(); ctx.font = '900 46px "IN"'; const w1 = ctx.measureText(txt).width; ctx.font = '700 24px "BC"'; const w2 = sub ? ctx.measureText(sub).width + sub.length * 2 : 0;
    const w = Math.max(w1, w2) + 52, h = sub ? 104 : 72, rev = eo(clamp(prog / .6));
    ctx.beginPath(); ctx.rect(x, y, w * rev, h); ctx.clip();
    ctx.fillStyle = C.card; ctx.fillRect(x, y, w, h); ctx.fillStyle = c; ctx.fillRect(x, y, 10, h);
    ctx.fillStyle = C.texto; ctx.font = '900 46px "IN"'; ctx.textBaseline = "top"; ctx.fillText(txt, x + 30, y + 13);
    if (sub) { ctx.fillStyle = c; ctx.font = '700 24px "BC"'; ctx.letterSpacing = "2px"; ctx.fillText(sub, x + 30, y + 67); }
    ctx.restore();
  };
  K.tag = function (x, y, txt, c, prog, ctx = g, tam = 104) { // número grande num bloco (ex.: "≈ 23 M")
    const pr = back(clamp(prog)); if (pr <= 0) return; c = cor(c || "destaque");
    ctx.save(); ctx.translate(x, y); ctx.scale(pr, pr); ctx.rotate(-.05); ctx.font = `italic 900 ${tam}px "BC"`;
    const w = ctx.measureText(txt).width + 60; ctx.fillStyle = C.preto; ctx.fillRect(-w / 2, -tam * .64, w, tam * 1.16); ctx.fillStyle = c; ctx.fillRect(-w / 2, tam * .42, w, 10);
    ctx.textAlign = "center"; ctx.fillStyle = c; ctx.fillText(txt, 0, tam * .29); ctx.restore();
  };
  K.marcador = function (ctx, pts, prog, c, w = 10, tracejado = false, ponta = true) {
    if (prog <= 0) return; c = cor(c || "destaque");
    const r = rnd(pts.length * 13), P = pts.map((p, i) => [p[0] + (i && i < pts.length - 1 ? (r() - .5) * 4 : 0), p[1] + (i && i < pts.length - 1 ? (r() - .5) * 4 : 0)]);
    let tot = 0; const ds = [0]; for (let i = 1; i < P.length; i++) { tot += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); ds.push(tot); }
    const alvo = tot * clamp(prog), parc = [P[0]];
    for (let i = 1; i < P.length; i++) { if (ds[i] <= alvo) parc.push(P[i]); else { const x = (alvo - ds[i - 1]) / (ds[i] - ds[i - 1]); parc.push([lerp(P[i - 1][0], P[i][0], x), lerp(P[i - 1][1], P[i][1], x)]); break; } }
    const traca = (lw, st, blur) => { ctx.beginPath(); parc.forEach((p, i) => i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])); ctx.lineWidth = lw; ctx.strokeStyle = st; ctx.shadowBlur = blur; ctx.shadowColor = c; ctx.stroke(); ctx.shadowBlur = 0; };
    ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round"; ctx.setLineDash(tracejado ? [w * 2.2, w * 1.6] : []);
    traca(w + 6, "rgba(0,0,0,.55)", 0); traca(w, c, 18); traca(w * .28, "rgba(255,255,255,.85)", 0); ctx.setLineDash([]);
    if (ponta && prog > .9) {
      const a = parc[parc.length - 2] || parc[0], b = parc[parc.length - 1], ang = Math.atan2(b[1] - a[1], b[0] - a[0]), s = back(seg(prog, .9, 1)) * w * 2.6;
      ctx.translate(b[0], b[1]); ctx.rotate(ang); ctx.beginPath(); ctx.moveTo(s * .9, 0); ctx.lineTo(-s * .6, s * .65); ctx.lineTo(-s * .6, -s * .65); ctx.closePath();
      ctx.fillStyle = "rgba(0,0,0,.55)"; ctx.fill(); ctx.scale(.8, .8); ctx.fillStyle = c; ctx.fill();
    }
    ctx.restore();
  };
  K.curva = (a, ctrl, b, n = 20) => { const p = []; for (let i = 0; i <= n; i++) { const x = i / n; p.push([bez(a[0], ctrl[0], b[0], x), bez(a[1], ctrl[1], b[1], x)]); } return p; };
  K.anel = function (ctx, x, y, r, prog, c, t) {
    if (prog <= 0) return; c = cor(c || "destaque");
    const arco = (lw, st, blur) => { ctx.strokeStyle = st; ctx.lineWidth = lw; ctx.shadowColor = c; ctx.shadowBlur = blur; ctx.beginPath(); ctx.ellipse(x, y, r, r * .36, 0, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * clamp(prog)); ctx.stroke(); };
    ctx.save(); ctx.lineCap = "round"; arco(12, "rgba(0,0,0,.5)", 0); arco(7, c, 16);
    ctx.shadowBlur = 0; ctx.setLineDash([14, 12]); ctx.lineDashOffset = -t * 60; ctx.lineWidth = 3; ctx.globalAlpha = .8 * clamp(prog * 2 - 1);
    ctx.beginPath(); ctx.ellipse(x, y, r * 1.32, r * .36 * 1.32, 0, 0, 7); ctx.stroke(); ctx.restore();
  };
  K.feixe = function (ctx, x, y, h, a, c) { if (a <= 0) return; c = cor(c || "destaque"); const gr = ctx.createLinearGradient(0, y - h, 0, y); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, c); ctx.save(); ctx.globalAlpha = a * .28; ctx.fillStyle = gr; ctx.fillRect(x - 26, y - h, 52, h); ctx.restore(); };
  K.mancha = function (ctx, x, y, rx, ry, prog, c) { if (prog <= 0) return; c = cor(c || "destaque"); ctx.save(); ctx.globalAlpha = .34 * clamp(prog); ctx.fillStyle = c; ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, 7); ctx.fill(); ctx.globalAlpha = clamp(prog); ctx.setLineDash([10, 8]); ctx.strokeStyle = c; ctx.lineWidth = 4; ctx.stroke(); ctx.restore(); };
  K.holofote = function (f) { if (!f || f.a <= 0) return; g.save(); g.globalAlpha = f.a; g.fillStyle = "rgba(0,0,0,.55)"; g.beginPath(); g.rect(0, 0, 1080, 1920); g.moveTo(f.x + f.rx, f.y); g.ellipse(f.x, f.y, f.rx, f.ry, 0, 0, Math.PI * 2); g.fill("evenodd"); g.restore(); };
  K.flash = function (t, t0, dur = .12, a = .6) { const x = 1 - seg(t, t0, t0 + dur); if (t < t0 || x <= 0) return; g.fillStyle = `rgba(255,255,255,${a * x})`; g.fillRect(0, 0, 1080, 1920); };
  K.foto = function (img, x, y, h, prog, filtro = "saturate(.9) contrast(1.05)") {
    if (prog <= 0 || !img) return; const w = img.width * h / img.height;
    g.save(); g.globalAlpha = clamp(prog * 1.5); g.filter = filtro; g.drawImage(img, x + (1 - eo(clamp(prog))) * 120, y, w, h); g.restore();
  };
  K.fotoBaixo = function (img, y0, prog) { // foto larga ocupando a parte de baixo, com degradê pro fundo
    if (prog <= 0 || !img) return; const w = 1350, h = w * img.height / img.width;
    g.save(); g.globalAlpha = clamp(prog * 1.4); g.drawImage(img, -135, y0 + (1 - eo(clamp(prog))) * 80, w, h);
    const gr = g.createLinearGradient(0, y0, 0, y0 + 260); gr.addColorStop(0, C.base); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(0, y0 - 2, 1080, 262); g.restore();
  };
  K.creditoVertical = function (txt, x = 1040, y = 1700) { g.save(); g.translate(x, y); g.rotate(-Math.PI / 2); g.font = '600 22px "BC"'; g.letterSpacing = "2px"; g.fillStyle = C.apoioT; g.fillText(txt, 0, 0); g.restore(); };

  // ------------------------------------------------------------------ embalagem: placar, selo, relógio, wipe, legenda
  // filme.json "placar": {"casa":"REAL MADRID","fora":"PSV","estados":[[tempo, casa, fora, "minuto"], ...]} (ordem crescente)
  K.placarDe = function (t) { const e = (F.placar && F.placar.estados) || []; let s = e[0] || [0, 0, 0, ""]; for (const x of e) if (t >= T(x[0])) s = x; return s; };
  K.placar = function (t) {
    if (!F.placar) return; const p = F.placar, [, a, b, m] = K.placarDe(t);
    g.save(); g.textBaseline = "middle"; g.font = '700 44px "BC"';
    const wc = g.measureText(p.casa).width, wf = g.measureText(p.fora).width, x1 = 50 + 22 + wc + 22, x2 = x1 + 116, x3 = x2 + 22 + wf + 22;
    g.fillStyle = C.preto; g.fillRect(50, 60, x3 - 50, 92); g.fillStyle = C.texto; g.textAlign = "left"; g.fillText(p.casa, 72, 106);
    g.fillStyle = C.destaque; g.fillRect(x1, 60, 116, 92);
    let fl = 0; const es = p.estados || [];
    for (let i = 1; i < es.length; i++) { if (es[i][1] === es[i - 1][1] && es[i][2] === es[i - 1][2]) continue; const v = T(es[i][0]); if (t >= v) fl = Math.max(fl, 1 - seg(t, v, v + .5)); }
    g.fillStyle = C.preto; g.font = 'italic 900 62px "BC"'; g.textAlign = "center"; g.fillText(`${a}–${b}`, x1 + 58, 108);
    if (fl > 0) { g.fillStyle = `rgba(255,255,255,${fl * .8})`; g.fillRect(x1, 60, 116, 92); }
    g.fillStyle = C.apoio; g.font = '700 44px "BC"'; g.textAlign = "left"; g.fillText(p.fora, x2 + 22, 106);
    if (m) { g.fillStyle = "rgba(8,12,14,.9)"; g.fillRect(x3, 60, 104, 92); g.fillStyle = C.texto; g.font = 'italic 800 46px "BC"'; g.textAlign = "center"; g.fillText(m, x3 + 52, 108); }
    g.restore();
  };
  K.selo = function (t, modo) {
    const nome = F.programa; if (!nome) return;
    g.save(); g.textBaseline = "middle"; g.font = 'italic 900 46px "BC"'; const w = Math.max(290, g.measureText(nome).width + 36), x = 1030 - w;
    g.fillStyle = C.destaque; g.fillRect(x, 60, w, 58); g.fillStyle = C.preto; g.textAlign = "left"; g.fillText(nome, x + 18, 91);
    if (modo) {
      g.fillStyle = C.preto; g.fillRect(x, 118, w, 40); const c = modo === "AO VIVO" ? "#FF3B30" : modo === "REPLAY" ? C.apoio : C.destaque;
      if (modo === "AO VIVO") { g.fillStyle = c; g.globalAlpha = .55 + .45 * Math.abs(Math.sin(t * 4)); g.beginPath(); g.arc(x + 24, 138, 8, 0, 7); g.fill(); g.globalAlpha = 1; } else { g.fillStyle = c; g.fillRect(x + 16, 131, 14, 14); }
      g.fillStyle = c; g.font = '700 30px "BC"'; g.letterSpacing = "4px"; g.fillText(modo, x + 44, 139);
    }
    g.restore();
  };
  K.relogio = function (s) {
    if (!s || (!s.congela && !s.volta && !s.lento)) return;
    const min = s.minuto || "";
    const txt = s.volta ? `◀◀  ${min}` : s.congela ? `❚❚  ${min}  CONGELADO` : `▶ ½  ${min}  CÂMERA LENTA`;
    g.save(); g.font = '700 30px "BC"'; g.letterSpacing = "2px"; const w = g.measureText(txt).width + 36;
    g.fillStyle = C.card; g.fillRect(50, 168, w, 50); g.fillStyle = C.texto; g.textBaseline = "middle"; g.fillText(txt, 68, 194); g.restore();
  };
  K.rebobina = function (x) {
    g.save(); g.fillStyle = "rgba(255,255,255,.55)";
    for (let i = 0; i < 4; i++) g.fillRect(0, (i * 517 + x * 2400) % 1920, 1080, 6 + i * 3);
    g.font = 'italic 900 150px "BC"'; g.textAlign = "center"; g.fillStyle = "rgba(255,255,255,.92)"; g.fillText("◀◀", 540, 900);
    g.font = '700 46px "BC"'; g.letterSpacing = "10px"; g.fillText("VOLTANDO", 540, 980); g.restore();
  };
  K.wipe = function (t, tc) {
    const x = seg(t, tc - .17, tc + .17); if (x <= 0 || x >= 1) return;
    g.save(); g.translate(lerp(-700, 1780, eio(x)), 960); g.rotate(-.32);
    g.fillStyle = C.preto; g.fillRect(-330, -1400, 660, 2800); g.fillStyle = C.destaque; g.fillRect(-290, -1400, 580, 2800);
    if (F.marcaWipe) { g.fillStyle = C.preto; g.font = 'italic 900 120px "BC"'; g.textAlign = "center"; g.rotate(Math.PI / 2); g.fillText(F.marcaWipe, 0, 40); }
    g.restore();
  };
  // legenda palavra a palavra; cores das palavras vêm do timeline ("amarelo"/"destaque" = cor de destaque, "ciano"/"apoio" = apoio)
  K.legenda = function (t, y = 1470) {
    if ((A.sem_legenda || []).some(([a, b]) => t >= a && t < b)) return;  // ex.: overlay de inscrição da abertura da marca
    const b = LEG.find(x => t >= x.t0 - .02 && t < x.t1); if (!b) return;
    g.save(); g.font = 'italic 900 70px "BC"'; g.textBaseline = "middle";
    const ws = b.palavras.map(p => p.txt.toUpperCase()), larg = ws.map(w => g.measureText(w).width), esp = 18;
    const tot = larg.reduce((a, x) => a + x, 0) + esp * (ws.length - 1), x0 = 540 - tot / 2, ent = eo(seg(t, b.t0 - .02, b.t0 + .12));
    g.fillStyle = `rgba(14,17,22,${.72 * ent})`; g.fillRect(x0 - 34, y - 56, tot + 68, 112); g.fillStyle = C.destaque; g.fillRect(x0 - 34, y + 52, (tot + 68) * ent, 5);
    let x = x0;
    b.palavras.forEach((p, i) => {
      const dita = t >= p.t0 - .03, pc = { amarelo: C.destaque, destaque: C.destaque, ciano: C.apoio, apoio: C.apoio, vermelho: C.destaque }[p.cor] || C.texto;
      g.fillStyle = dita ? pc : "rgba(255,255,255,.38)"; const pop = dita ? 1 + .1 * (1 - seg(t, p.t0, p.t0 + .14)) : 1;
      g.save(); g.translate(x + larg[i] / 2, y); g.scale(pop, pop); g.textAlign = "center"; g.fillText(ws[i], 0, 4); g.restore(); x += larg[i] + esp;
    });
    g.restore();
  };
  K.grao = function (t) { g.save(); g.globalAlpha = .05; const r = rnd(Math.floor(t * 30)); g.fillStyle = "#fff"; for (let i = 0; i < 260; i++) g.fillRect(r() * 1080, r() * 1920, 2, 2); g.restore(); };
  K.fundo = (t, tipo = "cetim", opc) => M.fundo(g, t, tipo, opc);

  // ------------------------------------------------------------------ filmagem real (quadros em <cam>/NNNN.jpg, 30 fps)
  const CACHE = new Map();
  K.quadroReal = function (cam, n) {
    n = Math.max(1, Math.round(n)); const k = cam + "/" + n; if (CACHE.has(k)) return CACHE.get(k);
    const p = carrega(`${cam}/${String(n).padStart(4, "0")}.jpg`); CACHE.set(k, p); if (CACHE.size > 160) CACHE.delete(CACHE.keys().next().value); return p;
  };
  // filme.json "filmagem": trechos em ordem: {de, ate, cam, f: n | [n0, n1] | "seq:NOME", congela, volta, lento, modo, z, fx, fy, minuto}
  // "sequencias": {"GOL": [[202,214],[226,262]]} (pula quadros que não interessam)
  function seqF(lista, u) { const fl = []; for (const [a, b] of lista) for (let i = a; i <= b; i++) fl.push(i); const x = clamp(u) * (fl.length - 1), i = Math.floor(x); return fl[i] + (i + 1 < fl.length && fl[i + 1] - fl[i] === 1 ? x - i : 0); }
  K.estadoFilmagem = function (t) {
    const tr = (F.filmagem || []).find(s => t >= T(s.de) && t < T(s.ate)); if (!tr) return null;
    const de = T(tr.de), ate = T(tr.ate), u = tr.volta ? eio(seg(t, de, ate)) : seg(t, de, ate);
    let f;
    if (typeof tr.f === "number") f = tr.f;
    else if (typeof tr.f === "string" && tr.f.startsWith("seq:")) f = seqF(F.sequencias[tr.f.slice(4)], tr.u ? lerp(tr.u[0], tr.u[1], u) : u);
    else f = lerp(tr.f[0], tr.f[1], u);
    const vz = tr.vista ? keys(t, tr.vista.map(k => [T(k[0]), k[1], k[2], k[3]])) : [tr.z || 1, tr.fx || 540, tr.fy || 960];
    return { cam: tr.cam, f, congela: tr.congela ? de : null, volta: tr.volta ? seg(t, de, ate) : 0, lento: !!tr.lento, modo: tr.modo || (tr.congela || tr.volta || tr.lento ? "ANÁLISE" : "AO VIVO"),
             z: vz[0], fx: vz[1], fy: vz[2], minuto: tr.minuto || F.minuto || "", credito: (F.creditos || {})[tr.cam], tr };
  };
  K.desenhaFilmagem = async function (t, s, desenhos) {
    const f0 = Math.floor(s.f), fr = s.f - f0;
    const [i0, i1] = await Promise.all([K.quadroReal(s.cam, f0), fr > .05 ? K.quadroReal(s.cam, f0 + 1) : null]);
    o.setTransform(S, 0, 0, S, 0, 0); o.fillStyle = "#000"; o.fillRect(0, 0, 1080, 1920);
    const k = s.congela !== null ? 1 + .035 * (1 - eo(seg(t, s.congela, s.congela + .35))) + .012 * seg(t, s.congela, s.congela + 3) : 1;
    o.save(); o.translate(540, 960); o.scale(s.z * k, s.z * k); o.translate(-s.fx, -s.fy);
    if (s.volta > 0) o.translate((rnd(Math.floor(t * 30))() - .5) * 26, 0);
    o.filter = "saturate(.92) contrast(1.04) brightness(.97)"; o.drawImage(i0, 0, 0, 1080, 1920);
    if (i1) { o.globalAlpha = fr; o.drawImage(i1, 0, 0, 1080, 1920); o.globalAlpha = 1; }
    o.filter = "none"; if (desenhos) desenhos(o, t, s); o.restore();
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); if (s.congela !== null) g.filter = "saturate(.58) brightness(.94) contrast(1.06)";
    g.drawImage(OFF, 0, 0); g.filter = "none"; if (s.congela !== null) { g.fillStyle = "rgba(40,60,90,.12)"; g.fillRect(0, 0, W, H); } g.restore();
    g.setTransform(S, 0, 0, S, 0, 0);
  };
  // desenhos declarados no filme.json "desenhos": [{de, ate, tipo: anel|seta|curva|mancha|feixe|etiqueta|tag|holofote, ...}]
  // anel {x,y,r} · seta {pts, tracejado} · curva {a, ctrl, b, tracejado} · mancha {x,y,rx,ry} · etiqueta {txt, sub, x?, y?} (tela)
  // tag {txt, x, y} (tela) · holofote {x,y,rx,ry} (tela). "entra": segundos da animação de entrada (padrão .5). "cor": destaque|apoio|#hex
  function progDe(d, t) { const de = T(d.de), ate = T(d.ate), e = d.entra || .5; return eo(seg(t, de, de + e)) * (1 - seg(t, ate - .2, ate)); }
  K.desenhosNoQuadro = function (ctx, t) {
    for (const d of (F.desenhos || [])) {
      if (t < T(d.de) || t >= T(d.ate)) continue; const p = progDe(d, t);
      if (d.tipo === "anel") K.anel(ctx, d.x, d.y, d.r || 100, p, d.cor, t);
      else if (d.tipo === "seta") K.marcador(ctx, d.pts, p, d.cor, d.w || 9, !!d.tracejado);
      else if (d.tipo === "curva") K.marcador(ctx, K.curva(d.a, d.ctrl, d.b), p, d.cor, d.w || 10, d.tracejado !== false);
      else if (d.tipo === "mancha") K.mancha(ctx, d.x, d.y, d.rx || 40, d.ry || 30, p, d.cor);
      else if (d.tipo === "feixe") K.feixe(ctx, d.x, d.y, d.h || 300, p, d.cor);
    }
  };
  K.desenhosNaTela = function (t) {
    for (const d of (F.desenhos || [])) {
      if (t < T(d.de) || t >= T(d.ate)) continue; const p = progDe(d, t);
      if (d.tipo === "etiqueta" && !LIMPO) K.etiqueta(d.x || 60, d.y || 300, d.txt, d.sub, d.cor, seg(t, T(d.de), T(d.de) + (d.entra || .6)) * (1 - seg(t, T(d.ate) - .15, T(d.ate))));
      else if (d.tipo === "tag" && !LIMPO) K.tag(d.x, d.y, d.txt, d.cor, seg(t, T(d.de), T(d.de) + .35) * (1 - seg(t, T(d.ate) - .1, T(d.ate))));
      else if (d.tipo === "holofote") K.holofote({ x: d.x, y: d.y, rx: d.rx || 340, ry: d.ry || 400, a: p });
    }
  };

  // ------------------------------------------------------------------ cartões (telas de lousa) declarados
  // filme.json "cenas": [{de, ate, tipo: "cartao", fundo: "cetim"|"campo"|..., itens: [...]}]
  // item: {txt, x, y, fonte, cor, em, al} · {img, x, y, h, em} · {imgBaixo, y, em} · {escudo, x, y, tam, em}
  //       {bloco: true, x, y, w, h, cor, em} (cartão com barra) · {credito} · {lista: [[min, nome, nota, em, cor?]], y0, passo}
  //       {circulo: [x, y, rx, ry], em} (marcador à mão) · {numero, x, y, em, fonte} (entra com "pulo")
  K.cartao = function (t, cena) {
    K.fundo(t, cena.fundo || "cetim", cena.lima ? { lima: cena.lima } : undefined);
    for (const it of (cena.itens || [])) {
      const em = T(it.em ?? cena.de), dur = it.dur || .5, p = seg(t, em, em + dur);
      if (it.ate !== undefined && t >= T(it.ate)) continue;
      if (it.bloco) { if (p > 0) { g.fillStyle = C.card; g.fillRect(it.x, it.y, it.w * eo(p), it.h); g.fillStyle = cor(it.cor || "destaque"); g.fillRect(it.x, it.y, 10, it.h); } }
      else if (it.numero !== undefined) { const s = back(p); if (s > 0) { g.save(); g.translate(it.x, it.y); g.scale(s, s); g.font = fonte(it.fonte || "numero"); g.textAlign = it.al || "center"; g.fillStyle = cor(it.cor || "destaque"); g.fillText(it.numero, 0, 0); g.restore(); } }
      else if (it.img) K.foto(K.IMG[it.img], it.x, it.y, it.h, p, it.filtro);
      else if (it.imgBaixo) K.fotoBaixo(K.IMG[it.imgBaixo], it.y, p);
      else if (it.escudo) { if (p > 0) { const im = K.IMG[it.escudo]; g.save(); g.globalAlpha = p; g.drawImage(im, it.x, it.y, it.tam, it.tam * im.height / im.width); g.restore(); } }
      else if (it.credito) { if (p > 0) K.creditoVertical(it.credito, it.x, it.y); }
      else if (it.circulo) { const [x, y, rx, ry] = it.circulo, pts = []; for (let i = 0; i <= 40; i++) { const a = -Math.PI * .6 + Math.PI * 2.05 * i / 40; pts.push([x + Math.cos(a) * rx, y + Math.sin(a) * ry]); } K.marcador(g, pts, eo(p), it.cor || "destaque", 7, false, false); }
      else if (it.lista) {
        it.lista.forEach(([m, n, nota, e, c], i) => {
          const y = (it.y0 || 540) + i * (it.passo || 150), te = T(e), pr = seg(t, te, te + .45); if (pr <= 0) return;
          g.fillStyle = "rgba(255,255,255,.12)"; g.fillRect(90, y + 140, 900 * eo(pr), 2);
          K.texto(m, 90, y + 110, "grande", c === "destaque" ? "destaque" : C.apoio, pr);
          K.texto(n, 300, y + 72, "nome", c || "texto", seg(t, te + .1, te + .5));
          if (nota) K.texto(nota, 300, y + 124, "corpo", "apoioT", seg(t, te + .25, te + .7));
        });
      }
      else if (it.txt !== undefined) K.texto(it.txt, it.x ?? 90, it.y, it.fonte || "corpo", it.cor || "texto", p, it.al || "left");
    }
  };
  // chamada final por cima do vídeo: filme.json "cta": {de, linhas: [[txt, em, cor]], botao: [txt, em], arroba: [txt, em]}
  K.cta = function (t) {
    const c = F.cta; if (!c || t < T(c.de)) return; const a = seg(t, T(c.de), T(c.de) + .4);
    g.save(); g.fillStyle = `rgba(14,17,22,${.84 * a})`; g.fillRect(0, 1180, 1080, 420); g.restore();
    (c.linhas || []).forEach(([txt, em, cr], i) => K.texto(txt, 540, 1300 + i * 100, "fraseP", cr || "texto", seg(t, T(em), T(em) + .4), "center"));
    if (c.botao) { const s = back(seg(t, T(c.botao[1]), T(c.botao[1]) + .3)); if (s > 0) { g.save(); g.translate(540, 1510); g.scale(s, s); g.fillStyle = C.destaque; g.fillRect(-250, -46, 500, 80); g.fillStyle = C.preto; g.font = 'italic 900 62px "BC"'; g.textAlign = "center"; g.fillText(c.botao[0], 0, 16); g.restore(); } }
    if (c.arroba) { const s = back(seg(t, T(c.arroba[1]), T(c.arroba[1]) + .3)); if (s > 0) { g.save(); g.translate(540, 1620); g.scale(s, s); g.fillStyle = C.preto; g.fillRect(-270, -38, 540, 64); g.fillStyle = C.texto; g.font = '700 40px "BA"'; g.textAlign = "center"; g.fillText(c.arroba[0], 0, 8); g.restore(); } }
  };

  // ------------------------------------------------------------------ render padrão
  // filme.json "cenas" define o que aparece em cada intervalo: tipo "cartao" (declarado), "filmagem" (usa "filmagem"/"desenhos"),
  // ou o nome de uma função registrada em cenas.js com K.cena("nome", async (t, cena) => {...}).
  K.cena = (nome, fn) => { K.CENAS[nome] = fn; };
  K.cenaEm = (t) => (F.cenas || []).find(c => t >= T(c.de) && t < T(c.ate)) || (F.cenas || [])[F.cenas.length - 1];
  window.render = async function (t) {
    g.setTransform(S, 0, 0, S, 0, 0); g.filter = "none"; g.globalAlpha = 1;
    const cena = K.cenaEm(t); let modo = cena.modo || "ANÁLISE", s = null;
    if (cena.tipo === "filmagem") {
      s = K.estadoFilmagem(t);
      if (s) { await K.desenhaFilmagem(t, s, (ctx) => K.desenhosNoQuadro(ctx, t)); modo = s.modo; }
      else K.fundo(t, "cetim");
      K.desenhosNaTela(t);
      if (s && s.volta > 0) K.rebobina(s.volta);
      if (s && s.congela !== null) K.flash(t, s.congela, .1, .55);
      K.relogio(s);
      if (s && s.credito) { g.save(); g.font = '700 23px "BC"'; g.letterSpacing = "2px"; g.fillStyle = C.apoioT; g.fillText(s.credito, 50, 252); g.restore(); }
    } else if (cena.tipo === "cartao") K.cartao(t, cena);
    else if (K.CENAS[cena.tipo]) await K.CENAS[cena.tipo](t, cena);
    g.setTransform(S, 0, 0, S, 0, 0);
    if (cena.semPlacar !== true) K.placar(t);
    K.selo(t, modo);
    if (!LIMPO && cena.legenda !== false) K.legenda(t, cena.legendaY || F.legendaY || 1470);
    K.cta(t);
    for (const tc of K.CORTES) K.wipe(t, tc);
    for (const x of (F.flashes || [])) K.flash(t, T(x), .18, .6);
    K.grao(t);
  };
  window.K = K;
})();
