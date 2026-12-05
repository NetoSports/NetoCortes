// Moldura do "433 DADOS": estádio ilustrado em código (nosso), na paleta 433.
//   Moldura.rodape(g, t)                 arquibancadas + gramado em perspectiva + torcida em silhueta (anima)
//   Moldura.topo(g, t, tela)             cobertura metálica + telão de LED que reage ao vídeo
//     tela = { modo: "logo" | "numero" | "texto" | "pergunta", valor: "162", desde: t0 }
// g já em coordenadas 1080x1920. Determinístico (função pura de t).
(function () {
  "use strict";
  const C = T433.COR;
  const SL = "#1E2227", SLE = "#14171B", SLC = "#2B3036", SLM = "#363C44", TIT = C.titanio, TITC = C.titanioClaro, BR = C.branco, LIMA = C.lima;
  const rnd = (seed) => { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const eo = x => 1 - Math.pow(1 - x, 3);

  // ---------------------------------------------------------------- texturas de meio-tom (padrões de pontos)
  function pontos(passo, raio, cor) {
    const c = document.createElement("canvas"); c.width = c.height = passo; const x = c.getContext("2d");
    x.fillStyle = cor; x.beginPath(); x.arc(passo / 2, passo / 2, raio, 0, 7); x.fill(); return c;
  }
  let PAD = null;
  function padroes(g) {
    if (PAD) return PAD;
    PAD = {
      fino: g.createPattern(pontos(6, 1.1, "rgba(181,175,166,.55)"), "repeat"),
      medio: g.createPattern(pontos(7, 1.9, "rgba(181,175,166,.6)"), "repeat"),
      grosso: g.createPattern(pontos(8, 2.7, "rgba(217,212,204,.7)"), "repeat"),
      escuro: g.createPattern(pontos(6, 1.4, "rgba(10,12,14,.55)"), "repeat"),
    };
    return PAD;
  }

  // ---------------------------------------------------------------- RODAPÉ: estádio visto da arquibancada
  const Y0 = 1430;           // onde a ilustração começa (acima disso, degradê pro papel)
  const P = { fy: Y0 + 175, fx0: 250, fx1: 830, ny: Y0 + 345, nx0: -60, nx1: 1140 }; // gramado: borda de lá e de cá
  function lerpPt(a, b, x) { return [a[0] + (b[0] - a[0]) * x, a[1] + (b[1] - a[1]) * x]; }
  function campo(u, v) { // u: 0..1 de lado a lado, v: 0 (fundo) .. 1 (perto)  -> ponto na tela
    const y = P.fy + (P.ny - P.fy) * Math.pow(v, 1.15);
    const k = (y - P.fy) / (P.ny - P.fy);
    const xa = P.fx0 + (P.nx0 - P.fx0) * k, xb = P.fx1 + (P.nx1 - P.fx1) * k;
    return [xa + (xb - xa) * u, y];
  }
  function linhaCampo(g, pts) { g.beginPath(); pts.forEach((p, i) => { const q = campo(p[0], p[1]); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }); g.stroke(); }

  function arquibancadaFundo(g, pad) {
    // céu/cobertura do outro lado: faixa escura com a marquise
    g.fillStyle = SLE; g.fillRect(0, Y0, 1080, 200);
    // arquibancada do fundo: degraus horizontais que acompanham a curva
    const top = Y0 + 40, base = P.fy - 4;
    g.fillStyle = SLC; g.beginPath(); g.moveTo(-20, top + 30); g.quadraticCurveTo(540, top - 18, 1100, top + 30); g.lineTo(1100, base + 40); g.lineTo(-20, base + 40); g.closePath(); g.fill();
    g.save(); g.clip(); g.fillStyle = pad.medio; g.fillRect(0, top - 20, 1080, base - top + 80);
    g.strokeStyle = "rgba(20,23,27,.75)"; g.lineWidth = 2;
    for (let i = 0; i < 9; i++) { const y = top + 12 + i * ((base - top) / 9); g.beginPath(); g.moveTo(-20, y + 22 - i * 1.5); g.quadraticCurveTo(540, y - 10, 1100, y + 22 - i * 1.5); g.stroke(); }
    // corredores (escadas) descendo
    g.strokeStyle = "rgba(20,23,27,.85)"; g.lineWidth = 4;
    for (let i = 0; i < 9; i++) { const x = 60 + i * 120; g.beginPath(); g.moveTo(x, top + 10); g.lineTo(540 + (x - 540) * 1.25, base + 40); g.stroke(); }
    g.restore();
    // marquise do outro lado (linha clara) + refletores
    g.strokeStyle = TIT; g.lineWidth = 3; g.beginPath(); g.moveTo(-20, top + 24); g.quadraticCurveTo(540, top - 24, 1100, top + 24); g.stroke();
    for (let i = 0; i < 14; i++) { const x = 40 + i * 77, y = top + 22 - Math.sin(Math.PI * x / 1080) * 22; g.fillStyle = "rgba(244,242,238,.85)"; g.fillRect(x - 6, y - 10, 12, 5); }
    // placas de publicidade na beira do campo (titânio, sem marca)
    g.fillStyle = SLM; g.beginPath(); const a = campo(-0.05, 0), b = campo(1.05, 0); g.moveTo(a[0], a[1] - 16); g.lineTo(b[0], b[1] - 16); g.lineTo(b[0], b[1]); g.lineTo(a[0], a[1]); g.fill();
    g.fillStyle = "rgba(200,255,31,.55)"; for (let i = 0; i < 6; i++) { const p = campo(.08 + i * .16, 0); g.fillRect(p[0] - 30, p[1] - 12, 60, 6); }
  }
  function laterais(g, pad) {
    // arquibancadas dos lados, em cunha, com fileiras convergindo pro fundo
    for (const lado of [-1, 1]) {
      const fb = campo(lado < 0 ? -0.02 : 1.02, 0), nb = campo(lado < 0 ? -0.02 : 1.02, 1);
      const borda = lado < 0 ? -30 : 1110;
      g.fillStyle = SLC; g.beginPath(); g.moveTo(fb[0], fb[1]); g.lineTo(nb[0], nb[1]); g.lineTo(borda, nb[1]); g.lineTo(borda, fb[1] - 80); g.closePath(); g.fill();
      g.save(); g.clip(); g.fillStyle = pad.medio; g.fillRect(0, Y0, 1080, 500);
      g.strokeStyle = "rgba(20,23,27,.8)"; g.lineWidth = 2;
      for (let i = 1; i < 12; i++) { const k = i / 12; const p0 = lerpPt(fb, [borda, fb[1] - 80], k), p1 = lerpPt(nb, [borda, nb[1]], k); g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke(); }
      for (let j = 1; j < 6; j++) { const v = j / 6; const p0 = lerpPt(fb, nb, v), p1 = lerpPt([borda, fb[1] - 80], [borda, nb[1]], v); g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke(); }
      g.restore();
    }
  }
  function gramado(g, pad) {
    // faixas de corte (claro/escuro), linhas em titânio
    const n = 12;
    for (let i = 0; i < n; i++) {
      const v0 = i / n, v1 = (i + 1) / n, a = campo(0, v0), b = campo(1, v0), c = campo(1, v1), d = campo(0, v1);
      g.fillStyle = i % 2 ? "#2A3A30" : "#24332A"; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(c[0], c[1]); g.lineTo(d[0], d[1]); g.closePath(); g.fill();
    }
    g.save(); const a = campo(0, 0), b = campo(1, 0), c = campo(1, 1), d = campo(0, 1);
    g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(c[0], c[1]); g.lineTo(d[0], d[1]); g.closePath(); g.clip();
    g.fillStyle = pad.fino; g.fillRect(0, Y0, 1080, 500); g.restore();
    g.strokeStyle = "rgba(217,212,204,.85)"; g.lineWidth = 2.5; g.lineJoin = "round";
    linhaCampo(g, [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]);
    linhaCampo(g, [[.5, 0], [.5, 1]]);
    const ci = []; for (let k = 0; k <= 40; k++) { const a2 = k / 40 * Math.PI * 2; ci.push([.5 + Math.cos(a2) * .085, .5 + Math.sin(a2) * .19]); } linhaCampo(g, ci);
    linhaCampo(g, [[0, .2], [.16, .2], [.16, .8], [0, .8]]); linhaCampo(g, [[1, .2], [.84, .2], [.84, .8], [1, .8]]);
    linhaCampo(g, [[0, .36], [.055, .36], [.055, .64], [0, .64]]); linhaCampo(g, [[1, .36], [.945, .36], [.945, .64], [1, .64]]);
    // traves
    for (const u of [0, 1]) { const p0 = campo(u, .44), p1 = campo(u, .56); g.strokeStyle = BR; g.lineWidth = 3; g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p0[0], p0[1] - 22); g.lineTo(p1[0], p1[1] - 24); g.lineTo(p1[0], p1[1]); g.stroke(); }
  }
  // torcida em primeiro plano: silhuetas (cabeça + ombros), alguns braços pra cima, cachecóis; balança com o tempo
  let TORC = null;
  function geraTorcida() {
    const r = rnd(433), out = [];
    const fileiras = [[Y0 + 320, 26, 15], [Y0 + 360, 30, 13], [Y0 + 405, 36, 11], [Y0 + 455, 44, 9.5], [Y0 + 515, 54, 8]];
    fileiras.forEach(([y, esc, nPor], f) => {
      const n = Math.ceil(1080 / (esc * 1.55)) + 2;
      for (let i = 0; i < n; i++) {
        const x = -esc + i * esc * 1.55 + (r() - .5) * esc * .5 + (f % 2) * esc * .7;
        const tipo = r(); out.push({ x, y: y + (r() - .5) * esc * .3, e: esc * (.88 + r() * .25), f, braco: tipo < .16 ? 2 : tipo < .3 ? 1 : 0,
          cachecol: r() < .025, fase: r() * 6.28, vel: 1.4 + r() * 1.6, tom: r() });
      }
    });
    return out;
  }
  function torcedor(g, p, t, pad) {
    const pulo = Math.max(0, Math.sin(t * p.vel * 2 + p.fase)) * p.e * .08 + Math.sin(t * .9 + p.fase) * p.e * .03;
    const x = p.x, y = p.y - pulo, e = p.e;
    const corpo = ["#2E343B", "#262B31", "#1D2126", "#16191D", "#111316"][p.f] || SLE, borda = `rgba(217,212,204,${.42 - p.f * .05})`;
    g.fillStyle = corpo;
    // braços
    if (p.braco) {
      const ang = Math.sin(t * p.vel * 1.6 + p.fase) * .35;
      g.save(); g.lineCap = "round"; g.strokeStyle = corpo; g.lineWidth = e * .26;
      for (const s of (p.braco === 2 ? [-1, 1] : [1])) { g.beginPath(); g.moveTo(x + s * e * .45, y + e * .55); g.lineTo(x + s * e * (.62 + ang * s * .3), y - e * .55); g.stroke(); }
      g.restore();
    }
    // ombros/tronco + cabeça
    g.beginPath(); g.moveTo(x - e * .8, y + e * 2.2); g.quadraticCurveTo(x - e * .85, y + e * .55, x - e * .3, y + e * .45); g.lineTo(x + e * .3, y + e * .45);
    g.quadraticCurveTo(x + e * .85, y + e * .55, x + e * .8, y + e * 2.2); g.closePath(); g.fill();
    g.beginPath(); g.arc(x, y, e * .42, 0, 7); g.fill();
    // luz de contorno (refletores atrás): titânio na nuca e ombros
    g.save(); g.clip(); g.fillStyle = pad.fino; g.fillRect(x - e, y - e, e * 2, e * 3.4); g.restore();  // meio-tom dentro da silhueta
    g.strokeStyle = borda; g.lineWidth = Math.max(1.2, e * .035);
    g.beginPath(); g.arc(x, y, e * .42, Math.PI * 1.15, Math.PI * 1.55); g.stroke();
    g.beginPath(); g.moveTo(x - e * .78, y + e * .9); g.quadraticCurveTo(x - e * .75, y + e * .55, x - e * .3, y + e * .48); g.stroke();
    if (p.cachecol) { // cachecol erguido, em lima (o 10%)
      const balanco = Math.sin(t * p.vel * 2.2 + p.fase) * e * .25;
      g.save(); g.fillStyle = LIMA; g.globalAlpha = .9; g.beginPath(); g.moveTo(x - e * .9, y - e * .7 + balanco * .3); g.lineTo(x + e * .9, y - e * .85 - balanco * .3); g.lineTo(x + e * .9, y - e * .6 - balanco * .3); g.lineTo(x - e * .9, y - e * .45 + balanco * .3); g.closePath(); g.fill();
      g.fillStyle = SLE; for (let k = 0; k < 4; k++) g.fillRect(x - e * .7 + k * e * .4, y - e * .72, e * .14, e * .22); g.restore();
    }
  }
  const CAM = document.createElement("canvas"); CAM.width = 1080; CAM.height = 1920; const cg = CAM.getContext("2d");
  function compor(g, y0, y1, fadeTopo, fadeBase) { // aplica a máscara de transparência e cola em g
    cg.save(); cg.globalCompositeOperation = "destination-in"; const m = cg.createLinearGradient(0, y0, 0, y1);
    m.addColorStop(0, fadeTopo ? "rgba(0,0,0,0)" : "#000"); m.addColorStop(fadeTopo ? .22 : 0, "#000"); m.addColorStop(fadeBase ? .72 : 1, "#000"); m.addColorStop(1, fadeBase ? "rgba(0,0,0,0)" : "#000");
    cg.fillStyle = m; cg.fillRect(0, y0, 1080, y1 - y0); cg.restore(); g.drawImage(CAM, 0, 0, 1080, 1920);
  }
  function rodape(g0, t) {
    cg.setTransform(1, 0, 0, 1, 0, 0); cg.clearRect(0, 0, 1080, 1920); const g = cg;
    const pad = padroes(g);
    g.save();
    arquibancadaFundo(g, pad); laterais(g, pad); gramado(g, pad);
    // brilho dos refletores sobre o gramado
    const gl = g.createRadialGradient(540, P.fy + 60, 40, 540, P.fy + 60, 620); gl.addColorStop(0, "rgba(244,242,238,.10)"); gl.addColorStop(1, "rgba(244,242,238,0)"); g.fillStyle = gl; g.fillRect(0, Y0, 1080, 500);
    // torcida (de trás pra frente)
    if (!TORC) TORC = geraTorcida();
    const base = g.createLinearGradient(0, Y0 + 300, 0, 1920); base.addColorStop(0, "rgba(20,23,27,0)"); base.addColorStop(.25, "rgba(20,23,27,.9)"); base.addColorStop(1, "#0F1114");
    g.fillStyle = base; g.fillRect(0, Y0 + 300, 1080, 1920 - Y0 - 300);
    for (const p of TORC) torcedor(g, p, t, pad);
    // meio-tom escuro por cima da torcida (dá o ar de ilustração impressa)
    g.globalAlpha = .6; g.fillStyle = pad.escuro; g.fillRect(0, Y0 + 300, 1080, 1920 - Y0 - 300); g.globalAlpha = 1;
    g.restore();
    compor(g0, Y0, 1920, true, false);
  }

  // ---------------------------------------------------------------- TOPO: cobertura metálica + telão de LED
  const TEL = { x: 330, y: 62, w: 420, h: 176, led: 4 };
  const LEDC = document.createElement("canvas"); LEDC.width = TEL.w / TEL.led | 0; LEDC.height = TEL.h / TEL.led | 0;
  const lx = LEDC.getContext("2d", { willReadFrequently: true });
  function conteudoTelao(t, tela) {
    const w = LEDC.width, h = LEDC.height; lx.setTransform(1, 0, 0, 1, 0, 0);
    lx.clearRect(0, 0, w, h); lx.textAlign = "center"; lx.textBaseline = "middle";
    const modo = tela && tela.modo || "logo", d = tela && tela.desde !== undefined ? t - tela.desde : 99;
    if (modo === "numero") { // o número dito agora, entrando de baixo
      const s = eo(seg(d, 0, .25)); lx.fillStyle = LIMA; let fs = 38; lx.font = `800 ${fs}px "BCN", "BC", sans-serif`;
      while (fs > 14 && lx.measureText(tela.valor).width > w - 8) { fs -= 2; lx.font = `800 ${fs}px "BCN", "BC", sans-serif`; }  // cabe no telão
      lx.fillText(tela.valor, w / 2, h / 2 + 2 + (1 - s) * h);
    } else if (modo === "texto") { // letreiro correndo
      lx.fillStyle = BR; lx.font = '800 22px "BCN", "BC", sans-serif'; const tw = lx.measureText(tela.valor).width;
      const x = w + tw / 2 - ((d * 38) % (w + tw)); lx.fillText(tela.valor, x, h / 2 + 1);
    } else if (modo === "pergunta") {
      lx.fillStyle = (Math.floor(t * 3) % 2) ? LIMA : BR; lx.font = '800 40px "BCN", "BC", sans-serif'; lx.fillText("?", w / 2, h / 2 + 2);
    } else { // logo 433 com varredura de luz
      lx.fillStyle = BR; lx.font = '800 30px "BCN", "BC", sans-serif'; lx.fillText("433", w / 2, h / 2 - 4);
      lx.fillStyle = LIMA; lx.font = '800 11px "BCN", "BC", sans-serif'; lx.letterSpacing = "3px"; lx.fillText("DADOS", w / 2 + 1, h / 2 + 15); lx.letterSpacing = "0px";
      const sx = ((t * 40) % (w + 60)) - 30; const gr = lx.createLinearGradient(sx - 14, 0, sx + 14, 0); gr.addColorStop(0, "rgba(200,255,31,0)"); gr.addColorStop(.5, "rgba(200,255,31,.35)"); gr.addColorStop(1, "rgba(200,255,31,0)");
      lx.globalCompositeOperation = "source-atop"; lx.fillStyle = gr; lx.fillRect(0, 0, w, h); lx.globalCompositeOperation = "source-over";
    }
    lx.globalCompositeOperation = "destination-over"; lx.fillStyle = "#000"; lx.fillRect(0, 0, w, h); lx.globalCompositeOperation = "source-over";
    // flash na troca de conteúdo
    const fl = 1 - seg(d, 0, .18); if (fl > 0 && d < 1) { lx.fillStyle = `rgba(200,255,31,${.5 * fl})`; lx.fillRect(0, 0, w, h); }
    return lx.getImageData(0, 0, w, h).data;
  }
  function topo(g0, t, tela) {
    cg.setTransform(1, 0, 0, 1, 0, 0); cg.clearRect(0, 0, 1080, 1920); const g = cg;
    const pad = padroes(g);
    g.save();
    g.fillStyle = SLE; g.fillRect(0, 0, 1080, 300);
    // céu entre a cobertura (faixa no meio, mais clara) e meio-tom
    const ceu = g.createLinearGradient(0, 120, 0, 300); ceu.addColorStop(0, "#2B3036"); ceu.addColorStop(1, SL); g.fillStyle = ceu;
    g.beginPath(); g.moveTo(0, 230); g.quadraticCurveTo(540, 120, 1080, 230); g.lineTo(1080, 300); g.lineTo(0, 300); g.closePath(); g.fill();
    // treliça da cobertura: dois arcos com diagonais em X (como a foto de referência)
    const arco = (k, y0, a) => { const p = [];  for (let i = 0; i <= 40; i++) { const x = i / 40 * 1180 - 50; p.push([x, y0 - a * Math.sin(Math.PI * (x + 50) / 1180)]); } return p; };
    const A1 = arco(0, 205, 95), A2 = arco(0, 150, 105);
    g.fillStyle = "rgba(43,48,54,.9)"; g.beginPath(); A2.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let i = A1.length - 1; i >= 0; i--) g.lineTo(A1[i][0], A1[i][1]); g.closePath(); g.fill();
    g.save(); g.clip(); g.fillStyle = pad.fino; g.fillRect(0, 0, 1080, 300); g.restore();
    g.strokeStyle = "rgba(181,175,166,.75)"; g.lineWidth = 3;
    for (const A of [A1, A2]) { g.beginPath(); A.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.stroke(); }
    g.lineWidth = 2; g.strokeStyle = "rgba(181,175,166,.5)";
    for (let i = 0; i < 40; i += 2) { g.beginPath(); g.moveTo(A1[i][0], A1[i][1]); g.lineTo(A2[i + 2][0], A2[i + 2][1]); g.moveTo(A2[i][0], A2[i][1]); g.lineTo(A1[i + 2][0], A1[i + 2][1]); g.stroke(); }
    // painéis translúcidos da cobertura (faixa superior), com nervuras
    g.fillStyle = "rgba(181,175,166,.10)"; g.beginPath(); g.moveTo(0, 0); g.lineTo(1080, 0); A2.slice().reverse().forEach(p => g.lineTo(p[0], p[1])); g.closePath(); g.fill();
    g.strokeStyle = "rgba(181,175,166,.22)"; g.lineWidth = 2; for (let i = 0; i < 40; i += 2) { g.beginPath(); g.moveTo(A2[i][0], A2[i][1]); g.lineTo(A2[i][0] * .9 + 54, -10); g.stroke(); }
    // refletores ao longo da treliça
    for (let i = 3; i < 38; i += 4) { const p = A1[i]; g.fillStyle = "rgba(244,242,238,.9)"; g.beginPath(); g.arc(p[0], p[1] + 6, 4, 0, 7); g.fill();
      const lg = g.createRadialGradient(p[0], p[1] + 6, 1, p[0], p[1] + 6, 26); lg.addColorStop(0, "rgba(244,242,238,.35)"); lg.addColorStop(1, "rgba(244,242,238,0)"); g.fillStyle = lg; g.fillRect(p[0] - 26, p[1] - 20, 52, 52); }
    // cabos do telão
    g.strokeStyle = "rgba(181,175,166,.6)"; g.lineWidth = 2;
    for (const dx of [40, TEL.w - 40]) { g.beginPath(); g.moveTo(TEL.x + dx, TEL.y); g.lineTo(TEL.x + dx + (dx < 100 ? -30 : 30), 0); g.stroke(); }
    // telão: moldura + LEDs
    g.fillStyle = "#0B0D0F"; g.fillRect(TEL.x - 12, TEL.y - 12, TEL.w + 24, TEL.h + 24);
    g.strokeStyle = TIT; g.lineWidth = 3; g.strokeRect(TEL.x - 12, TEL.y - 12, TEL.w + 24, TEL.h + 24);
    const px = conteudoTelao(t, tela), w = LEDC.width, h = LEDC.height, L = TEL.led;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const k = (j * w + i) * 4, r = px[k], gg = px[k + 1], b = px[k + 2], lum = (r + gg + b) / 765;
      if (lum < .04) { g.fillStyle = "rgba(43,48,54,.55)"; g.fillRect(TEL.x + i * L + 1, TEL.y + j * L + 1, L - 2, L - 2); continue; }
      g.fillStyle = `rgb(${r},${gg},${b})`; g.fillRect(TEL.x + i * L + .5, TEL.y + j * L + .5, L - 1, L - 1);
    }
    // brilho do telão no ar
    const br = g.createRadialGradient(540, TEL.y + TEL.h / 2, 60, 540, TEL.y + TEL.h / 2, 330); br.addColorStop(0, "rgba(200,255,31,.07)"); br.addColorStop(1, "rgba(200,255,31,0)"); g.fillStyle = br; g.fillRect(150, 0, 780, 320);
    g.restore();
    compor(g0, 0, 330, false, true);
  }

  window.Moldura = { rodape, topo, Y0, TEL };
})();
