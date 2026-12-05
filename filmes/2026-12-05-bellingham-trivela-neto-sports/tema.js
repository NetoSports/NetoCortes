// Identidade da NETO SPORTS (loja de camisas) · paleta Abyss Indigo/Silver Lilac/Lime Laser desde 05/12/2026 · paleta 60/30/10 + texturas de fundo animadas.
// Copie pra pasta do filme:  <script src="tema.js"></script>
//   TNS.fundo(g, t, "cetim"|"campo"|"malha"|"lilas")   // fundo 1080x1920 (g em coordenadas 1080x1920)
//   TNS.COR.indigo / .lilas / .lima ...  (navy/marfim/menta e slate/titanio continuam como apelidos)
// Regra: tela "vazia" nunca é preto chapado: sempre um fundo daqui por baixo.
(function () {
  "use strict";
  const COR = {
    indigo: "#161A35",     // 60% · base Abyss Indigo (fundos, cartões)
    indigoEsc: "#0E1124",
    indigoClaro: "#262B4E",
    lilas: "#C9C6D6",      // 30% · apoio Silver Lilac (texto secundário, placas, fundo claro de produto)
    lilasClaro: "#E6E4EE",
    lima: "#C8FF1F",       // 10% · destaque Lime Laser (preço, "NOVO", a palavra-chave, o botão)
    limaEsc: "#9BCC00",
    branco: "#F5F4FA",
    texto: "#F5F4FA",
  };
  // apelidos: código da paleta antiga (navy/marfim/menta) e da 433 (slate/titanio/lima) funciona trocando só o arquivo
  Object.assign(COR, { navy: COR.indigo, navyEsc: COR.indigoEsc, navyClaro: COR.indigoClaro, marfim: COR.lilas, marfimClaro: COR.lilasClaro, menta: COR.lima, mentaEsc: COR.limaEsc,
    slate: COR.indigo, slateEsc: COR.indigoEsc, slateClaro: COR.indigoClaro, titanio: COR.lilas, titanioClaro: COR.lilasClaro });
  const rnd = (seed) => { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };

  // ---- buffers em baixa resolução (ficam macios ao ampliar, e são baratos por quadro)
  const PEQ = document.createElement("canvas"); PEQ.width = 270; PEQ.height = 480; const p = PEQ.getContext("2d");
  let GRAO = null;
  function grao() {
    if (GRAO) return GRAO;
    GRAO = document.createElement("canvas"); GRAO.width = 540; GRAO.height = 960;
    const x = GRAO.getContext("2d"), r = rnd(31), d = x.createImageData(540, 960);
    for (let i = 0; i < d.data.length; i += 4) { const v = r() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 16; }
    x.putImageData(d, 0, 0); return GRAO;
  }

  // cetim: dobras de tecido em slate, como o vídeo de referência (luz fria e suave passando)
  function cetim(t, cor = COR.navy, luz = "rgba(201,198,214,", forca = 1) {
    p.setTransform(1, 0, 0, 1, 0, 0); p.filter = "none";
    p.fillStyle = cor; p.fillRect(0, 0, 270, 480);
    const r = rnd(7);
    for (let k = 0; k < 9; k++) {
      const base = -60 + k * 70 + r() * 30, amp = 30 + r() * 50, fx = .010 + r() * .012, vel = .12 + r() * .18, fase = r() * 6.28;
      const larg = 26 + r() * 46, ang = -.5 + r() * .4;
      p.save(); p.translate(135, 240); p.rotate(ang); p.translate(-135, -240);
      p.beginPath();
      for (let x = -120; x <= 390; x += 10) p.lineTo(x, base + Math.sin(x * fx + fase + t * vel) * amp);
      for (let x = 390; x >= -120; x -= 10) p.lineTo(x, base + larg + Math.sin(x * fx * 1.07 + fase + .6 + t * vel) * amp);
      p.closePath();
      const gr = p.createLinearGradient(0, base - amp, 0, base + larg + amp);
      const a = (.10 + r() * .16) * forca;
      gr.addColorStop(0, luz + "0)"); gr.addColorStop(.38, luz + a + ")"); gr.addColorStop(.5, luz + Math.min(.6, a * 2.1) + ")"); gr.addColorStop(.62, luz + a * .5 + ")"); gr.addColorStop(1, "rgba(0,0,0," + (.34 * forca) + ")");
      p.fillStyle = gr; p.fill(); p.restore();
    }
    p.filter = "blur(2.5px)"; p.drawImage(PEQ, 0, 0); p.filter = "none";
    return PEQ;
  }

  function vinheta(g, a = .55) {
    const v = g.createRadialGradient(540, 860, 260, 540, 960, 1250); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, `rgba(0,0,0,${a})`);
    g.fillStyle = v; g.fillRect(0, 0, 1080, 1920);
  }

  // campo: linhas de giz em titânio, bem apagadas, com deriva lenta (pra telas de dados/placar)
  function campo(g, t) {
    g.drawImage(cetim(t * .6, COR.navy, "rgba(201,198,214,", .55), 0, 0, 1080, 1920);
    g.save(); g.translate(540, 960 + Math.sin(t * .15) * 20); g.rotate(-.12); g.scale(1.25, 1.25);
    g.strokeStyle = "rgba(201,198,214,.07)"; g.lineWidth = 3;
    g.strokeRect(-420, -760, 840, 1520); g.beginPath(); g.moveTo(-420, 0); g.lineTo(420, 0); g.stroke();
    g.beginPath(); g.arc(0, 0, 150, 0, 7); g.stroke();
    g.strokeRect(-200, -760, 400, 260); g.strokeRect(-200, 500, 400, 260);
    g.beginPath(); g.arc(0, -500, 120, .25 * Math.PI, .75 * Math.PI); g.stroke(); g.beginPath(); g.arc(0, 500, 120, 1.25 * Math.PI, 1.75 * Math.PI); g.stroke();
    g.restore();
  }

  // malha: tecido de camisa (trama diagonal fina) sobre o slate
  let MALHA = null;
  function malha(g, t) {
    g.drawImage(cetim(t * .5, COR.navy, "rgba(201,198,214,", .7), 0, 0, 1080, 1920);
    if (!MALHA) {
      MALHA = document.createElement("canvas"); MALHA.width = 24; MALHA.height = 24; const m = MALHA.getContext("2d");
      m.strokeStyle = "rgba(201,198,214,.07)"; m.lineWidth = 2; m.beginPath(); m.moveTo(0, 24); m.lineTo(24, 0); m.stroke();
      m.strokeStyle = "rgba(0,0,0,.16)"; m.beginPath(); m.moveTo(-12, 24); m.lineTo(12, 0); m.stroke(); m.beginPath(); m.moveTo(12, 24); m.lineTo(36, 0); m.stroke();
    }
    g.save(); g.fillStyle = g.createPattern(MALHA, "repeat"); g.translate((t * 6) % 24, 0); g.fillRect(-24, 0, 1128, 1920); g.restore();
  }

  // brilho de lima: um foco suave de destaque (usar pouco: é o 10%)
  function brilhoLima(g, x, y, r = 520, a = .16) {
    const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(200,255,31,${a})`); gr.addColorStop(1, "rgba(200,255,31,0)");
    g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
  }

  function fundo(g, t, tipo = "cetim", opc = {}) {
    g.save();
    if (tipo === "campo") campo(g, t);
    else if (tipo === "malha") malha(g, t);
    else if (tipo === "lilas" || tipo === "marfim" || tipo === "titanio") g.drawImage(cetim(t, COR.lilas, "rgba(255,255,255,", .8), 0, 0, 1080, 1920);
    else g.drawImage(cetim(t), 0, 0, 1080, 1920);
    if (opc.lima) brilhoLima(g, opc.lima[0], opc.lima[1], opc.lima[2], opc.lima[3]);
    vinheta(g, (tipo === "lilas" || tipo === "marfim" || tipo === "titanio") ? .18 : .55);
    g.globalAlpha = 1; const k = Math.floor(t * 24) % 4; g.drawImage(grao(), -k * 7, -k * 5, 1110, 1960);
    g.restore();
  }

  // foto pequena/de baixa resolução com o tratamento da marca: duotone índigo→lilás, com recorte (alfa) preservado
  function duotone(img, escuro = [14, 17, 36], claro = [230, 228, 238]) {
    const c = document.createElement("canvas"); c.width = img.width; c.height = img.height;
    const x = c.getContext("2d"); x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height), a = d.data;
    for (let i = 0; i < a.length; i += 4) {
      const l = Math.pow((a[i] * .3 + a[i + 1] * .59 + a[i + 2] * .11) / 255, .9);
      a[i] = escuro[0] + (claro[0] - escuro[0]) * l; a[i + 1] = escuro[1] + (claro[1] - escuro[1]) * l; a[i + 2] = escuro[2] + (claro[2] - escuro[2]) * l;
    }
    x.putImageData(d, 0, 0); return c;
  }

  window.TNS = { COR, fundo, cetim, brilhoLima: brilhoLima, brilhoMenta: brilhoLima, duotone, vinheta };
})();
