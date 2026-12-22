"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const tela = $("#tela");
const estado = { projeto: null, dados: null, tarefas: [], vistas: new Set(), conversa: {} };

// ------------------------------------------------------------ utilidades
function h(tag, attrs = {}, ...filhos) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "html") el.innerHTML = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const f of filhos.flat(Infinity)) if (f !== null && f !== undefined && f !== false) el.append(f.nodeType ? f : String(f));
  return el;
}
async function api(metodo, url, corpo) {
  const r = await fetch(url, { method: metodo, headers: corpo ? { "Content-Type": "application/json" } : {}, body: corpo ? JSON.stringify(corpo) : undefined });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(d.erro || `Erro ${r.status}`);
  return d;
}
function aviso(txt, ms = 3200, erro = false) {
  const a = $("#aviso"); a.textContent = txt; a.classList.toggle("erro", erro || ms >= 6000); a.classList.add("visivel");
  clearTimeout(aviso.t); aviso.t = setTimeout(() => a.classList.remove("visivel"), ms);
}
function seg(x) {
  if (typeof x === "number") return x;
  const p = String(x || "0").replace(",", ".").split(":").map(Number);
  return p.reduce((t, v) => t * 60 + v, 0);
}
function hms(t) {
  t = Math.max(0, Number(t) || 0);
  const H = Math.floor(t / 3600), M = Math.floor((t % 3600) / 60), S = Math.floor(t % 60);
  return H ? `${H}:${String(M).padStart(2, "0")}:${String(S).padStart(2, "0")}` : `${String(M).padStart(2, "0")}:${String(S).padStart(2, "0")}`;
}
function hmsFino(t) { const s = (Number(t) || 0) % 60; return hms(t).replace(/:\d\d$/, ":" + s.toFixed(1).padStart(4, "0")); }
function gancho(txt) {
  const e = document.createElement("span");
  String(txt || "").split("|").forEach((linha, i) => {
    if (i) e.append(h("br"));
    linha.split(/(\*[^*]+\*)/).forEach(p => p && e.append(p.startsWith("*") ? h("em", {}, p.slice(1, -1)) : p));
  });
  return e;
}
const copiar = (t) => navigator.clipboard.writeText(t).then(() => aviso("Copiado."));

// ------------------------------------------------------------ ícones (traço 1.75, desenhados aqui, estilo Lucide)
const ICONES = {
  "seta-baixo": '<path d="M6 9l6 6 6-6"/>',
  upload: '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
  arquivo: '<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
  enviado: '<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4z"/>',
  caixa: '<path d="M3 7h18v13a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/><path d="M1 3h22v4H1zM10 11h4"/>',
  casa: '<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  tesoura: '<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/>',
  brilho: '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>',
  alvo: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  tendencia: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  moeda: '<circle cx="12" cy="12" r="9"/><path d="M14.5 9.2A2.6 2.6 0 0 0 12 7.8c-1.4 0-2.5.8-2.5 2s1.1 1.6 2.5 2 2.5.8 2.5 2-1.1 2-2.5 2a2.6 2.6 0 0 1-2.5-1.4M12 6v1.8M12 16.2V18"/>',
  tv: '<rect x="2.5" y="6" width="19" height="13" rx="2"/><path d="M8 2.5l4 3.5 4-3.5"/>',
  engrenagem: '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M2.5 12h3M18.5 12h3M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  mais: '<path d="M12 5v14M5 12h14"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.1 0l2.8-2.8a5 5 0 0 0-7.1-7.1l-1.3 1.3"/><path d="M14 11a5 5 0 0 0-7.1 0l-2.8 2.8a5 5 0 0 0 7.1 7.1l1.3-1.3"/>',
  enviar: '<path d="M12 15V3M7 8l5-5 5 5"/><path d="M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>',
  play: '<path d="M7 4.5l12 7.5-12 7.5z"/>',
  check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
  alerta: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5M12 16h.01"/>',
  voltar: '<path d="M15 18l-6-6 6-6"/>',
  pasta: '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
  fala: '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.4A8 8 0 1 1 21 12z"/>',
  relogio: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  filme: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 3v18M17 3v18M3 8h4M3 16h4M17 8h4M17 16h4"/>',
  baixar: '<path d="M12 3v12M7 10l5 5 5-5"/><path d="M4 15v4a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-4"/>',
  lapis: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/>',
  paleta: '<path d="M12 3a9 9 0 1 0 0 18c1.1 0 1.8-.8 1.8-1.8 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-1 .8-1.8 1.8-1.8H17a4 4 0 0 0 4-4C21 6.6 17 3 12 3z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="14.5" cy="7" r="1"/>',
  copiar: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
  busca: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
  imagem: '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="M21 15l-5-5L5 21"/>',
  legenda: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M7 15h4M13 15h4M7 11h10"/>',
};
function ic(nome, cls = "") {
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", `ico ${cls}`); s.setAttribute("aria-hidden", "true");
  s.innerHTML = ICONES[nome] || ""; return s;
}
function preencherIcones(raiz = document) { $$("[data-ico]", raiz).forEach(e => { e.replaceWith(ic(e.dataset.ico)); }); }
function confirmar(titulo, texto, botao = "Começar") {
  return new Promise(ok => {
    const dlg = h("dialog", {}, h("h2", {}, titulo), h("p", { class: "apagado", style: "margin-top:8px" }, texto),
      h("div", { class: "rodape" }, h("button", { class: "btn leve", onclick: () => { dlg.close(); ok(false); } }, "Agora não"),
        h("button", { class: "btn gravar", onclick: () => { dlg.close(); ok(true); } }, botao)));
    document.body.append(dlg); dlg.addEventListener("close", () => { dlg.remove(); ok(false); }); dlg.showModal();
  });
}
function menuMovel() { $$("details.mais, details.fila-pop").forEach(d => { d.open = false; }); }
document.addEventListener("click", (e) => { $$("details.mais[open], details.fila-pop[open]").forEach(d => { if (!d.contains(e.target)) d.open = false; }); });



// ------------------------------------------------------------ tarefas (fila)
async function tarefa(promessa, msg) {
  try { const d = await promessa; if (msg) aviso(msg); atualizarFila(); return d; }
  catch (e) { aviso(e.message, 6000); }
}
async function atualizarFila() {
  try { estado.tarefas = await api("GET", "/api/tarefas"); } catch { return; }
  if (!estado.filaIniciada) { estado.filaIniciada = true; estado.tarefas.filter(t => !["rodando", "na fila"].includes(t.estado)).forEach(t => estado.vistas.add(t.id)); }
  const fila = $("#fila"); fila.innerHTML = "";
  const visiveis = estado.tarefas.slice(0, 8).filter(t => ["rodando", "na fila"].includes(t.estado) || Date.now() / 1000 - (t.fim || 0) < 120);
  if (visiveis.length) fila.append(h("div", { class: "fila-titulo" }, "Em andamento"));
  for (const t of estado.tarefas.slice(0, 8)) {
    if (visiveis.includes(t)) {
      const pct = t.estado === "pronto" ? 100 : (t.progresso || 4);
      const est = { "rodando": t.progresso ? `${Math.round(t.progresso)}%` : "rodando", "na fila": "na fila", pronto: "pronto", erro: "deu erro", parado: "parado" }[t.estado] || t.estado;
      fila.append(h("button", { class: `item ${t.estado === "erro" ? "erro" : ""}`, title: "Ver o andamento", onclick: () => verTarefa(t.id) },
        h("div", { class: "rot" }, t.rotulo), h("div", { class: "est" }, h("span", {}, est)), h("div", { class: "barra" }, h("i", { style: `width:${pct}%` }))));
    }
    if (["pronto", "erro", "parado"].includes(t.estado) && !estado.vistas.has(t.id)) {
      estado.vistas.add(t.id);
      if (t.estado === "erro") aviso(`${t.rotulo}: deu erro. Clique na tarefa pra ver.`, 6000);
      else if (t.estado === "pronto" && t.tipo !== "diretor") aviso(`${t.rotulo}: pronto.`);
      if (t.projeto && t.projeto === estado.projeto) carregarProjeto(true);
      else if (t.projeto && t.projeto === estado.chave && t.tipo !== "diretor") estado.aoTerminar?.();
      if (t.tipo === "tendencias" && location.hash.startsWith("#/tendencias")) telaTendencias(true);
    }
  }
  const n = estado.tarefas.filter(t => ["rodando", "na fila"].includes(t.estado)).length, b = $("#fila-conta");
  if (b) { b.hidden = !n; b.textContent = n; }
}
async function verTarefa(id) {
  const t = await api("GET", `/api/tarefas/${id}`);
  const dlg = h("dialog", {},
    h("h2", {}, t.rotulo), h("p", { class: "apagado", style: "margin:6px 0 12px" }, t.estado),
    h("div", { class: "log" }, (t.log || []).join("\n") || "Ainda sem saída."),
    h("div", { style: "display:flex;gap:8px;justify-content:flex-end;margin-top:14px" },
      ["rodando", "na fila"].includes(t.estado) ? h("button", { class: "btn", onclick: async () => { await api("POST", `/api/tarefas/${id}/parar`); dlg.close(); atualizarFila(); } }, "Parar") : null,
      h("button", { class: "btn", onclick: () => dlg.close() }, "Fechar")));
  document.body.append(dlg); dlg.addEventListener("close", () => dlg.remove()); dlg.showModal();
}
setInterval(atualizarFila, 1500);

// ------------------------------------------------------------ rotas
function rota() {
  const r = location.hash.replace(/^#\/?/, "").split("/");
  menuMovel(false);
  $$(".topo [data-rota]").forEach(a => a.removeAttribute("aria-current"));
  $("#mais")?.classList.remove("atual");
  const marcar = (n) => { const a = $(`.topo [data-rota="${n}"]`); if (a) { a.setAttribute("aria-current", "page"); if (a.closest("#mais")) $("#mais").classList.add("atual"); } };
  estado.projeto = null; estado.chave = null;
  window.scrollTo(0, 0);
  if (r[0] === "p" && r[1]) { marcar("projetos"); estado.projeto = decodeURIComponent(r[1]); return carregarProjeto(); }
  if (r[0] === "lives") { marcar("projetos"); return telaLives(); }
  if (r[0] === "tendencias") { marcar("tendencias"); return telaTendencias(); }
  if (r[0] === "canais") { marcar("canais"); return telaCanais(); }
  if (r[0] === "sistema") { marcar("sistema"); return telaSistema(); }
  if (r[0] === "referencias" && r[1]) { marcar("referencias"); return telaReferencia(decodeURIComponent(r[1])); }
  if (r[0] === "referencias") { marcar("referencias"); return telaReferencias(); }
  if (r[0] === "zero") { marcar("zero"); return telaZero(); }
  if (r[0] === "custos") { marcar("custos"); return telaCustos(); }
  if (r[0] === "biblioteca") { marcar("biblioteca"); return telaBiblioteca(); }
  if (r[0] === "acervo") { marcar("acervo"); return telaAcervo(); }
  if (r[0] === "planejamento") { marcar("planejamento"); return telaPlanejamento(r[1]); }
  if (r[0] === "producao") { marcar("producao"); return telaInicio(); }
  marcar("inicio"); telaPainel();
}
window.addEventListener("hashchange", rota);

// ------------------------------------------------------------ lives
const ETAPAS = { fonte: "Falta o vídeo", transcrever: "Pronto pra transcrever", momentos: "Pronto pra achar momentos", cortes: "Escolher os cortes", montar: "Montar os cortes", publicar: "Vídeos prontos" };
async function telaLives() {
  const lista = await api("GET", "/api/projetos");
  tela.innerHTML = "";
  tela.append(h("div", { class: "cabeca" },
    h("div", {}, h("h1", {}, "Cortes de live"), h("p", { class: "sub" }, "Cada live vira um projeto: o estúdio transcreve, acha os melhores momentos e monta os cortes com gancho e legenda.")),
    h("button", { class: "btn gravar", onclick: () => novaLive() }, ic("mais"), "Nova live")));
  if (!lista.length) {
    tela.append(h("div", { class: "vazio" }, h("h2", {}, "Sua primeira live"),
      h("p", {}, "Cole o link (YouTube, Twitch, Kick) ou envie o arquivo. Uma live de 2 horas costuma render de 6 a 15 cortes."),
      h("button", { class: "btn gravar", onclick: () => novaLive() }, ic("mais"), "Nova live")));
    return;
  }
  const box = h("div", { class: "lives" });
  for (const p of lista) {
    box.append(h("a", { class: "live", href: `#/p/${encodeURIComponent(p.nome)}` },
      h("div", { class: "tipo" }, ic("tesoura")),
      h("div", {}, h("div", { class: "nome" }, p.nome), h("div", { class: "apagado" }, p.titulo_original || p.autor_original || `canal ${p.canal}`)),
      h("div", { class: "apagado dur tabular" }, p.duracao ? hms(p.duracao) : "sem vídeo"),
      h("div", {}, `${p.cortes} cortes · ${p.videos} vídeos`),
      h("div", { class: "etapa" }, ETAPAS[p.etapa] || p.etapa)));
  }
  tela.append(box);
}

async function novaLive(fonteInicial = "") {
  const canais = await api("GET", "/api/canais");
  const hoje = new Date().toISOString().slice(0, 10);
  const dlg = h("dialog", {});
  const form = h("form", { method: "dialog" },
    h("h2", {}, "Nova live"), h("p", { class: "apagado", style: "margin:4px 0 16px" }, "O estúdio baixa a live (ou usa o arquivo), transcreve e acha os momentos."),
    h("div", { class: "campo" }, h("label", { for: "nl-nome" }, "Nome do projeto"), h("input", { id: "nl-nome", type: "text", value: `live-${hoje}`, required: true })),
    h("div", { class: "campo" }, h("label", { for: "nl-fonte" }, "Link da live ou caminho do arquivo no computador"),
      h("input", { id: "nl-fonte", type: "text", value: fonteInicial, placeholder: "https://www.youtube.com/watch?v=...  ou  F:\\lives\\live.mp4" })),
    h("div", { class: "campo" }, h("label", { for: "nl-arq" }, "Ou envie o arquivo (copia pra pasta do projeto)"), h("input", { id: "nl-arq", type: "file", accept: "video/*" })),
    h("div", { class: "campo" }, h("label", { for: "nl-canal" }, "Canal"),
      h("select", { id: "nl-canal" }, canais.map(c => h("option", { value: c.id }, `${c.nome} (${c.arroba || c.id})`)))),
    h("p", { class: "apagado", style: "font-size:13px;margin-bottom:14px" }, "Corte de live de outra pessoa: só com permissão do criador, e sempre com o crédito no post."),
    h("div", { style: "display:flex;gap:8px;justify-content:flex-end" },
      h("button", { class: "btn leve", type: "button", onclick: () => dlg.close() }, "Cancelar"),
      h("button", { class: "btn gravar", type: "submit" }, "Criar a live")));
  form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const nome = $("#nl-nome").value.trim(), fonte = $("#nl-fonte").value.trim(), arq = $("#nl-arq").files[0], canal = $("#nl-canal").value;
    if (!fonte && !arq) return aviso("Cole o link, o caminho ou escolha um arquivo.");
    try {
      const r = await api("POST", "/api/projetos", { nome, fonte: arq ? "" : fonte, canal });
      if (arq) {
        aviso("Enviando o arquivo…", 60000);
        const up = await fetch(`/api/upload/${r.nome}?nome=${encodeURIComponent(arq.name)}`, { method: "POST", body: arq });
        if (!up.ok) throw new Error((await up.json()).erro || "O envio falhou.");
        aviso("Arquivo enviado.");
      }
      dlg.close(); location.hash = `#/p/${r.nome}`; atualizarFila();
    } catch (e) { aviso(e.message, 6000); }
  });
  dlg.append(form); document.body.append(dlg); dlg.addEventListener("close", () => dlg.remove()); dlg.showModal();
}

// ------------------------------------------------------------ projeto
async function carregarProjeto(recarga = false) {
  const nome = estado.projeto;
  let d;
  try { d = await api("GET", `/api/projetos/${encodeURIComponent(nome)}`); }
  catch (e) { tela.innerHTML = ""; tela.append(h("div", { class: "vazio" }, h("h2", {}, "Não achei esta live"), h("p", {}, e.message))); return; }
  if (estado.projeto !== nome) return;
  const tempoAtual = recarga ? $("#monitor")?.currentTime : 0;
  estado.dados = d;
  desenharProjeto();
  if (tempoAtual && $("#monitor")) $("#monitor").currentTime = tempoAtual;
}

function etapa(nome, extra = {}) {
  return tarefa(api("POST", `/api/projetos/${estado.projeto}/etapa`, { etapa: nome, ...extra }), "Na fila.");
}

const minutos = (seg) => Math.max(1, Math.round(seg / 60));
function emAndamento(nome) { return (estado.tarefas || []).find(t => t.projeto === nome && ["rodando", "na fila"].includes(t.estado)); }
async function transcreverComAviso(r) {
  const ok = await confirmar("Transcrever a live", `Neste computador leva uns ${minutos((r.duracao || 600) * .35)} min para ${hms(r.duracao || 0)} de live. Pode fechar a página: continua de onde parou.`, "Transcrever");
  if (ok) etapa("transcrever");
}
async function montarComAviso(rascunho = false) {
  const cs = estado.dados.cortes.cortes || [];
  const fmts = (estado.dados.cortes.formato || "os-dois") === "os-dois" ? 2 : 1;
  const ok = await confirmar(rascunho ? "Rascunho de todos os cortes" : "Montar todos os cortes",
    `${cs.length} cortes × ${fmts} formato${fmts > 1 ? "s" : ""}: uns ${Math.max(1, Math.round(cs.length * fmts * (rascunho ? .3 : 1.2)))} min neste computador.`, rascunho ? "Fazer rascunho" : "Montar");
  if (ok) montarTodos(rascunho);
}
function proximoPasso(d) {
  const r = d.resumo, p = d.projeto, nome = r.nome;
  const rodando = emAndamento(nome);
  const caixa = (titulo, texto, ...acoes) => h("div", { class: "proximo" }, h("div", { class: "txt" }, h("b", {}, titulo), h("span", {}, texto)), h("div", { class: "acoes-cabeca" }, ...acoes));
  if (rodando) return caixa(`Em andamento: ${rodando.rotulo}`, rodando.progresso ? `${Math.round(rodando.progresso)}% feito. A página atualiza sozinha quando terminar.` : "A página atualiza sozinha quando terminar.",
    h("button", { class: "btn", onclick: () => verTarefa(rodando.id) }, ic("relogio"), "Ver o andamento"));
  const pede = (msg) => estado.enviarDiretor ? estado.enviarDiretor(msg) : null;
  switch (r.etapa) {
    case "fonte": return p.link
      ? caixa("Próximo passo: baixar a live", "O estúdio baixa o vídeo (e o chat, se for do YouTube).", h("button", { class: "btn gravar", onclick: () => etapa("baixar") }, ic("baixar"), "Baixar a live"))
      : caixa("Falta o vídeo da live", "Crie a live de novo com o link ou o arquivo.", h("a", { class: "btn", href: "#/lives" }, "Voltar"));
    case "transcrever": return caixa("Próximo passo: transcrever", `Leva uns ${minutos((r.duracao || 600) * .35)} min. É o que permite achar frases fortes e fazer a legenda.`,
      h("button", { class: "btn gravar", onclick: () => transcreverComAviso(r) }, ic("fala"), "Transcrever"));
    case "momentos": return caixa("Próximo passo: achar os melhores momentos", "Som, chat e reações viram a linha de calor. Leva uns 2 minutos.",
      h("button", { class: "btn gravar", onclick: () => etapa("momentos") }, ic("tendencia"), "Achar momentos"));
    case "cortes": return caixa("Próximo passo: escolher os cortes", "O Diretor lê a live e escolhe os cortes com gancho e título. Ou use a sugestão automática, mais simples.",
      h("button", { class: "btn gravar", onclick: () => pede(ATALHOS[0][1]) }, ic("brilho"), "Pedir ao Diretor"),
      h("button", { class: "btn", onclick: () => etapa("sugerir", { quantos: 6 }) }, "Sugestão automática"));
    case "montar": return caixa("Próximo passo: montar os vídeos", `${(d.cortes.cortes || []).length} cortes prontos pra montar. Faça um rascunho rápido antes, se quiser conferir.`,
      h("button", { class: "btn gravar", onclick: () => montarComAviso(false) }, ic("filme"), "Montar todos"),
      h("button", { class: "btn", onclick: () => montarComAviso(true) }, "Rascunho"));
    default: {
      const temTexto = Object.keys(d.publicacao || {}).length;
      const caixa2 = caixa(temTexto ? "Pronto pra postar" : "Vídeos prontos: falta o texto", temTexto ? "Vídeos, capas e textos por plataforma estão logo abaixo." : "Gere título, descrição, tags e capas de cada corte.",
        temTexto ? [h("a", { class: "btn gravar", href: "#/biblioteca" }, ic("filme"), "Ver na Biblioteca"), h("button", { class: "btn", onclick: () => api("POST", "/api/abrir", { projeto: nome, sub: "saida" }) }, ic("pasta"), "Abrir a pasta")]
          : h("button", { class: "btn gravar", onclick: () => etapa("publicar") }, ic("lapis"), "Textos e capas"));
      if (temTexto) caixa2.classList.add("pronto");
      return caixa2;
    }
  }
}
function desenharProjeto() {
  const d = estado.dados, r = d.resumo, p = d.projeto;
  tela.innerHTML = "";
  tela.append(h("a", { class: "trilha-voltar", href: "#/lives" }, ic("voltar", "p"), "Cortes de live"));
  tela.append(h("div", { class: "cabeca" },
    h("div", {}, h("h1", {}, r.nome),
      h("p", { class: "sub" }, [p.titulo_original, p.autor_original && `de ${p.autor_original}`, r.duracao && hms(r.duracao), `canal ${p.canal}`].filter(Boolean).join(" · "))),
    h("div", { class: "acoes-cabeca" }, custoBloco(d.custos, true),
      h("button", { class: "btn leve", onclick: () => api("POST", "/api/abrir", { projeto: r.nome }) }, ic("pasta"), "Abrir pasta"))));
  tela.append(proximoPasso(d));
  const ordem = ["fonte", "transcrever", "momentos", "cortes", "montar", "publicar"];
  const idx = r.etapa === "publicar" && Object.keys(d.publicacao || {}).length ? ordem.length : ordem.indexOf(r.etapa);
  const passos = [
    ["fonte", "Vídeo", () => p.link && !r.tem_video ? etapa("baixar") : aviso(r.tem_video ? "O vídeo já está no projeto." : "Crie a live com um link ou arquivo.")],
    ["transcrever", r.transcrito && r.transcrito < 100 ? `Transcrição ${r.transcrito}%` : "Transcrição", () => transcreverComAviso(r)],
    ["momentos", "Momentos", () => etapa("momentos")],
    ["cortes", "Cortes", () => document.getElementById("sec-cortes")?.scrollIntoView({ behavior: "smooth" })],
    ["montar", "Vídeos", () => montarComAviso(false)],
    ["publicar", "Textos e capas", () => etapa("publicar")],
  ];
  tela.append(h("div", { class: "passos", role: "list", "aria-label": "Etapas da live" }, passos.map(([k, rot, fn], i) =>
    h("button", { class: `passo ${i < idx ? "feito" : ""} ${i === idx ? "agora" : ""}`, role: "listitem", "aria-current": i === idx ? "step" : null, onclick: fn },
      h("b", {}, i < idx ? ic("check", "p") : String(i + 1)), rot))));

  // estação: monitor + calor | diretor
  const esq = h("div", {});
  if (d.video_url) {
    esq.append(h("div", { class: "monitor" }, h("video", { id: "monitor", src: d.video_url, controls: true, preload: "metadata" })));
  } else {
    esq.append(h("div", { class: "vazio" }, h("h2", {}, p.link ? "Baixando a live" : "Falta o vídeo"),
      h("p", {}, p.link ? "Quando o download terminar, o vídeo aparece aqui." : "Envie o arquivo da live."),
      p.link ? h("p", { style: "margin-top:12px" }, h("button", { class: "btn", onclick: () => etapa("baixar") }, "Baixar de novo")) : null));
  }
  esq.append(calor(d));
  tela.append(h("div", { class: "estacao" }, esq, painelDiretor()));
  setTimeout(desenharCalor, 0);

  if (d.momentos) tela.append(secaoMomentos(d));
  tela.append(secaoCortes(d));
  if (d.saida.some(f => f.endsWith(".mp4"))) tela.append(secaoSaidas(d));
  if (Object.keys(d.publicacao).length) tela.append(secaoPublicacao(d));
}

// ---- a linha do tempo de calor
function calor(d) {
  const box = h("div", { class: "calor" },
    h("div", { class: "legenda-calor" },
      h("span", {}, d.momentos ? "Calor da live: onde o som, o chat e as reações sobem" : "A linha do tempo de calor aparece depois de achar os momentos"),
      h("span", {}, d.momentos ? `${d.momentos.momentos.length} momentos · ${d.cortes.cortes.length} cortes` : "")),
    h("canvas", { id: "calor", "aria-label": "Linha do tempo da live com a intensidade de cada trecho. Clique pra ir ao ponto." }),
    h("div", { class: "cabecote", id: "cabecote", style: "left:12px" }),
    h("div", { class: "regua" }, ...[0, .25, .5, .75, 1].map(f => h("span", {}, hms((d.resumo.duracao || 0) * f)))));
  return box;
}
function desenharCalor() {
  const cv = $("#calor"), d = estado.dados;
  if (!cv || !d) return;
  const dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
  cv.width = W * dpr; cv.height = H * dpr;
  const g = cv.getContext("2d"); g.scale(dpr, dpr);
  const dur = d.resumo.duracao || 1;
  const css = getComputedStyle(document.documentElement);
  const cor = (n) => css.getPropertyValue(n).trim();
  g.fillStyle = cor("--grafite"); g.fillRect(0, 0, W, H);
  // cortes como faixas
  for (const c of d.cortes.cortes || []) {
    const x0 = seg(c.de) / dur * W, x1 = seg(c.ate) / dur * W;
    g.fillStyle = "rgba(255,77,61,.22)"; g.fillRect(x0, 0, Math.max(2, x1 - x0), H);
    g.fillStyle = cor("--tally"); g.fillRect(x0, 0, Math.max(2, x1 - x0), 3);
  }
  const m = d.momentos;
  if (m && m.curva.length) {
    const max = Math.max(...m.curva), min = Math.min(...m.curva);
    const n = m.curva.length, bw = W / n;
    for (let i = 0; i < n; i++) {
      const v = (m.curva[i] - min) / (max - min || 1);
      const alt = Math.max(1, Math.pow(v, 1.6) * (H - 8));
      g.fillStyle = v > .72 ? cor("--sinal") : v > .45 ? "rgba(245,197,66,.55)" : "rgba(154,163,181,.35)";
      g.fillRect(i * bw, H - alt, Math.max(1, bw - .3), alt);
    }
    g.font = "600 12px Barlow"; g.fillStyle = cor("--papel");
    for (const mo of m.momentos) {
      const x = mo.pico / dur * W;
      g.fillRect(x - .5, 0, 1, H);
      g.fillText(mo.id.replace("m", ""), Math.min(W - 14, x + 3), 12);
    }
  }
  cv.onclick = (ev) => {
    const v = $("#monitor"); if (!v) return;
    v.currentTime = (ev.offsetX / W) * dur; v.play();
  };
  const v = $("#monitor");
  if (v) v.ontimeupdate = () => { const c = $("#cabecote"); if (c) c.style.left = `${12 + v.currentTime / dur * W}px`; };
}
window.addEventListener("resize", () => desenharCalor());

function irPara(t, ate) {
  const v = $("#monitor"); if (!v) return;
  v.currentTime = seg(t); v.play(); v.scrollIntoView({ behavior: "smooth", block: "center" });
  if (ate !== undefined) {
    const fim = seg(ate);
    const parar = () => { if (v.currentTime >= fim) { v.pause(); v.removeEventListener("timeupdate", parar); } };
    v.addEventListener("timeupdate", parar);
  }
}

// ---- diretor
const ATALHOS = [
  ["Escolher os cortes", "Leia a transcrição e os momentos desta live e escolha os melhores cortes virais (skill cortes-virais). Escreva no cortes.json com gancho, flash e título. Não monte ainda."],
  ["Melhorar ganchos", "Reescreva os ganchos dos cortes desta live pra prender nos 2 primeiros segundos (skill ganchos-e-retencao). Mantenha os tempos."],
  ["Textos pra postar", "Escreva título, descrição, tags e hashtags de cada corte, por plataforma (skill publicar)."],
  ["Um corte longo pro YouTube", "Monte um corte horizontal de 8 a 12 minutos com o melhor da live, em capítulos (skill corte-longo)."],
];
function painelDiretor(opc = {}) {
  // opc: chave (projeto ou "_zero"/"_ref-x"), atalhos, descricao, aoTerminar
  const chave = opc.chave ?? estado.projeto;
  estado.chave = chave; estado.aoTerminar = opc.aoTerminar || (() => carregarProjeto(true));
  const atalhos = opc.atalhos || ATALHOS;
  const conv = h("div", { class: "conversa", id: "conversa", "aria-live": "polite" });
  const padraoModelo = opc.modelo || (String(chave || "").startsWith("_zero") || String(chave || "").startsWith("_ref") ? "opus" : "sonnet");
  const selModelo = h("select", { "aria-label": "Modelo do Claude", title: "Opus: roteiro e formato novo. Sonnet: repetir formato e cortes. Haiku: tarefas pequenas.",
    onchange: (e) => localStorage.setItem("modelo:" + chave, e.target.value) },
    [["opus", "Opus"], ["sonnet", "Sonnet"], ["haiku", "Haiku"]].map(([v, r]) => h("option", { value: v }, r)));
  selModelo.value = localStorage.getItem("modelo:" + chave) || padraoModelo;
  const txt = h("textarea", { id: "cmd", placeholder: opc.placeholder || "Dê o comando. Ex.: escolhe os 5 cortes mais engraçados e monta só vertical", rows: 3 });
  const enviar = async (msg) => {
    msg = (msg || txt.value).trim(); if (!msg) return;
    txt.value = "";
    try {
      const r = await api("POST", "/api/diretor", { mensagem: msg, projeto: chave, modelo: selModelo.value });
      estado.conversa[r.tarefa] = msg; acompanharDiretor(r.tarefa); atualizarFila();
    } catch (e) { aviso(e.message, 6000); }
  };
  estado.enviarDiretor = enviar;
  txt.addEventListener("keydown", (e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) enviar(); });
  const painel = h("aside", { class: "painel diretor", "aria-label": "Diretor" },
    h("div", { class: "cab-dir" }, h("h2", {}, "Diretor"), h("label", { class: "modelo", style: "margin:0" }, selModelo)),
    h("p", { class: "apagado", style: "font-size:13px;margin-top:4px" }, opc.descricao || "O Claude trabalha nesta live: escolhe cortes, escreve ganchos e textos, monta."),
    conv,
    h("div", { class: "atalhos" }, atalhos.map(([rot, msg]) => h("button", { type: "button", onclick: () => enviar(typeof msg === "function" ? msg() : msg) }, rot))),
    txt,
    h("div", { style: "display:flex;justify-content:space-between;align-items:center;margin-top:8px" },
      h("span", { class: "apagado", style: "font-size:12.5px" }, "Ctrl+Enter envia"),
      h("button", { class: "btn gravar", onclick: () => enviar() }, "Enviar")));
  setTimeout(carregarConversa, 0);
  return painel;
}
async function carregarConversa() {
  const lista = (await api("GET", `/api/tarefas?projeto=${encodeURIComponent(estado.chave)}`)).filter(t => t.tipo === "diretor").reverse();
  const conv = $("#conversa"); if (!conv) return;
  conv.innerHTML = "";
  if (!lista.length) conv.append(h("p", { class: "apagado" }, "Nenhuma conversa ainda aqui."));
  for (const t of lista) acompanharDiretor(t.id, true);
}
async function acompanharDiretor(id, uma = false) {
  const conv = $("#conversa"); if (!conv) return;
  let bloco = conv.querySelector(`[data-t="${id}"]`);
  if (!bloco) {
    conv.querySelector("p.apagado")?.remove();
    bloco = h("div", { "data-t": id, style: "display:flex;flex-direction:column;gap:8px" }); conv.append(bloco);
  }
  const t = await api("GET", `/api/tarefas/${id}`).catch(() => null);
  if (!t) return;
  bloco.innerHTML = "";
  bloco.append(h("div", { class: "msg eu" }, estado.conversa[id] || t.rotulo.replace(/^Diretor: /, "")));
  for (const l of t.log) {
    if (l.startsWith("DIRETOR ")) { try { bloco.append(h("div", { class: "msg" }, JSON.parse(l.slice(8)))); } catch { /* linha cortada */ } }
    else if (l.startsWith("FERRAMENTA ")) bloco.append(h("div", { class: "msg ferr" }, "· " + l.slice(11)));
    else if (l.startsWith("ERRO")) bloco.append(h("div", { class: "msg ferr falta" }, l));
  }
  if (["rodando", "na fila"].includes(t.estado)) {
    bloco.append(h("div", { class: "msg ferr" }, "trabalhando…"));
    setTimeout(() => estado.chave === t.projeto && acompanharDiretor(id), 1500);
  } else if (!uma) estado.aoTerminar?.();
  conv.scrollTop = conv.scrollHeight;
}

// ---- momentos
function secaoMomentos(d) {
  const lista = h("div", { class: "momentos-lista" });
  for (const m of d.momentos.momentos) {
    lista.append(h("div", { class: "momento" },
      h("div", {}, h("span", { class: "t", tabindex: 0, role: "button", onclick: () => irPara(m.de, m.ate) }, `${hms(m.de)}`), h("div", { class: "apagado" }, `${Math.round(m.ate - m.de)} s`)),
      h("div", { class: "nota", title: "Nota do momento" }, m.nota.toFixed(1)),
      h("div", {}, h("div", {}, m.frase_forte || "(sem fala)"), h("div", { class: "apagado", style: "font-size:13px" }, m.motivos.join(", "))),
      h("button", { class: "btn mini", onclick: () => virarCorte(m) }, "Virar corte")));
  }
  return h("section", { class: "secao" },
    h("div", { class: "cabeca" }, h("div", {}, h("h2", {}, "Momentos"),
      h("p", { class: "sub" }, `Achados pelo ${[d.momentos.sinais.transcricao && "texto", "som", d.momentos.sinais.chat && "chat"].filter(Boolean).join(", ")}. Clique no horário pra assistir.`)),
      h("div", { style: "display:flex;gap:8px" },
        h("button", { class: "btn", onclick: () => etapa("sugerir", { quantos: 6 }) }, "Sugerir 6 cortes (automático)"),
        h("button", { class: "btn", onclick: () => etapa("momentos", { quantos: 20 }) }, "Achar mais momentos"))),
    lista);
}
function slug(t) { return (t || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 36) || "corte"; }
function virarCorte(m) {
  const cfg = estado.dados.cortes; cfg.cortes = cfg.cortes || [];
  let nome = slug(m.frase_forte.split(" ").slice(0, 5).join(" ")), k = 2;
  const base = nome; while (cfg.cortes.some(c => c.nome === nome)) nome = `${base}-${k++}`;
  cfg.cortes.push({ nome, de: m.de, ate: m.ate, momento: m.id, gancho: (m.frase_forte || "OLHA ISSO").toUpperCase().split(" ").slice(0, 7).join(" "), abertura: "flash", flash: m.flash, zoom: [m.pico], aprovado: false });
  salvarCortes("Corte criado. Revise o gancho.");
}

// ---- cortes
const OPC = {
  formato: [["os-dois", "Vertical e horizontal"], ["vertical", "Só vertical"], ["horizontal", "Só horizontal"]],
  enquadrar: [["faixa", "Vídeo inteiro no meio"], ["cheio", "Tela cheia (recorta)"], ["dividido", "Câmera em cima, jogo embaixo"]],
  legenda: [["destaque", "Palavra destacada"], ["palavra", "Uma palavra por vez"], ["caixa", "Em caixa"], ["classica", "Frase inteira"], ["nenhuma", "Sem legenda"]],
  chamada: [["sobreposta", "\"Se inscreve\" no fim, por cima"], ["cartao", "Cartão no fim (+3 s)"], ["nenhuma", "Sem chamada"]],
  abertura: [["flash", "Flash do auge primeiro"], ["direto", "Começa direto, gancho por cima"], ["quadro", "Quadro parado com o gancho"]],
};
function sel(id, lista, valor, onchange) {
  return h("select", { id, onchange }, lista.map(([v, r]) => h("option", { value: v, selected: v === valor }, r)));
}
function secaoCortes(d) {
  const cfg = d.cortes; cfg.cortes = cfg.cortes || [];
  const geral = (k, padrao) => cfg[k] ?? padrao;
  const muda = (k) => (e) => { cfg[k] = e.target.type === "checkbox" ? e.target.checked : e.target.value; salvarCortes(); };
  const opcoes = h("div", { class: "linha-campos", style: "margin-bottom:16px" },
    h("div", {}, h("label", { for: "g-formato" }, "Formato"), sel("g-formato", OPC.formato, geral("formato", "os-dois"), muda("formato"))),
    h("div", {}, h("label", { for: "g-enq" }, "Vertical"), sel("g-enq", OPC.enquadrar, geral("enquadrar", "faixa"), muda("enquadrar"))),
    h("div", {}, h("label", { for: "g-leg" }, "Legenda"), sel("g-leg", OPC.legenda, geral("legenda", "destaque"), muda("legenda"))),
    h("div", {}, h("label", { for: "g-cha" }, "Chamada"), sel("g-cha", OPC.chamada, geral("chamada", "sobreposta"), muda("chamada"))),
    h("div", {}, h("label", {}, "Retenção"),
      h("label", { style: "display:flex;gap:6px;align-items:center;color:var(--papel)" }, h("input", { type: "checkbox", checked: geral("tirar_pausas", true), onchange: muda("tirar_pausas") }), "Cortar pausas"),
      h("label", { style: "display:flex;gap:6px;align-items:center;color:var(--papel)" }, h("input", { type: "checkbox", checked: geral("bipar", false), onchange: muda("bipar") }), "Bipar palavrão")));
  const lista = h("div", {});
  if (!cfg.cortes.length) {
    lista.append(h("div", { class: "vazio" }, h("h2", {}, "Nenhum corte ainda"),
      h("p", {}, d.momentos ? "Peça ao Diretor pra escolher, use \"Sugerir 6 cortes\" ou transforme um momento em corte." : "Transcreva a live e ache os momentos primeiro.")));
  }
  cfg.cortes.forEach((c, i) => lista.append(linhaCorte(c, i, d)));
  return h("section", { class: "secao", id: "sec-cortes" },
    h("div", { class: "cabeca" }, h("div", {}, h("h2", {}, "Cortes"), h("p", { class: "sub" }, "Valem pra todos os cortes, e cada um pode mudar no Editar.")),
      h("div", { style: "display:flex;gap:8px" },
        h("button", { class: "btn", disabled: !cfg.cortes.length, onclick: () => montarTodos(true) }, "Rascunho de todos"),
        h("button", { class: "btn gravar", disabled: !cfg.cortes.length, onclick: () => montarTodos() }, "Montar todos"))),
    opcoes, lista);
}
function linhaCorte(c, i, d) {
  const tr = c.trechos && c.trechos.length ? c.trechos : null;
  const ini = tr ? seg(tr[0][0]) : seg(c.de);
  const dur = tr ? tr.reduce((s, t) => s + seg(t[1]) - seg(t[0]), 0) : seg(c.ate) - seg(c.de);
  const mo = d.momentos?.momentos.find(m => m.id === c.momento);
  const dito = h("div", { class: "dito" }, mo ? mo.texto : "");
  if (!mo && d.tem_transcricao) api("GET", `/api/projetos/${estado.projeto}/trecho?de=${ini}&ate=${tr ? seg(tr[0][1]) : seg(c.ate)}`).then(f => dito.textContent = f.map(x => x[2]).join(" ")).catch(() => {});
  const campo = (k, rot, tipo = "text", ph = "") => h("div", { class: "campo" }, h("label", { for: `c${i}-${k}` }, rot),
    h("input", { id: `c${i}-${k}`, type: tipo, value: Array.isArray(c[k]) ? c[k].join(", ") : (c[k] ?? ""), placeholder: ph, onchange: (e) => {
      let v = e.target.value.trim();
      if (["zoom"].includes(k)) v = v ? v.split(",").map(s => s.trim()).filter(Boolean) : [];
      else if (["flash", "camera"].includes(k)) v = v ? v.split(",").map(s => s.trim()).map(x => (k === "camera" ? Number(x) : x)) : undefined;
      else if (k === "centro") v = v === "" ? undefined : Number(v);
      if (v === undefined || v === "") delete c[k]; else c[k] = v;
      salvarCortes();
    } }));
  const selos = h("textarea", { id: `c${i}-selos`, rows: 2, placeholder: "1:02:12 | 1:02:16 | GOL DO PALMEIRAS",
    onchange: (e) => { c.selos = e.target.value.split("\n").map(l => l.split("|").map(s => s.trim())).filter(p => p.length === 3 && p[2]); salvarCortes(); } },
    (c.selos || []).map(s => s.join(" | ")).join("\n"));
  const local = (k, lista, padrao) => h("div", { class: "campo" }, h("label", { for: `c${i}-${k}` }, { abertura: "Abertura", formato: "Formato", enquadrar: "Vertical", legenda: "Legenda" }[k]),
    sel(`c${i}-${k}`, [["", "Igual aos outros"], ...lista], c[k] || "", (e) => { if (e.target.value) c[k] = e.target.value; else delete c[k]; salvarCortes(); }));
  const editar = h("details", {},
    h("summary", {}, "Editar"),
    tr ? h("div", { class: "campo" }, h("label", { for: `c${i}-trechos` }, "Trechos (um por linha: começa | termina | capítulo)"),
      h("textarea", { id: `c${i}-trechos`, rows: Math.min(10, tr.length + 1), onchange: (e) => {
        c.trechos = e.target.value.split(/\n/).map(l => l.split("|").map(s => s.trim())).filter(p => p.length >= 2 && p[0] && p[1]); salvarCortes(); } },
        tr.map(t => t.join(" | ")).join(String.fromCharCode(10))))
      : h("div", { class: "linha-campos" }, campo("de", "Começa"), campo("ate", "Termina"), campo("nome", "Nome do arquivo")),
    campo("gancho", "Gancho (os 2 primeiros segundos). *palavra* fica destacada, | quebra a linha"),
    campo("titulo", "Título no alto (vertical)"),
    h("div", { class: "linha-campos" }, local("abertura", OPC.abertura), campo("flash", "Flash: de, até", "text", "1:02:40, 1:02:42.5"), campo("zoom", "Zoom em", "text", "1:02:31, 1:02:44")),
    h("div", { class: "linha-campos" }, local("formato", OPC.formato), local("enquadrar", OPC.enquadrar), local("legenda", OPC.legenda)),
    h("div", { class: "linha-campos" }, campo("centro", "Centro do recorte (0 a 1)", "number"), campo("camera", "Câmera: x, y, largura, altura (0 a 1)", "text", "0.7, 0.05, 0.28, 0.3")),
    h("div", { class: "campo" }, h("label", { for: `c${i}-selos` }, "Selos na tela (um por linha: de | até | texto)"), selos));
  return h("div", { class: "corte" },
    h("div", {}, h("div", { class: "tempo" }, hms(ini), h("small", {}, `${dur >= 120 ? hms(dur) : Math.round(dur) + " s"}${tr ? ` · ${tr.length} trechos` : ""} · ${c.nome}`))),
    h("div", {}, h("div", { class: "gancho-prev" }, gancho(c.gancho || "(sem gancho)"), c.origem === "automatico" ? h("span", { class: "selo-auto" }, "automático, revise") : null),
      c.titulo ? h("div", { class: "apagado", style: "margin-bottom:6px" }, "Título: ", gancho(c.titulo)) : null, dito, editar),
    h("div", { class: "acoes" },
      h("button", { class: "btn mini", onclick: () => irPara(ini, tr ? seg(tr[0][1]) : c.ate) }, "Assistir trecho"),
      h("button", { class: "btn mini", onclick: () => salvarCortes().then(() => etapa("montar", { cortes: [c.nome], rascunho: true })) }, "Rascunho"),
      h("button", { class: "btn mini gravar", onclick: () => salvarCortes().then(() => etapa("montar", { cortes: [c.nome] })) }, "Montar"),
      h("button", { class: "btn mini leve", onclick: () => { if (confirm(`Tirar o corte ${c.nome}?`)) { estado.dados.cortes.cortes.splice(i, 1); salvarCortes("Corte removido."); } } }, "Tirar")));
}
async function salvarCortes(msg) {
  try {
    await api("PUT", `/api/projetos/${estado.projeto}/cortes`, estado.dados.cortes);
    if (msg) { aviso(msg); carregarProjeto(true); } else { desenharCalor(); }
  } catch (e) { aviso(e.message, 6000); }
}
function montarTodos(rascunho = false) {
  if (!estado.dados.cortes.cortes?.length) return aviso("Ainda não tem cortes.");
  salvarCortes().then(() => etapa("montar", { rascunho }));
}

// ---- saídas
function secaoSaidas(d) {
  const box = h("div", { class: "saidas" });
  const base = `/arquivo/${estado.projeto}/saida/`;
  for (const f of d.saida.filter(f => f.endsWith(".mp4"))) {
    const hz = f.includes("-horizontal");
    const nome = f.replace(/\.mp4$/, "");
    const corte = nome.replace(/-(vertical|horizontal)(-rascunho)?$/, "");
    const temSrt = d.saida.includes(`${corte}.srt`), temQ = d.saida.includes(`${nome}-quadros.jpg`);
    box.append(h("div", { class: `saida ${hz ? "hz" : ""}` },
      h("video", { src: base + f + "#t=0.4", controls: true, preload: "metadata" }),
      h("div", { class: "nome" }, f),
      h("div", { class: "links" },
        h("a", { class: "btn mini", href: base + f + "?baixar=1" }, "Baixar"),
        temSrt ? h("a", { class: "btn mini", href: base + corte + ".srt?baixar=1" }, "Legenda .srt") : null,
        temQ ? h("a", { class: "btn mini", href: base + nome + "-quadros.jpg", target: "_blank" }, "Quadros") :
          (!f.includes("rascunho") ? h("button", { class: "btn mini", onclick: () => etapa("quadros", { cortes: [corte] }) }, "Folha de quadros") : null))));
  }
  return h("section", { class: "secao" },
    h("div", { class: "cabeca" }, h("div", {}, h("h2", {}, "Vídeos prontos"), h("p", { class: "sub" }, "Vertical pra Shorts, TikTok e Reels. Horizontal pro YouTube.")),
      h("button", { class: "btn leve", onclick: () => api("POST", "/api/abrir", { projeto: estado.projeto, sub: "saida" }) }, "Abrir a pasta")),
    box);
}

// ---- publicação
const PLATS = [["youtube-shorts", "YouTube Shorts", ["titulo", "descricao"]], ["tiktok", "TikTok", ["legenda"]], ["reels", "Reels", ["legenda"]], ["youtube", "YouTube (horizontal)", ["titulo", "descricao", "tags"]]];
function secaoPublicacao(d) {
  const sec = h("section", { class: "secao" },
    h("div", { class: "cabeca" }, h("div", {}, h("h2", {}, "Pra postar"), h("p", { class: "sub" }, "Título, descrição, tags e hashtags de cada corte. Edite à vontade: salva sozinho.")),
      h("button", { class: "btn", onclick: () => etapa("publicar") }, "Gerar de novo (automático)")));
  Object.entries(d.publicacao).forEach(([corte, pub], n) => {
    const plats = h("div", { class: "plats" });
    for (const [id, rot, campos] of PLATS) {
      if (!pub[id]) continue;
      plats.append(h("div", { class: "plat" }, h("h3", {}, rot),
        campos.filter(k => pub[id][k] !== undefined).map(k => h("div", { class: "campo" },
          h("label", { style: "display:flex;justify-content:space-between" }, { titulo: "Título", descricao: "Descrição", legenda: "Legenda", tags: "Tags" }[k],
            h("button", { class: "btn mini leve", type: "button", onclick: () => copiar(pub[id][k]) }, ic("copiar", "p"), "Copiar")),
          h("textarea", { rows: k === "titulo" ? 2 : 4, onchange: (e) => { pub[id][k] = e.target.value; api("PUT", `/api/projetos/${estado.projeto}/publicacao/${corte}`, pub).then(() => aviso("Salvo.")); } }, pub[id][k])))));
    }
    const capas = d.capas.filter(f => f.startsWith(corte + "-capa"));
    sec.append(h("details", { class: "pub", open: n === 0 },
      h("summary", {}, h("h3", {}, corte.replace(/-/g, " ")), pub.origem === "automatico" ? h("span", { class: "selo-auto" }, "automático, revise") : null,
        capas.length ? h("span", { class: "etiqueta" }, ic("imagem", "p"), `${capas.length} capas`) : null),
      plats,
      capas.length ? h("div", { class: "capas" }, capas.map(f => h("a", { href: `/arquivo/${estado.projeto}/publicacao/${f}?baixar=1`, title: "Baixar a capa" },
        h("img", { src: `/arquivo/${estado.projeto}/publicacao/${f}`, alt: `Capa ${f}` })))) : null));
  });
  return sec;
}

// ------------------------------------------------------------ tendências
let abaTend = "google";
async function telaTendencias(soResultado = false) {
  const hist = await api("GET", "/api/tendencias");
  if (!soResultado || !$("#tend-res")) {
    tela.innerHTML = "";
    tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Tendências"),
      h("p", { class: "sub" }, "O que está em alta agora, o que estourou num termo e o que deu certo num canal concorrente."))));
    const abas = h("div", { class: "abas", role: "tablist" },
      [["google", "Em alta no Google"], ["youtube", "YouTube por assunto"], ["canal", "Canal concorrente"]].map(([id, rot]) =>
        h("button", { role: "tab", "aria-selected": abaTend === id ? "true" : "false", onclick: () => { abaTend = id; telaTendencias(); } }, rot)));
    const form = h("form", { class: "painel", style: "display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap;margin-bottom:20px" });
    if (abaTend === "google") form.append(h("div", { style: "width:120px" }, h("label", { for: "t-geo" }, "País"), sel("t-geo", [["BR", "Brasil"], ["PT", "Portugal"], ["US", "EUA"], ["ES", "Espanha"], ["AR", "Argentina"]], "BR")));
    if (abaTend === "youtube") form.append(h("div", { style: "flex:1;min-width:220px" }, h("label", { for: "t-termo" }, "Assunto"), h("input", { id: "t-termo", type: "text", placeholder: "ex.: cortes casimiro, palmeiras, gta 6", required: true })),
      h("div", { style: "width:150px" }, h("label", { for: "t-per" }, "Publicados"), sel("t-per", [["hoje", "Hoje"], ["semana", "Nesta semana"], ["mes", "Neste mês"], ["ano", "Neste ano"]], "semana")));
    if (abaTend === "canal") form.append(h("div", { style: "flex:1;min-width:260px" }, h("label", { for: "t-link" }, "Link do canal"), h("input", { id: "t-link", type: "url", placeholder: "https://www.youtube.com/@canal", required: true })));
    form.append(h("button", { class: "btn gravar", type: "submit" }, "Buscar"));
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const corpo = { tipo: abaTend, geo: $("#t-geo")?.value, termo: $("#t-termo")?.value, periodo: $("#t-per")?.value, link: $("#t-link")?.value };
      tarefa(api("POST", "/api/tendencias", corpo), "Buscando…");
    });
    tela.append(abas, form, h("div", { id: "tend-res" }));
    tela.append(h("section", { class: "secao" }, h("h2", {}, "Pedir uma análise ao Diretor"),
      h("p", { class: "apagado", style: "margin:6px 0 10px" }, "Com o vidIQ conectado ao Claude, ele cruza outliers, palavras-chave, TikTok e Instagram e devolve ideias de corte e de canal."),
      (() => {
        const t = h("textarea", { rows: 2, placeholder: "Ex.: quais nichos de cortes de lives estão crescendo no Brasil e pagam bem no YouTube?" });
        return h("div", {}, t, h("p", { style: "margin-top:8px" }, h("button", { class: "btn", onclick: async () => {
          if (!t.value.trim()) return;
          const r = await tarefa(api("POST", "/api/diretor", { mensagem: "Use a skill tendencias. " + t.value.trim() }), "Diretor trabalhando. Veja na fila ao lado.");
          if (r) setTimeout(() => verTarefa(r.tarefa), 800);
        } }, "Perguntar")));
      })()));
  }
  const res = $("#tend-res"); res.innerHTML = "";
  const doTipo = hist.filter(f => f.includes(`-${abaTend}-`));
  if (!doTipo.length) { res.append(h("div", { class: "vazio" }, h("p", {}, "Faça a primeira busca."))); return; }
  const escolha = sel("t-hist", doTipo.map(f => [f, f.replace(".json", "")]), doTipo[0], () => mostrar(escolha.value));
  res.append(h("div", { style: "display:flex;gap:10px;align-items:center;margin-bottom:10px" }, h("label", { for: "t-hist", style: "margin:0" }, "Busca"), h("div", { style: "width:360px" }, escolha)));
  const tab = h("div", {}); res.append(tab);
  async function mostrar(arq) {
    const d = await api("GET", `/api/tendencias/${arq}`);
    tab.innerHTML = "";
    if (d.tipo === "google") {
      tab.append(h("table", { class: "tabela" }, h("thead", {}, h("tr", {}, h("th", {}, "Assunto"), h("th", {}, "Buscas"), h("th", {}, "Notícias"), h("th", {}, ""))),
        h("tbody", {}, d.itens.map(i => h("tr", {}, h("td", {}, h("b", {}, i.assunto)), h("td", { class: "num" }, i.buscas),
          h("td", {}, i.noticias.map(n => h("div", {}, h("a", { href: n.link, target: "_blank", rel: "noopener" }, n.titulo), h("span", { class: "apagado" }, ` ${n.fonte}`)))),
          h("td", {}, h("button", { class: "btn mini", type: "button", title: "Abre o Criar do zero com este assunto", onclick: () => { estado.temaZero = `${i.assunto}: ${i.noticias[0]?.titulo || ""}`; location.hash = "#/zero"; } }, ic("brilho", "p"), "Fazer vídeo")))))));
    } else {
      tab.append(h("table", { class: "tabela" }, h("thead", {}, h("tr", {}, d.tipo === "canal" ? h("th", {}, "Acima da média") : null, h("th", {}, "Views"), h("th", {}, "Vídeo"), h("th", {}, "Canal"), h("th", {}, "Duração"), h("th", {}, ""))),
        h("tbody", {}, d.itens.map(v => h("tr", {}, d.tipo === "canal" ? h("td", { class: "num" }, v.outlier ? `${v.outlier}x` : "") : null,
          h("td", { class: "num" }, (v.views || 0).toLocaleString("pt-BR")),
          h("td", {}, v.short ? h("span", { class: "tag-short" }, "short") : null, h("a", { href: v.link, target: "_blank", rel: "noopener" }, v.titulo)),
          h("td", {}, v.canal || ""), h("td", { class: "num" }, v.duracao ? hms(v.duracao) : ""),
          h("td", {}, h("button", { class: "btn mini", type: "button", title: "Leva o link pra Referências, pra analisar o formato", onclick: () => { estado.refLink = v.link; location.hash = "#/referencias"; } }, ic("alvo", "p"), "Analisar formato")))))));
    }
  }
  mostrar(doTipo[0]);
}

// ------------------------------------------------------------ canais
async function telaCanais() {
  const canais = await api("GET", "/api/canais");
  tela.innerHTML = "";
  tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Canais"), h("p", { class: "sub" }, "A cara de cada canal: nome, @, cor, legenda, hashtags. Vale pra todo corte novo.")),
    h("button", { class: "btn", onclick: () => editarCanal({ id: "", nome: "", arroba: "@", destaque: "#FFD400", hashtags: [] }, true) }, "Canal novo")));
  const box = h("div", { class: "lives" });
  for (const c of canais) box.append(h("a", { class: "live", href: "javascript:void 0", onclick: () => editarCanal(c) },
    h("div", { class: "tipo", style: `color:${c.destaque}` }, ic("tv")),
    h("div", {}, h("div", { class: "nome" }, c.nome), h("div", { class: "apagado" }, c.nicho || "")),
    h("div", {}, c.arroba), h("div", {}, h("span", { style: `display:inline-block;width:14px;height:14px;border-radius:3px;background:${c.destaque};vertical-align:middle;margin-right:6px` }), c.destaque),
    h("div", { class: "apagado" }, c.id)));
  tela.append(box);
}
function editarCanal(c, novo = false) {
  const dlg = h("dialog", {});
  const f = (k, rot, v) => h("div", { class: "campo" }, h("label", { for: `k-${k}` }, rot), h("input", { id: `k-${k}`, type: k === "destaque" ? "color" : "text", value: v ?? c[k] ?? "" }));
  const form = h("form", {},
    h("h2", { style: "margin-bottom:14px" }, novo ? "Canal novo" : c.nome),
    novo ? f("id", "Identificador (minúsculas e hífen)", "") : null,
    h("div", { class: "linha-campos" }, f("nome", "Nome"), f("arroba", "@ do canal")),
    h("div", { class: "linha-campos" }, f("destaque", "Cor de destaque"), f("texto_chamada", "Chamada", c.texto_chamada || "SE INSCREVE")),
    f("nicho", "Nicho (o Diretor usa pra escolher e escrever)"),
    f("hashtags", "Hashtags fixas (separe por espaço)", (c.hashtags || []).join(" ")),
    h("div", { class: "linha-campos" },
      h("div", {}, h("label", {}, "Formato"), sel("k-formato", OPC.formato, c.formato || "os-dois")),
      h("div", {}, h("label", {}, "Vertical"), sel("k-enquadrar", OPC.enquadrar, c.enquadrar || "faixa")),
      h("div", {}, h("label", {}, "Legenda"), sel("k-legenda", OPC.legenda, c.legenda || "destaque"))),
    h("div", { style: "display:flex;gap:8px;justify-content:flex-end;margin-top:8px" },
      h("button", { class: "btn leve", type: "button", onclick: () => dlg.close() }, "Cancelar"),
      h("button", { class: "btn gravar", type: "submit" }, "Salvar")));
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = novo ? slug($("#k-id").value) : c.id;
    const dados = { ...c, nome: $("#k-nome").value, arroba: $("#k-arroba").value, destaque: $("#k-destaque").value, texto_chamada: $("#k-texto_chamada").value,
      nicho: $("#k-nicho").value, hashtags: $("#k-hashtags").value.split(/\s+/).filter(Boolean), formato: $("#k-formato").value, enquadrar: $("#k-enquadrar").value, legenda: $("#k-legenda").value };
    delete dados.id;
    try { await api("PUT", `/api/canais/${id}`, dados); dlg.close(); aviso("Canal salvo."); telaCanais(); } catch (er) { aviso(er.message, 6000); }
  });
  dlg.append(form); document.body.append(dlg); dlg.addEventListener("close", () => dlg.remove()); dlg.showModal();
}

// ------------------------------------------------------------ sistema
async function telaSistema(comDiretor = false) {
  tela.innerHTML = "";
  tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Sistema"), h("p", { class: "sub" }, "O que está instalado nesta máquina."))));
  const box = h("div", { class: "painel" }, h("p", { class: "apagado" }, comDiretor ? "Testando o Diretor (até 1 minuto)…" : "Conferindo…"));
  tela.append(box);
  const s = await api("GET", "/api/sistema" + (comDiretor ? "?diretor=1" : ""));
  const linhas = [
    ["FFmpeg (montagem)", s.ffmpeg, "winget install Gyan.FFmpeg"],
    ["Transcrição (faster-whisper)", s.faster_whisper, "py -m pip install --user faster-whisper"],
    ["Download de lives (yt-dlp)", s.yt_dlp, "py -m pip install --user yt-dlp"],
    ["Fontes", s.fontes, "npm install (na pasta do estúdio)"],
    ["Voz do gancho (ElevenLabs)", s.elevenlabs, "opcional: ELEVENLABS_API_KEY e ELEVENLABS_VOZ no .env"],
    ["Claude Code instalado", s.claude_instalado, "irm https://claude.ai/install.ps1 | iex"],
    ["Pasta confiável pro Diretor", s.diretor_confiavel !== false, "no PowerShell: cd F:\\NetoCortes, rode claude e aceite a pergunta de confiança (libera os comandos do Diretor)"],
  ];
  if (s.diretor) linhas.push(["Diretor respondendo", s.diretor.ok, s.diretor.ok ? "" : (s.diretor.motivo || "") + " · abra um terminal, rode claude e entre com a sua conta"]);
  box.innerHTML = "";
  box.append(h("div", { class: "sist" }, linhas.map(([rot, ok, dica]) => [h("div", {}, rot), h("div", {}, h("span", { class: ok ? "ok" : "falta" }, ok ? "pronto" : "falta"), !ok && dica ? h("span", { class: "apagado" }, `  ${dica}`) : null)])));
  if (!comDiretor) box.append(h("p", { style: "margin-top:16px" }, h("button", { class: "btn", onclick: () => telaSistema(true) }, "Testar o Diretor")));
}

// ------------------------------------------------------------ referências (engenharia reversa)
async function telaReferencias() {
  const lista = await api("GET", "/api/referencias");
  tela.innerHTML = "";
  tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Referências"),
    h("p", { class: "sub" }, "Um vídeo que funcionou vira receita: gancho, ritmo, visual e som, pra recriar o formato com o nosso conteúdo."))));
  const nome = h("input", { id: "rf-nome", type: "text", placeholder: "opcional, ex.: reels-padaria" });
  const fonte = h("input", { id: "rf-fonte", type: "text", placeholder: "Link do Reels/TikTok/Shorts/YouTube ou F:\\videos\\ref.mp4", required: true });
  const form = h("form", { class: "painel", style: "display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr)) auto;gap:12px;align-items:end;margin-bottom:24px" },
    h("div", { style: "grid-column:span 2;min-width:0" }, h("label", { for: "rf-fonte" }, "Vídeo de referência"), fonte),
    h("div", {}, h("label", { for: "rf-nome" }, "Nome (opcional)"), nome),
    h("button", { class: "btn gravar", type: "submit" }, ic("alvo"), "Analisar"));
  if (estado.refLink) { fonte.value = estado.refLink; estado.refLink = ""; }
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!nome.value.trim()) nome.value = "ref-" + ((fonte.value.match(/(?:reel|video|shorts|v=|be\/)\/?([\w-]{5,})/i) || [])[1] || new Date().toISOString().slice(0, 16).replace(/\D/g, "")).toLowerCase().slice(0, 14);
    const r = await tarefa(api("POST", "/api/referencias", { nome: nome.value, fonte: fonte.value }), "Baixando e analisando. Leva uns minutos.");
    if (r) location.hash = `#/referencias/${r.nome}`;
  });
  tela.append(form);
  if (!lista.length) { tela.append(h("div", { class: "vazio" }, h("h2", {}, "Nenhuma referência ainda"), h("p", {}, "Cole o link de um vídeo que você queria ter feito."))); return; }
  const box = h("div", { class: "lives" });
  for (const r of lista) {
    const f = r.ficha || {}, ri = r.ritmo || {};
    box.append(h("a", { class: "live", href: `#/referencias/${r.nome}` },
      h("div", { class: "tipo miniatura" }, h("img", { src: `/ref/${encodeURIComponent(r.nome)}/gancho.jpg`, alt: "", loading: "lazy", onerror: (e) => e.target.replaceWith(ic("alvo")) })),
      h("div", {}, h("div", { class: "nome" }, r.descricao ? r.descricao.slice(0, 80) : r.nome), h("div", { class: "apagado" }, [r.autor, r.nome].filter(Boolean).join(" · "))),
      h("div", { class: "apagado dur" }, f.duracao ? `${f.formato}, ${Math.round(f.duracao)} s` : "sem análise"),
      h("div", {}, ri.cortes_por_minuto != null ? `${ri.cortes_por_minuto} cortes/min` : ""),
      h("div", { class: "etapa" }, r.receita ? "Receita pronta" : r.analisada ? "Analisada" : "Na fila")));
  }
  tela.append(box);
}

async function telaReferencia(nome) {
  const chave = "_ref-" + nome;
  let d;
  try { d = await api("GET", `/api/referencias/${encodeURIComponent(nome)}`); }
  catch (e) { tela.innerHTML = ""; tela.append(h("div", { class: "vazio" }, h("h2", {}, "Não achei esta referência"), h("p", {}, e.message))); return; }
  tela.innerHTML = "";
  const ref = d.ref || {}, a = d.analise;
  const base = `/ref/${encodeURIComponent(nome)}/`;
  tela.append(h("div", { class: "cabeca" },
    h("div", {}, h("h1", {}, nome), h("p", { class: "sub" }, [ref.titulo, ref.autor, ref.views && `${Number(ref.views).toLocaleString("pt-BR")} views`].filter(Boolean).join(", ") || ref.link || "")),
    h("div", { style: "display:flex;gap:8px;flex-wrap:wrap" },
      h("button", { class: "btn gravar", onclick: () => { estado.refEscolhida = nome; location.hash = "#/zero"; } }, ic("brilho"), "Fazer vídeo neste formato"),
      h("button", { class: "btn", onclick: () => tarefa(api("POST", `/api/referencias/${nome}/etapa`, { etapa: "analisar" }), "Na fila.") }, "Analisar de novo"),
      h("button", { class: "btn", onclick: () => tarefa(api("POST", `/api/referencias/${nome}/etapa`, { etapa: "profunda" }), "Análise profunda na fila (demora).") }, "Análise profunda"),
      d.rea ? h("a", { class: "btn leve", href: base + "rea/report.html", target: "_blank" }, "Relatório do rea-video") : null)));
  tela.append(custoBloco(d.custos, true));
  const esq = h("div", {});
  const video = ref.video ? base + "__video__" : null;
  if (video) esq.append(h("div", { class: "monitor" }, h("video", { src: video, controls: true, preload: "metadata", style: a && a.ficha.formato === "vertical" ? "aspect-ratio:9/16;max-height:520px;width:auto;margin:auto" : "" })));
  if (a) {
    const f = a.ficha, ri = a.ritmo, fa = a.fala;
    esq.append(h("div", { class: "sist painel", style: "margin-top:14px" },
      h("div", {}, "Formato"), h("div", {}, `${f.formato}, ${f.largura}x${f.altura}, ${f.fps} fps, ${f.duracao.toFixed(1)} s`),
      h("div", {}, "Ritmo"), h("div", {}, `${ri.planos} planos, ${ri.cortes_por_minuto} cortes/min, plano médio ${ri.plano_medio_s} s, primeiro corte em ${ri.primeiro_corte_s ?? "-"} s`),
      h("div", {}, "Fala"), h("div", {}, `${fa.palavras_por_minuto} palavras/min, cobre ${Math.round(fa.cobertura * 100)}% do vídeo, primeira palavra em ${fa.primeira_palavra_s ?? "-"} s`),
      h("div", {}, "Gancho falado"), h("div", {}, fa.gancho_falado ? `"${fa.gancho_falado}"` : "(sem fala)"),
      a.som ? h("div", {}, "Som") : null, a.som ? h("div", {}, a.som.provavel_trilha ? "trilha por baixo da fala" : "quase silêncio entre as falas") : null));
  } else esq.append(h("div", { class: "vazio", style: "margin-top:14px" }, h("p", {}, "A análise aparece aqui quando a tarefa terminar.")));
  tela.append(h("div", { class: "estacao" }, esq, painelDiretor({
    chave, descricao: "O Claude lê a análise, olha os quadros e escreve a receita pra recriar o formato com o nosso conteúdo.",
    placeholder: "Ex.: escreve a receita e me dá 3 ideias desse formato pro canal 433",
    atalhos: [["Escrever a receita", `Faça a engenharia reversa da referência ${nome} e escreva referencias/${nome}/receita.md (skill engenharia-reversa).`],
      ["Recriar com o nosso conteúdo", `Use a receita da referência ${nome} e crie um vídeo nosso nesse formato (skills engenharia-reversa e video-do-zero). Me mostre o roteiro antes de gravar a voz.`],
      ["3 ideias pro canal", `Com base na referência ${nome}, me dê 3 ideias de vídeo nesse formato pro canal classico-433, com gancho e título.`]],
    aoTerminar: () => telaReferencia(nome) })));
  for (const img of d.imagens) tela.append(h("section", { class: "secao" }, h("h2", { style: "margin-bottom:10px" }, img === "gancho.jpg" ? "Os 3 primeiros segundos" : "Um quadro por plano"),
    h("a", { href: base + img, target: "_blank" }, h("img", { src: base + img + "?v=" + Date.now(), alt: img, style: "max-width:100%;border-radius:8px;border:1px solid var(--linha)" }))));
  if (d.receita_md) tela.append(h("section", { class: "secao" }, h("h2", { style: "margin-bottom:10px" }, "Receita"), h("div", { class: "log", style: "max-height:none" }, d.receita_md)));
  if (d.analise_md) tela.append(h("section", { class: "secao" }, h("details", {}, h("summary", {}, "Análise completa, plano a plano"), h("div", { class: "log", style: "max-height:600px;margin-top:10px" }, d.analise_md))));
  if (d.rea_resumo) tela.append(h("section", { class: "secao" }, h("details", {}, h("summary", {}, "Resumo do rea-video"), h("div", { class: "log", style: "max-height:600px;margin-top:10px" }, d.rea_resumo))));
}

// ------------------------------------------------------------ acervo de estilos (componentes)
const urlR = (caminho) => "/r/" + caminho.split("/").map(encodeURIComponent).join("/");
function midia(caminho, alt = "") {
  if (!caminho) return h("div", { class: "sem-previa" }, ic("paleta", "g"));
  if (/\.mp4$/i.test(caminho)) return h("video", { src: urlR(caminho) + "#t=0.5", muted: true, loop: true, playsinline: true, preload: "metadata",
    onmouseenter: (e) => e.target.play().catch(() => {}), onmouseleave: (e) => e.target.pause() });
  return h("img", { src: urlR(caminho), alt, loading: "lazy" });
}
function cartaoEstilo(e, aoEscolher, escolhido) {
  return h("article", { class: `cartao-estilo ${escolhido ? "sel" : ""}` },
    h("div", { class: "cartao-midia" }, midia(e.previa, "")),
    h("div", { class: "cartao-corpo" },
      h("div", { class: "cartao-tit" }, h("b", {}, e.nome), h("span", { class: "etiqueta" }, e.grupo)),
      h("p", { class: "cartao-desc" }, e.descricao || ""),
      h("div", { class: "cartao-rodape" }, h("span", { class: "apagado", style: "font-size:12.5px" }, `${e.fonte} · ${e.licenca}`),
        h("span", { style: "display:flex;gap:6px" },
          h("a", { class: "btn mini leve", href: urlR(e.caminho), target: "_blank", title: "Abre as instruções do estilo" }, "Ficha"),
          h("button", { class: `btn mini ${escolhido ? "gravar" : ""}`, type: "button", onclick: () => aoEscolher(e) }, escolhido ? ic("check", "p") : null, escolhido ? "Escolhido" : "Usar")))));
}
const SINONIMOS = { quadro: ["whiteboard", "chalk", "board"], lousa: ["chalk", "whiteboard"], noticia: ["news", "broadcast", "newspaper"], jornal: ["newspaper", "news", "editorial"],
  tipografia: ["typograph", "kinetic", "type", "text"], texto: ["text", "typograph"], mapa: ["map"], mapas: ["map"], dados: ["data", "chart", "graph", "infographic"], grafico: ["chart", "graph", "data"],
  papel: ["paper", "collage", "cutout"], colagem: ["collage", "cutout", "paper"], recorte: ["cutout", "collage"], desenho: ["sketch", "hand-drawn", "doodle", "drawn", "pencil"], rabisco: ["doodle", "sketch"],
  cinema: ["film", "cinematic", "movie"], filme: ["film", "cinematic"], documentario: ["documentary"], terror: ["horror", "creepy", "dark"], misterio: ["mystery", "noir"],
  legenda: ["caption", "subtitle"], legendas: ["caption", "subtitle"], anuncio: ["ad", "promo", "commercial"], produto: ["product"], explicativo: ["explainer", "explain"],
  antigo: ["vintage", "retro", "old"], retro: ["retro", "vhs", "vintage", "8-bit", "pixel"], jogo: ["game", "pixel", "8-bit"], neon: ["neon", "glow", "synth"], minimalista: ["minimal", "clean"],
  futebol: ["sport", "football", "soccer"], esporte: ["sport"], historia: ["history", "story"], conversa: ["chat", "message", "text-message"], mensagem: ["message", "chat"],
  corte: ["cut", "edit", "clip"], edicao: ["edit", "cut"], transicao: ["transition"], ritmo: ["pacing", "rhythm", "beat"], musica: ["music", "beat", "audio"], tela: ["screen", "ui"], celular: ["phone", "mobile"] };
function filtroAcervo(itens, aoMudar, inicial = "Todos") {
  const grupos = ["Todos", ...Object.entries(itens.reduce((m, i) => (m[i.grupo] = (m[i.grupo] || 0) + 1, m), {})).sort((a, b) => b[1] - a[1]).map(([g]) => g)];
  let grupo = inicial, termo = "";
  const busca = h("input", { type: "text", placeholder: "Buscar estilo: quadro, notícia, colagem, tipografia, mapa, retrô…", "aria-label": "Buscar estilo" });
  const chips = h("div", { class: "filtros", role: "tablist" });
  const desenhar = () => { chips.innerHTML = ""; grupos.forEach(g => chips.append(h("button", { type: "button", role: "tab", "aria-selected": g === grupo ? "true" : "false",
    onclick: () => { grupo = g; desenhar(); aplicar(); } }, g, h("span", { class: "conta" }, g === "Todos" ? itens.length : itens.filter(i => i.grupo === g).length)))); };
  const casa = (i) => { if (!termo) return true; const txt = (i.nome + " " + i.descricao + " " + i.fonte + " " + i.grupo + " " + (i.usos || []).join(" ")).toLowerCase();
    return termo.split(/\s+/).every(t => [t, ...(SINONIMOS[t.normalize("NFD").replace(/[̀-ͯ]/g, "")] || [])].some(x => txt.includes(x))); };
  const aplicar = () => aoMudar(itens.filter(i => (grupo === "Todos" || i.grupo === grupo) && casa(i)));
  busca.addEventListener("input", () => { termo = busca.value.trim().toLowerCase(); aplicar(); });
  desenhar(); setTimeout(aplicar, 0);
  return h("div", { class: "barra-filtro" }, h("div", { class: "busca" }, ic("busca"), busca), chips);
}
async function telaAcervo() {
  const itens = await api("GET", "/api/acervo");
  tela.innerHTML = "";
  tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Acervo de estilos"),
    h("p", { class: "sub" }, `${itens.length} jeitos de fazer vídeo: os estilos da casa, 99 estilos de animação em código e coleções abertas de motion, tipografia, dados e edição. Escolha um e use no próximo vídeo.`)),
    h("button", { class: "btn leve", onclick: async () => { await api("GET", "/api/acervo?refazer=1"); aviso("Acervo atualizado."); telaAcervo(); } }, "Atualizar a lista")));
  const grade = h("div", { class: "grade-estilos" });
  const mostrar = (lista) => { grade.innerHTML = ""; lista.slice(0, 240).forEach(e => grade.append(cartaoEstilo(e, (x) => { estado.estiloEscolhido = x; location.hash = "#/zero"; }, false)));
    if (!lista.length) grade.append(h("div", { class: "vazio" }, h("p", {}, "Nenhum estilo com esse filtro."))); };
  tela.append(filtroAcervo(itens, mostrar), grade);
}

// ------------------------------------------------------------ canal global (topo)
estado.canal = localStorage.getItem("canal") || "todos";
estado.canais = [];
const SIGLA = { "classico-433": "433", "neto-sports": "NS", "10-e-faixa": "10" };
const COR_UI = { "classico-433": "#C8FF1F", "neto-sports": "#9D8CFF", "10-e-faixa": "#F5D800" };
function corCanal(id) { if (COR_UI[id]) return COR_UI[id]; const c = estado.canais.find(x => x.id === id); return (c && ((c.paleta || {}).destaque || c.destaque)) || "#C9C6D6"; }
function nomeCanal(id) { const c = estado.canais.find(x => x.id === id); return c ? c.nome : id; }
async function carregarCanais() {
  try { estado.canais = (await api("GET", "/api/canais")).filter(c => c.id !== "padrao"); } catch { estado.canais = []; }
  const s = $("#canal-global"); if (!s) return;
  s.innerHTML = ""; s.append(h("option", { value: "todos" }, "Todos os canais"), ...estado.canais.map(c => h("option", { value: c.id }, c.nome)));
  if (estado.canal !== "todos" && !estado.canais.some(c => c.id === estado.canal)) estado.canal = "todos";
  s.value = estado.canal; pintarCanal();
  s.onchange = () => { estado.canal = s.value; localStorage.setItem("canal", estado.canal); pintarCanal(); rota(); };
}
function pintarCanal() { const p = $("#canal-ponto"); if (p) p.style.background = estado.canal === "todos" ? "" : corCanal(estado.canal); }
const doCanal = (i) => estado.canal === "todos" || i.canal === estado.canal;
const postadoEm = (i) => Object.values((i.estado || {}).postado || {}).filter(Boolean);
function situacao(i) {
  if (i.apagado) return "apagado";
  if ((i.estado || {}).arquivado) return "arquivado";
  return postadoEm(i).length ? "postado" : "pra-postar";
}

// ------------------------------------------------------------ biblioteca de vídeos
const PLAT_POST = [["youtube", "YouTube"], ["tiktok", "TikTok"], ["reels", "Instagram"], ["facebook", "Facebook"]];
async function telaBiblioteca() {
  const todos = await api("GET", "/api/biblioteca");
  tela.innerHTML = "";
  tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Biblioteca"),
    h("p", { class: "sub" }, "Os vídeos prontos de cada canal, com legenda, capas e os textos de cada rede. Marque o que já foi postado."))));
  if (!todos.length) { tela.append(h("div", { class: "vazio" }, h("h2", {}, "Nenhum vídeo pronto ainda"), h("p", {}, "Os cortes montados e os vídeos feitos do zero aparecem aqui."), h("a", { class: "btn gravar", href: "#/" }, ic("mais"), "Fazer um vídeo"))); return; }
  let sit = "pra-postar", fmt = "todos", termo = "";
  const abasCanal = h("div", { class: "canais-abas", role: "tablist", "aria-label": "Canal" });
  const desenharCanais = () => {
    abasCanal.innerHTML = "";
    [{ id: "todos", nome: "Todos os canais" }, ...estado.canais].forEach(c => {
      const lista = todos.filter(i => (c.id === "todos" || i.canal === c.id) && !i.apagado);
      const pend = lista.filter(i => situacao(i) === "pra-postar").length;
      abasCanal.append(h("button", { type: "button", role: "tab", class: "canal-aba", "aria-selected": estado.canal === c.id ? "true" : "false",
        onclick: () => { estado.canal = c.id; localStorage.setItem("canal", c.id); const s = $("#canal-global"); if (s) s.value = c.id; pintarCanal(); desenharCanais(); desenhar(); } },
        h("span", { class: "sigla", style: c.id === "todos" ? "" : `box-shadow: inset 0 -3px 0 ${corCanal(c.id)}` }, c.id === "todos" ? "★" : (SIGLA[c.id] || c.nome.slice(0, 2))),
        h("span", {}, h("b", {}, c.nome), h("small", {}, `${lista.length} vídeos · ${pend} pra postar`))));
    });
  };
  const SIT = [["pra-postar", "Pra postar"], ["postado", "Postados"], ["arquivado", "Arquivados"], ["apagado", "Histórico apagado"], ["todos", "Tudo"]];
  const FMT = [["todos", "Todos"], ["vertical", "Vertical"], ["horizontal", "Horizontal"]];
  const chipsSit = h("div", { class: "filtros", role: "tablist", "aria-label": "Situação" });
  const chipsFmt = h("div", { class: "filtros", role: "tablist", "aria-label": "Formato" });
  const busca = h("input", { type: "text", placeholder: "Buscar vídeo", "aria-label": "Buscar vídeo", oninput: (e) => { termo = e.target.value.trim().toLowerCase(); desenhar(); } });
  const corpo = h("div", {});
  const desenhar = () => {
    const base = todos.filter(doCanal);
    chipsSit.innerHTML = ""; SIT.forEach(([id, rot]) => {
      const n = id === "todos" ? base.filter(i => !i.apagado).length : base.filter(i => situacao(i) === id).length;
      if (id === "apagado" && !n) return;
      chipsSit.append(h("button", { type: "button", role: "tab", "aria-selected": id === sit ? "true" : "false", onclick: () => { sit = id; desenhar(); } }, rot, h("span", { class: "conta" }, n)));
    });
    chipsFmt.innerHTML = ""; FMT.forEach(([id, rot]) => chipsFmt.append(h("button", { type: "button", role: "tab", "aria-selected": id === fmt ? "true" : "false", onclick: () => { fmt = id; desenhar(); } }, rot)));
    const lista = base.filter(i => (sit === "todos" ? !i.apagado : situacao(i) === sit) && (fmt === "todos" || i.formato === fmt) && (!termo || i.titulo.toLowerCase().includes(termo)));
    corpo.innerHTML = "";
    if (!lista.length) { corpo.append(h("div", { class: "vazio" }, h("p", {}, sit === "pra-postar" ? "Nada esperando pra postar aqui." : "Nenhum vídeo com esse filtro."))); return; }
    const grupos = estado.canal === "todos" ? estado.canais.map(c => [c.id, c.nome]).concat([["?", "Outros"]]) : [[estado.canal, nomeCanal(estado.canal)]];
    for (const [cid, cnome] of grupos) {
      const doGrupo = lista.filter(i => cid === "?" ? !estado.canais.some(c => c.id === i.canal) : i.canal === cid);
      if (!doGrupo.length) continue;
      const sec = h("section", { class: "grupo-videos" }, h("div", { class: "bloco-titulo" }, h("h2", {}, h("span", { class: "ponto-canal", style: `background:${corCanal(cid)}` }), cnome, h("span", { class: "etiqueta" }, doGrupo.length))));
      const grade = h("div", { class: "grade-videos" });
      doGrupo.forEach(i => grade.append(cartaoVideo(i)));
      sec.append(grade); corpo.append(sec);
    }
  };
  desenharCanais(); desenhar();
  tela.append(abasCanal, h("div", { class: "barra-ferramentas" }, chipsSit, chipsFmt, h("div", { class: "busca" }, ic("busca"), busca)), corpo);
}
function cartaoVideo(i) {
  const s = situacao(i), pend = i.pendencias || [];
  const selo = s === "postado" ? h("span", { class: "etiqueta ok selo-estado" }, ic("check", "p"), "postado")
    : s === "arquivado" ? h("span", { class: "etiqueta selo-estado" }, "arquivado") : s === "apagado" ? h("span", { class: "etiqueta erro selo-estado" }, "apagado")
    : (i.estado || {}).validade ? h("span", { class: "etiqueta sinal selo-estado" }, "até " + i.estado.validade.slice(5).replace("-", "/").replace(" ", " · ")) : null;
  return h("button", { class: `cartao-video ${i.formato} ${i.apagado ? "apagado-reg" : ""}`, type: "button", onclick: () => i.apagado ? aviso("Esse vídeo foi apagado do disco; ficou só o registro.") : detalheVideo(i) },
    h("div", { class: "cartao-midia" }, i.video ? h("video", { src: urlR(i.video) + "#t=1", preload: "metadata", muted: true }) : h("div", { class: "sem-previa" }, ic("filme", "g")),
      h("span", { class: "selo-canal" }, h("span", { class: "ponto-canal", style: `background:${corCanal(i.canal)}` }), SIGLA[i.canal] || i.canal_nome || i.canal), selo),
    h("div", { class: "cartao-corpo" }, h("b", {}, i.titulo),
      h("span", { class: "apagado" }, `${i.origem === "Corte de live" ? "Corte" : "Do zero"} · ${i.formato}${i.tamanho_mb ? ` · ${brl(i.tamanho_mb, 0)} MB` : ""}`),
      h("span", { class: "chips-mini" }, pend.length ? pend.map(p => h("span", { class: "etiqueta sinal" }, ic("alerta", "p"), p))
        : (!i.apagado ? h("span", { class: "etiqueta ok" }, ic("check", "p"), "completo") : null))));
}
function detalheVideo(i) {
  const baixar = (u, rot) => h("a", { class: "btn mini", href: urlR(u) + "?baixar=1" }, ic(/srt/.test(u) ? "legenda" : /\.md$/.test(u) ? "arquivo" : "baixar", "p"), rot);
  const est = Object.assign({ postado: {} }, i.estado || {});
  const salvar = async (mudanca) => {
    try { const e = await api("PUT", "/api/biblioteca/estado", { id: i.id, ...mudanca }); i.estado = e; Object.assign(est, e); desenharEstado(); aviso("Salvo."); }
    catch (e) { aviso(e.message, 5000, true); }
  };
  // capas: cada uma com "Melhorar com IA" (1º clique mostra o preço, 2º confirma); a nova aparece aqui quando fica pronta
  const gradeCapas = h("div", { class: "detalhe-capas" });
  const desenharCapas = () => {
    gradeCapas.innerHTML = "";
    for (const c of i.capas) {
      const nome = c.split("/").pop(), ehIA = /-ia(-\d+)?\.jpg$/.test(nome);
      const bt = h("button", { class: "btn mini leve", type: "button", title: "Manda a capa pro Nano Banana melhorar a foto (bordas do recorte, luz, nitidez) mantendo texto e layout. A original fica." }, ic("brilho", "p"), "Melhorar");
      let armado = false;
      bt.onclick = async () => {
        if (!armado) { armado = true; bt.lastChild.textContent = "Confirmar US$ 0,10"; bt.classList.add("gravar"); setTimeout(() => { if (armado && !bt.disabled) { armado = false; bt.lastChild.textContent = "Melhorar"; bt.classList.remove("gravar"); } }, 6000); return; }
        bt.disabled = true; bt.classList.remove("gravar"); bt.lastChild.textContent = "Melhorando…";
        try {
          const { tarefa: id } = await api("POST", "/api/imagem/capa", { arquivo: c });
          estado.vistas.add(id);  // o aviso do fim é daqui (com o motivo), não o genérico da fila
          atualizarFila();
          for (;;) {
            await new Promise(r => setTimeout(r, 3000));
            const t = await api("GET", `/api/tarefas/${id}`).catch(() => null);
            if (!t || ["rodando", "na fila"].includes(t.estado)) continue;
            if (t.estado !== "pronto") { const erro = (t.log || []).slice().reverse().find(l => /ERRO/.test(l)); throw new Error((erro || "A capa com IA falhou. Veja a tarefa.").replace(/^ERRO:\s*/, "")); }
            break;
          }
          const bib = await api("GET", "/api/biblioteca");
          const novo = bib.find(x => x.id === i.id);
          if (novo) { i.capas = novo.capas; desenharCapas(); }
          aviso("Capa com IA pronta. A original continua lá.");
        } catch (e) { aviso(e.message, 9000, true); bt.disabled = false; armado = false; bt.lastChild.textContent = "Melhorar"; }
      };
      gradeCapas.append(h("figure", { class: "capa-item" },
        h("a", { href: urlR(c) + "?baixar=1", title: "Baixar " + nome }, h("img", { src: urlR(c) + (ehIA ? `?v=${Date.now()}` : ""), alt: nome }), ehIA ? h("span", { class: "selo-ia" }, "IA") : null),
        ehIA ? null : bt));
    }
  };
  desenharCapas();
  const boxEstado = h("div", { class: "estado-post" });
  const desenharEstado = () => {
    boxEstado.innerHTML = "";
    const hoje = new Date().toISOString().slice(0, 10);
    const validade = h("input", { type: "datetime-local", value: (est.validade || "").replace(" ", "T"), style: "max-width:240px", onchange: (e) => salvar({ validade: e.target.value.replace("T", " ") }) });
    boxEstado.append(h("div", { class: "bloco-titulo", style: "margin:0" }, h("h3", {}, "Onde já foi postado"),
      h("button", { class: "btn mini leve", type: "button", onclick: () => salvar({ arquivado: !est.arquivado }) }, ic("caixa", "p"), est.arquivado ? "Desarquivar" : "Arquivar")),
      h("div", { class: "plats-post" }, PLAT_POST.map(([id, rot]) => {
        const d = (est.postado || {})[id];
        return h("button", { type: "button", class: "plat-post", "aria-pressed": d ? "true" : "false",
          onclick: () => salvar({ postado: { ...(est.postado || {}), [id]: d ? null : hoje } }) }, d ? ic("check", "p") : null, rot, d ? h("small", {}, d.slice(5).split("-").reverse().join("/")) : null);
      })),
      h("div", { style: "display:flex;gap:10px;align-items:center;flex-wrap:wrap" }, h("label", { style: "margin:0" }, "Postar até (opcional)"), validade));
  };
  desenharEstado();
  // textos por rede: abas
  const secoes = i.secoes || [];
  const abas = h("div", { class: "abas", role: "tablist" });
  const conteudo = h("div", {});
  const grupos = [];
  const porPlat = {};
  secoes.forEach(s => { const k = s.plataforma || "geral"; (porPlat[k] = porPlat[k] || []).push(s); });
  const NOMES = { geral: "Geral", "youtube-shorts": "YouTube Shorts", youtube: "YouTube", tiktok: "TikTok", reels: "Reels", instagram: "Instagram", facebook: "Facebook", kwai: "Kwai" };
  Object.keys(porPlat).sort((a, b) => (a === "geral") - (b === "geral")).forEach(k => grupos.push([k, NOMES[k] || k]));
  let atual = grupos[0]?.[0];
  const mostrar = () => {
    abas.innerHTML = ""; grupos.forEach(([k, rot]) => abas.append(h("button", { type: "button", role: "tab", "aria-selected": k === atual ? "true" : "false", onclick: () => { atual = k; mostrar(); } }, rot)));
    conteudo.innerHTML = "";
    (porPlat[atual] || []).forEach(s => conteudo.append(h("div", { class: "secao-texto" },
      (s.campos.length > 1 || s.campos[0].rot !== s.titulo) && s.titulo !== NOMES[atual] ? h("h3", {}, s.titulo) : null,
      s.campos.map(c => h("div", { class: "campo-texto" }, h("div", { class: "cab" }, h("span", {}, c.rot),
        h("button", { class: "btn mini leve", type: "button", onclick: () => copiar(c.texto) }, ic("copiar", "p"), "Copiar")), h("div", { class: "texto-pronto" }, c.texto))))));
  };
  if (grupos.length) mostrar();
  const dlg = h("dialog", { class: `detalhe ${i.formato}` },
    h("div", { class: "detalhe-grade" },
      h("div", { class: `detalhe-video ${i.formato}` }, h("video", { src: urlR(i.video), controls: true, autoplay: true })),
      h("div", { class: "detalhe-info" },
        h("div", { style: "display:flex;justify-content:space-between;gap:12px;align-items:flex-start" },
          h("div", {}, h("div", { style: "display:flex;gap:8px;align-items:center;margin-bottom:6px" }, h("span", { class: "etiqueta escura" }, h("span", { class: "ponto-canal", style: `background:${corCanal(i.canal)}` }), i.canal_nome || nomeCanal(i.canal)), h("span", { class: "etiqueta" }, i.origem)),
            h("h2", {}, i.titulo), h("p", { class: "apagado" }, `${i.formato} · ${brl(i.tamanho_mb, 0)} MB`)),
          h("button", { class: "btn leve", "aria-label": "Fechar", onclick: () => dlg.close() }, "Fechar")),
        (i.pendencias || []).length ? h("div", { class: "chips-mini", style: "margin-top:10px" }, i.pendencias.map(p => h("span", { class: "etiqueta sinal" }, ic("alerta", "p"), p))) : null,
        h("div", { class: "detalhe-acoes" }, i.arquivos.map(a => baixar(a.url, a.rot)), i.origem === "Corte de live" ? h("a", { class: "btn mini leve", href: i.href, onclick: () => dlg.close() }, "Abrir a live") : null),
        boxEstado,
        i.capas.length ? h("div", {}, h("div", { class: "bloco-titulo", style: "margin:18px 0 8px" }, h("h3", { style: "margin:0" }, "Capas"),
          h("span", { class: "apagado", style: "font-size:12.5px" }, "Melhorar com IA: Nano Banana, ≈ US$ 0,10 por capa")), gradeCapas) : null,
        grupos.length ? h("div", { class: "textos-abas" }, h("h3", { style: "margin:0 0 10px" }, "Textos pra postar"), abas, conteudo) : h("p", { class: "apagado", style: "margin-top:16px" }, "Sem textos pra postar ainda."))));
  document.body.append(dlg); dlg.addEventListener("close", () => { dlg.remove(); if (location.hash.startsWith("#/biblioteca")) telaBiblioteca(); }); dlg.showModal();
}

// ------------------------------------------------------------ criar do zero (3 passos)
async function telaZero() {
  const [canais, acervo, refs] = await Promise.all([api("GET", "/api/canais"), api("GET", "/api/acervo"), api("GET", "/api/referencias")]);
  tela.innerHTML = "";
  let modo = estado.estiloEscolhido ? "estilo" : estado.refEscolhida ? "referencia" : "diretor", estilo = estado.estiloEscolhido || null, refSel = estado.refEscolhida || "";
  estado.estiloEscolhido = null; estado.refEscolhida = null;
  tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Criar do zero"),
    h("p", { class: "sub" }, "Vídeo novo, sem live. Você diz o assunto e o jeito; o Diretor escreve, mostra o roteiro, narra, anima e renderiza.")),
    h("a", { class: "btn leve", href: "#/biblioteca" }, ic("filme"), "Vídeos prontos")));
  const tema = h("textarea", { id: "z-tema", rows: 3, placeholder: "Ex.: por que o Palmeiras ganha dinheiro com jogador que nem joga mais lá" });
  if (estado.temaZero) { tema.value = estado.temaZero; estado.temaZero = ""; }
  const passo1 = h("section", { class: "etapa-form" }, h("h2", {}, h("span", { class: "num" }, "1"), "Sobre o que é"),
    h("div", { class: "campo" }, h("label", { for: "z-tema" }, "Assunto do vídeo"), tema),
    h("div", { class: "linha-campos" },
      h("div", {}, h("label", { for: "z-canal" }, "Canal"), sel("z-canal", canais.filter(c => c.id !== "padrao").map(c => [c.id, c.nome]), estado.canal !== "todos" ? estado.canal : canais.find(c => c.id !== "padrao")?.id)),
      h("div", {}, h("label", { for: "z-fmt" }, "Formato"), sel("z-fmt", [["vertical", "Vertical 1080x1920"], ["horizontal", "Horizontal 1920x1080"], ["os-dois", "Os dois"]], "vertical")),
      h("div", {}, h("label", { for: "z-dur" }, "Duração"), sel("z-dur", [["30 a 45 segundos", "30 a 45 s"], ["45 a 60 segundos", "45 a 60 s"], ["60 a 90 segundos", "60 a 90 s"], ["2 a 3 minutos", "2 a 3 min"], ["8 a 10 minutos", "8 a 10 min"]], "60 a 90 segundos"))));
  // material do usuário (fotos, escudos, vídeos): sobe pra filmes/_entrada/<pasta>/
  const pastaMat = "z-" + new Date().toISOString().slice(0, 16).replace(/\D/g, "");
  const enviados = [];
  const listaEnv = h("div", { class: "arquivos-enviados" });
  const escolher = h("input", { type: "file", multiple: true, hidden: true, accept: "image/*,video/*,audio/*,.pdf,.txt,.md", onchange: (e) => subir(e.target.files) });
  const soltar = h("div", { class: "soltar", role: "button", tabindex: "0", onclick: () => escolher.click(), onkeydown: (e) => { if (e.key === "Enter" || e.key === " ") escolher.click(); } },
    ic("upload"), h("div", {}, h("b", {}, "Fotos, escudos ou vídeos pro vídeo"), " · arraste aqui ou clique"), escolher);
  soltar.addEventListener("dragover", (e) => { e.preventDefault(); soltar.classList.add("sobre"); });
  soltar.addEventListener("dragleave", () => soltar.classList.remove("sobre"));
  soltar.addEventListener("drop", (e) => { e.preventDefault(); soltar.classList.remove("sobre"); subir(e.dataTransfer.files); });
  async function subir(arquivos) {
    for (const f of arquivos) {
      const chip = h("span", { class: "etiqueta" }, ic("relogio", "p"), f.name); listaEnv.append(chip);
      try {
        const r = await fetch(`/api/material?pasta=${pastaMat}&nome=${encodeURIComponent(f.name)}`, { method: "POST", body: f });
        const d = await r.json(); if (!r.ok) throw new Error(d.erro || "falhou");
        enviados.push(d.caminho); chip.replaceChildren(ic("check", "p"), f.name);
      } catch (e) { chip.className = "etiqueta erro"; chip.replaceChildren(ic("alerta", "p"), `${f.name}: ${e.message}`); }
    }
  }
  passo1.append(h("div", { class: "campo", style: "margin:14px 0 0" }, h("label", {}, "Material (opcional)"), soltar, listaEnv));
  // passo 2
  const area2 = h("div", {});
  const seg2 = h("div", { class: "segmentado", role: "tablist" });
  const resumo2 = h("p", { class: "escolha-atual" });
  const desenhar2 = () => {
    seg2.innerHTML = "";
    [["diretor", "brilho", "O Diretor escolhe"], ["estilo", "paleta", "Um estilo do acervo"], ["referencia", "alvo", "Seguir uma referência"]].forEach(([id, icone, rot]) =>
      seg2.append(h("button", { type: "button", role: "tab", "aria-selected": modo === id ? "true" : "false", onclick: () => { modo = id; desenhar2(); } }, ic(icone), rot)));
    area2.innerHTML = "";
    if (modo === "diretor") area2.append(h("p", { class: "apagado" }, "O Diretor escolhe o estilo que combina com o assunto e o canal, e explica a escolha junto com o roteiro."));
    if (modo === "estilo") {
      const grade = h("div", { class: "grade-estilos compacta" });
      const mostrar = (lista) => { grade.innerHTML = ""; lista.slice(0, 200).forEach(e => grade.append(cartaoEstilo(e, (x) => { estilo = (estilo && estilo.id === x.id) ? null : x; desenhar2(); }, estilo && estilo.id === e.id))); };
      area2.append(filtroAcervo(acervo, mostrar), grade);
    }
    if (modo === "referencia") {
      if (!refs.length) area2.append(h("div", { class: "vazio" }, h("p", {}, "Nenhuma referência ainda. Cole o link de um vídeo viral na tela Início pra analisar."), h("a", { class: "btn", href: "#/referencias" }, "Ir pra Referências")));
      else area2.append(h("div", { class: "grade-refs" }, refs.map(r => h("button", { type: "button", class: `cartao-ref ${refSel === r.nome ? "sel" : ""}`, onclick: () => { refSel = refSel === r.nome ? "" : r.nome; desenhar2(); } },
        h("div", { class: "cartao-midia" }, h("img", { src: `/ref/${encodeURIComponent(r.nome)}/gancho.jpg`, alt: "", loading: "lazy", onerror: (e) => e.target.replaceWith(ic("alvo", "g")) })),
        h("div", { class: "cartao-corpo" }, h("b", {}, (r.descricao || r.nome).slice(0, 70)), h("span", { class: r.receita ? "etiqueta ok" : "etiqueta" }, r.receita ? "receita pronta" : "sem receita ainda"),
          h("span", { class: "apagado", style: "font-size:13px" }, [r.autor, r.ficha && `${Math.round(r.ficha.duracao)} s`, r.ritmo && `${r.ritmo.cortes_por_minuto} cortes/min`].filter(Boolean).join(" · ")))))));
    }
    resumo2.textContent = modo === "estilo" ? (estilo ? `Escolhido: ${estilo.nome} (${estilo.fonte})` : "Escolha um estilo abaixo.")
      : modo === "referencia" ? (refSel ? `Seguindo o formato de: ${refSel}` : "Escolha uma referência abaixo.") : "";
  };
  const passo2 = h("section", { class: "etapa-form" }, h("h2", {}, h("span", { class: "num" }, "2"), "Como vai ficar"), seg2, resumo2, area2);
  desenhar2();
  // passo 3
  const rot = h("input", { type: "checkbox", id: "z-rot", checked: true });
  const pedir = h("button", { class: "btn gravar grande", type: "button", onclick: () => {
    if (!tema.value.trim()) { aviso("Escreva o assunto do vídeo."); tema.focus(); return; }
    if (modo === "estilo" && !estilo) { aviso("Escolha um estilo, ou deixe o Diretor escolher."); return; }
    if (modo === "referencia" && !refSel) { aviso("Escolha uma referência, ou deixe o Diretor escolher."); return; }
    const partes = [`Crie um vídeo do zero (skill video-do-zero) sobre: ${tema.value.trim()}.`,
      `Canal: ${$("#z-canal").value}. Formato: ${$("#z-fmt").value}. Duração: ${$("#z-dur").value}.`,
      modo === "estilo" ? `Estilo escolhido: "${estilo.nome}" (${estilo.fonte}). Leia a ficha do estilo em ${estilo.caminho} antes do roteiro e siga ela${estilo.motor ? ` (motor: ${estilo.motor}${estilo.slug ? `, estilo ${estilo.slug}` : ""})` : ""}.` : "",
      modo === "referencia" ? `Siga o formato da referência ${refSel} (referencias/${refSel}/receita.md; se não houver receita, faça a engenharia reversa antes).` : "",
      modo === "diretor" ? "Escolha o estilo e o motor que combinam com o tema (o acervo está em terceiros/acervo/indice.json) e explique a escolha." : "",
      enviados.length ? `Material que eu enviei (use, com crédito quando for de terceiros): ${enviados.join(", ")}. Mova pra pasta material/ do filme.` : "",
      rot.checked ? "Me mostre o roteiro antes de gravar a voz e pare até eu aprovar." : "Siga direto até o vídeo pronto."];
    estado.enviarDiretor?.(partes.filter(Boolean).join(" "));
    aviso("Pedido enviado ao Diretor. Acompanhe ao lado.");
    document.querySelector(".diretor")?.scrollIntoView({ behavior: "smooth", block: "start" });
  } }, ic("brilho"), "Pedir o vídeo");
  const passo3 = h("section", { class: "etapa-form" }, h("h2", {}, h("span", { class: "num" }, "3"), "Pedir"),
    h("label", { class: "check", for: "z-rot" }, rot, "Me mostrar o roteiro antes de gravar a voz (recomendado: a voz gasta crédito)"),
    h("div", { style: "margin-top:14px" }, pedir));
  tela.append(h("div", { class: "estacao" }, h("div", { class: "form-zero" }, passo1, passo2, passo3),
    painelDiretor({ chave: "_zero", descricao: "Aqui o Diretor cria vídeos do zero e conversa sobre roteiro, estilo e render.",
      placeholder: "Ex.: aprovado, pode gravar a voz", atalhos: [["Aprovar o roteiro", "Roteiro aprovado. Pode seguir até o vídeo pronto."], ["Mudar o gancho", "Me dê 3 opções de gancho mais fortes pro roteiro atual."]],
      aoTerminar: () => {} })));
}


// ------------------------------------------------------------ painel (desempenho dos canais) — primeira tela
const fmtN = (x) => x == null ? "—" : Number(x).toLocaleString("pt-BR");
const curto = (x) => x == null ? "—" : x >= 1e6 ? (x / 1e6).toLocaleString("pt-BR", { maximumFractionDigits: 1 }) + " mi" : x >= 1e4 ? Math.floor(x / 1e3).toLocaleString("pt-BR") + " mil" : fmtN(x);
const dataBR = (d) => d ? `${d.slice(6, 8)}/${d.slice(4, 6)}` : "—";
const delta = (v, base) => v == null ? h("span", { class: "base" }, base) : h("span", { class: `base ${v > 0 ? "sobe" : ""}` }, `${v > 0 ? "+" : ""}${fmtN(v)} em 7 dias`);
async function telaPainel(espera = false) {
  const comYT = estado.canais.filter(c => c.youtube);
  if (!comYT.length) { tela.innerHTML = ""; tela.append(h("div", { class: "vazio" }, h("h2", {}, "Nenhum canal com YouTube configurado"), h("p", {}, "Em Canais, preencha o @ do YouTube do canal."), h("a", { class: "btn", href: "#/canais" }, "Abrir Canais"))); return; }
  const cid = comYT.some(c => c.id === estado.canal) ? estado.canal : comYT[0].id;
  if (!tela.querySelector(".kpis")) { tela.innerHTML = ""; tela.append(h("p", { class: "apagado", style: "padding:24px 0" }, "Carregando os números do canal…")); }
  // a Biblioteca pode demorar na primeira leitura depois de ligar o PC: o Painel não espera por ela
  const bibP = api("GET", "/api/biblioteca").catch(() => null);
  const r = await api("GET", `/api/desempenho?canal=${cid}`);
  tela.innerHTML = "";
  const atualizar = async () => { await tarefa(api("POST", "/api/desempenho/atualizar", { canal: cid }), "Atualizando os números do YouTube. Leva um minuto."); };
  tela.append(h("div", { class: "cabeca" },
    h("div", {}, h("p", { class: "saudacao-sub" }, `${new Date().getHours() < 12 ? "Bom dia" : new Date().getHours() < 18 ? "Boa tarde" : "Boa noite"} · desempenho no YouTube`),
      h("h1", { class: "saudacao", style: "margin-bottom:0" }, r.nome || nomeCanal(cid), " ", h("span", { class: "apagado", style: "font-weight:500;font-size:20px" }, r.handle || ""))),
    h("div", { class: "acoes-cabeca" },
      comYT.length > 1 ? h("div", { class: "filtros" }, comYT.map(c => h("button", { type: "button", "aria-selected": c.id === cid ? "true" : "false", onclick: () => { estado.canal = c.id; localStorage.setItem("canal", c.id); $("#canal-global").value = c.id; pintarCanal(); telaPainel(); } }, c.nome))) : null,
      h("span", { class: "etiqueta" }, r.atualizando ? "atualizando…" : r.atualizado ? `atualizado ${r.atualizado.slice(8, 10)}/${r.atualizado.slice(5, 7)} ${r.atualizado.slice(11)}` : "sem dados"),
      h("button", { class: "btn", onclick: atualizar }, ic("relogio", "p"), "Atualizar"),
      h("a", { class: "btn gravar", href: "#/producao" }, ic("mais", "p"), "Novo vídeo"))));
  if (r.vazio) { tela.append(h("div", { class: "vazio" }, h("h2", {}, "Buscando os números do canal"), h("p", {}, "A primeira leitura leva um minuto. A tela atualiza sozinha."))); if (!espera) setTimeout(() => location.hash === "" || location.hash === "#/" ? telaPainel(true) : null, 60000); return; }

  // KPIs
  const praV = h("span", { class: "v" }, "…"), praB = h("span", { class: "base" }, "lendo a Biblioteca");
  bibP.then(bib => {
    if (!bib) { praV.textContent = "—"; praB.textContent = "Biblioteca indisponível"; return; }
    praV.textContent = bib.filter(i => i.canal === cid && !i.apagado && situacao(i) === "pra-postar").length;
    praB.textContent = "prontos na Biblioteca";
  });
  tela.append(h("div", { class: "kpis" },
    h("div", { class: "kpi" }, h("span", { class: "rot" }, "Inscritos", ic("tv")), h("span", { class: "v" }, fmtN(r.inscritos)), delta(r.inscritos_7d, "crescimento aparece com 7 dias de fotos")),
    h("div", { class: "kpi" }, h("span", { class: "rot" }, "Visualizações", ic("play")), h("span", { class: "v" }, curto(r.views_total)), delta(r.views_7d, `${fmtN(r.views_total)} somando os vídeos`)),
    h("div", { class: "kpi" }, h("span", { class: "rot" }, "Média por Short", ic("filme")), h("span", { class: "v" }, curto(r.media_short)), h("span", { class: "base" }, `vídeo longo: ${curto(r.media_longo)} · ${r.n_shorts} Shorts, ${r.n_videos - r.n_shorts} longos`)),
    h("a", { class: "kpi", href: "#/biblioteca" }, h("span", { class: "rot" }, "Pra postar", ic("enviado")), praV, praB)));

  // gráfico: views por vídeo (ordem de publicação), o melhor aceso
  const vids = r.videos.slice().sort((a, b) => (a.data || "").localeCompare(b.data || "")).slice(-24);
  const maxV = Math.max(1, ...vids.map(v => v.views || 0));
  const melhor = r.videos.slice().sort((a, b) => (b.views || 0) - (a.views || 0))[0];
  const W = 640, H = 220, gap = 6, bw = (W - gap * (vids.length - 1)) / Math.max(1, vids.length);
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H + 24}`); svg.setAttribute("class", "grafico-barras"); svg.setAttribute("role", "img"); svg.setAttribute("aria-label", "Visualizações por vídeo");
  vids.forEach((v, k) => {
    const hh = Math.max(3, (v.views || 0) / maxV * H), x = k * (bw + gap), y = H - hh;
    const g = document.createElementNS(svg.namespaceURI, "g"); g.setAttribute("class", `barra-v ${v.id === melhor.id ? "melhor" : ""} ${v.tipo}`);
    const rect = document.createElementNS(svg.namespaceURI, "rect");
    Object.entries({ x, y, width: bw, height: hh, rx: Math.min(8, bw / 2) }).forEach(([a, b]) => rect.setAttribute(a, b));
    const t = document.createElementNS(svg.namespaceURI, "title"); t.textContent = `${v.titulo}\n${fmtN(v.views)} views · ${v.tipo === "short" ? "Short" : "longo"} · ${dataBR(v.data)}`;
    g.append(t, rect);
    if (k % Math.ceil(vids.length / 8) === 0) { const tx = document.createElementNS(svg.namespaceURI, "text"); tx.setAttribute("x", x + bw / 2); tx.setAttribute("y", H + 18); tx.setAttribute("text-anchor", "middle"); tx.textContent = dataBR(v.data); g.append(tx); }
    g.addEventListener("click", () => window.open(v.url, "_blank"));
    svg.append(g);
  });
  const grade = h("div", { class: "inicio-grade" });
  const esq = h("div", { class: "coluna" }), dir = h("div", { class: "coluna" });
  esq.append(h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Visualizações por vídeo"),
    h("span", { class: "legenda-g" }, h("i", { class: "q short" }), "Short", h("i", { class: "q longo" }), "longo", h("i", { class: "q melhor" }), "melhor")), svg));
  // tabela de vídeos recentes
  const linhas = r.videos.slice(0, 12);
  esq.append(h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Vídeos recentes"), h("a", { href: `https://www.youtube.com/${r.handle}`, target: "_blank", rel: "noopener" }, "Abrir o canal")),
    h("div", { class: "tabela-rolagem" }, h("table", { class: "tabela plana" },
      h("thead", {}, h("tr", {}, h("th", {}, "Vídeo"), h("th", {}, "Data"), h("th", { class: "num" }, "Views"), h("th", { class: "num" }, "7 dias"), h("th", { class: "num" }, "Curtidas"), h("th", { class: "num" }, "Coment."))),
      h("tbody", {}, linhas.map(v => h("tr", {},
        h("td", {}, h("a", { class: "video-linha", href: v.url, target: "_blank", rel: "noopener" }, h("img", { src: v.miniatura, alt: "", loading: "lazy" }),
          h("span", {}, h("b", {}, v.titulo), h("small", {}, v.tipo === "short" ? "Short" : `longo · ${Math.round((v.duracao || 0) / 60)} min`)))),
        h("td", {}, dataBR(v.data)), h("td", { class: "num" }, h("b", {}, fmtN(v.views))), h("td", { class: "num" }, v.views_7d == null ? "—" : `+${fmtN(v.views_7d)}`),
        h("td", { class: "num" }, fmtN(v.curtidas)), h("td", { class: "num" }, fmtN(v.comentarios)))))))));
  // destaque: melhor vídeo
  dir.append(h("div", { class: "cartao-escuro" }, h("span", { class: "apagado", style: "font-size:13px" }, "Melhor vídeo do canal"),
    h("a", { class: "melhor-video", href: melhor.url, target: "_blank", rel: "noopener" }, h("img", { src: melhor.miniatura, alt: "" }),
      h("div", {}, h("b", {}, melhor.titulo), h("div", { class: "v-grande" }, curto(melhor.views), h("small", {}, " views")),
        h("div", { class: "det" }, `${melhor.tipo === "short" ? "Short" : "Vídeo longo"} · ${dataBR(melhor.data)} · ${fmtN(melhor.curtidas)} curtidas`)))));
  // shorts x longos
  const vs = r.videos.filter(v => v.tipo === "short").reduce((a, v) => a + (v.views || 0), 0), vl = r.views_total - vs;
  dir.append(h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Shorts x longos"), h("span", { class: "apagado", style: "font-size:12.5px" }, "parte das views")),
    h("div", { class: "barra-dividida" }, h("i", { class: "short", style: `width:${100 * vs / Math.max(1, r.views_total)}%` }), h("i", { class: "longo", style: `width:${100 * vl / Math.max(1, r.views_total)}%` })),
    h("div", { class: "dividida-leg" }, h("span", {}, h("b", {}, `${Math.round(100 * vs / Math.max(1, r.views_total))}%`), ` Shorts · ${r.n_shorts} vídeos`), h("span", {}, h("b", {}, `${Math.round(100 * vl / Math.max(1, r.views_total))}%`), ` longos · ${r.n_videos - r.n_shorts}`))));
  // por mês
  if (r.por_mes.length) {
    const mx = Math.max(1, ...r.por_mes.map(m => m.views));
    dir.append(h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Por mês de publicação")),
      h("div", { class: "barras-canal" }, r.por_mes.map(m => h("div", { class: "barra-canal" }, h("span", {}, m.mes),
        h("span", { class: "trilho-b", title: `${fmtN(m.views)} views em ${m.videos} vídeos` }, h("i", { class: "post", style: `width:${100 * m.views / mx}%` })),
        h("span", { class: "num", style: "text-align:right;color:var(--apagado)" }, curto(m.views)))))));
  }
  // vidIQ
  const vq = r.vidiq;
  dir.append(h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "vidIQ"), vq ? h("span", { class: "etiqueta ok" }, "conectado") : h("span", { class: "etiqueta" }, "sem dados")),
    vq ? h("div", { class: "prontidao" },
      h("div", { class: "pr ok" }, ic("check"), h("div", {}, h("b", {}, `${fmtN(vq.views_canal)} views no canal`), h("span", {}, `contagem do YouTube Studio em ${vq.quando.slice(8, 10)}/${vq.quando.slice(5, 7)}`))),
      h("div", { class: "pr falta" }, ic("alerta"), h("div", {}, h("b", {}, "Retenção, tráfego e receita"), h("span", {}, vq.nota || "Peça ao Diretor: \"atualiza o desempenho com o vidIQ\".")))) : h("p", { class: "apagado" }, "Peça ao Diretor: \"atualiza o desempenho com o vidIQ\".")));
  grade.append(esq, dir); tela.append(grade);
  if (r.atualizando) setTimeout(() => { if (location.hash === "" || location.hash === "#/") telaPainel(true); }, 70000);
}

// ------------------------------------------------------------ planejamento (plano do canal, guia do YouTube e retrato)
// markdown simples dos nossos docs: títulos, listas, tabelas, negrito, código e link
function md(txt) {
  const rico = (s) => {
    const e = document.createElement("span");
    s.split(/(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\(https?:[^)]+\))/).forEach(p => {
      if (!p) return;
      const l = p.match(/^\[([^\]]+)\]\((https?:[^)]+)\)$/);
      if (l) e.append(h("a", { href: l[2], target: "_blank", rel: "noopener" }, l[1]));
      else if (p.startsWith("**")) e.append(h("b", {}, p.slice(2, -2)));
      else if (p.startsWith("`")) e.append(h("code", {}, p.slice(1, -1)));
      else e.append(p);
    });
    return e;
  };
  const fora = h("div", { class: "doc" }), L = String(txt || "").replace(/\r/g, "").split("\n");
  const cel = (l) => l.trim().replace(/^\||\|$/g, "").split("|").map(c => c.trim());
  const item = /^(\s*)([-*]|\d+\.)\s+(.*)$/;
  for (let i = 0; i < L.length;) {
    const l = L[i];
    if (!l.trim()) { i++; continue; }
    const t = l.match(/^(#{1,4})\s+(.*)$/);
    if (t) { fora.append(h("h" + Math.min(4, t[1].length + 1), {}, rico(t[2]))); i++; continue; }
    if (l.trim().startsWith("|")) {
      const linhas = []; while (i < L.length && L[i].trim().startsWith("|")) linhas.push(cel(L[i++]));
      const cab = linhas[0], corpo = linhas.slice(1).filter(r => !r.every(c => /^:?-+:?$/.test(c)));
      fora.append(h("div", { class: "tabela-rolagem" }, h("table", { class: "tabela plana" },
        cab.some(Boolean) ? h("thead", {}, h("tr", {}, cab.map(c => h("th", {}, rico(c))))) : null,
        h("tbody", {}, corpo.map(r => h("tr", {}, r.map(c => h("td", {}, rico(c)))))))));
      continue;
    }
    if (item.test(l)) {
      const ord = /^\s*\d+\./.test(l), lista = h(ord ? "ol" : "ul"); let ult = null, sub = null;
      while (i < L.length && L[i].trim()) {
        const m = L[i].match(item);
        if (m && m[1].length >= 2 && ult) { sub = sub || ult.appendChild(h("ul")); sub.append(h("li", {}, rico(m[3]))); }
        else if (m) { sub = null; ult = h("li"); ult.dataset.t = m[3]; lista.append(ult); }
        else if (ult) { const alvo = sub ? null : ult; if (alvo) alvo.dataset.t += " " + L[i].trim(); else sub.lastChild.append(" ", rico(L[i].trim())); }
        i++;
      }
      [...lista.children].forEach(li => { li.prepend(rico(li.dataset.t)); delete li.dataset.t; });
      fora.append(lista); continue;
    }
    const par = []; while (i < L.length && L[i].trim() && !/^#{1,4}\s|^\s*\|/.test(L[i]) && !(par.length && item.test(L[i]))) par.push(L[i++].trim());
    fora.append(h("p", {}, rico(par.join(" "))));
  }
  return fora;
}
const TEMAS_P = { mundo: "Mundo", historia: "História", brasileiros: "Brasileiros e Seleção", brasil: "Clubes do Brasil" };
const PASSOS_P = [["", "A fazer"], ["roteiro", "No roteiro"], ["pronto", "Pronto"], ["publicado", "Publicado"]];
async function telaPlanejamento(aba) {
  aba = ["guia", "retrato"].includes(aba) ? aba : "plano";
  const cid = estado.canal && estado.canal !== "todos" ? estado.canal : "classico-433";
  let d;
  try { d = await api("GET", `/api/planejamento?canal=${encodeURIComponent(cid)}`); }
  catch { tela.innerHTML = ""; tela.append(h("div", { class: "vazio" }, h("h2", {}, "Falta reiniciar o estúdio"), h("p", {}, "Esta aba é nova. Feche o estúdio e abra de novo para ela funcionar."))); return; }
  if (!location.hash.startsWith("#/planejamento")) return;
  tela.innerHTML = "";
  if (d.vazio) { tela.append(h("div", { class: "vazio" }, h("h2", {}, `${nomeCanal(cid)} ainda não tem planejamento`), h("p", {}, "O primeiro é o do O Clássico 433. Peça ao Diretor: \"monta o planejamento deste canal com a skill gestor-youtube\"."))); return; }
  const P = d.plano, est = d.estado;
  const dm = (x) => `${x.slice(8, 10)}/${x.slice(5, 7)}`;
  const hoje = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
  const marcar = async (chave, valor) => { try { Object.keys(est).forEach(k => delete est[k]); Object.assign(est, await api("PUT", "/api/planejamento/estado", { canal: cid, chave, valor })); andamento(); aviso("Salvo."); return true; } catch (e) { aviso(e.message, 6000); return false; } };
  const titulo = (t, s) => h("div", { class: "plano-tit" }, h("h2", {}, t), s ? h("p", { class: "apagado" }, s) : null);
  const bloco = (cls, ...f) => h("section", { class: "painel " + cls }, f);

  tela.append(h("div", { class: "cabeca" },
    h("div", {}, h("h1", {}, "Planejamento"), h("p", { class: "sub" }, `${nomeCanal(cid)} · ${P.periodo}`)),
    h("div", { class: "acoes-cabeca" }, h("button", { class: "btn", onclick: () => window.print() }, ic("arquivo", "p"), "Salvar em PDF"))));
  tela.append(h("div", { class: "filtros plano-abas", role: "tablist", "aria-label": "Partes do planejamento" },
    [["plano", "O plano"], ["guia", "Como o YouTube funciona"], ["retrato", "Retrato do canal"]].map(([k, n]) =>
      h("button", { type: "button", role: "tab", "aria-selected": k === aba ? "true" : "false", onclick: () => { location.hash = k === "plano" ? "#/planejamento" : "#/planejamento/" + k; } }, n))));

  // --- o plano
  const plano = h("div", { class: "plano-parte", hidden: aba !== "plano" });
  plano.append(h("section", { class: "cartao-escuro plano-frase" }, h("p", { class: "f" }, P.frase), h("ul", {}, P.resumo.map(r => h("li", {}, r))), h("p", { class: "quem" }, h("b", {}, "Para quem: "), P.publico)));
  const contagem = h("span", { class: "etiqueta" });
  const andamento = () => { const t = P.semanas.flatMap(s => s.longos); contagem.textContent = `${t.filter(l => est[l.id] === "publicado").length} de ${t.length} longos publicados`; };
  andamento();

  plano.append(bloco("", titulo("Como falar do mundo todo e crescer", "Canais brasileiros pequenos que fizeram isso nas últimas semanas."),
    h("div", { class: "tabela-rolagem" }, h("table", { class: "tabela plana" }, h("thead", {}, h("tr", {}, h("th", {}, "Vídeo"), h("th", { class: "num" }, "Inscritos"), h("th", { class: "num" }, "Views"), h("th", {}, "O que aprender"))),
      h("tbody", {}, P.provas.map(v => h("tr", {}, h("td", {}, h("a", { href: `https://www.youtube.com/watch?v=${v.id}`, target: "_blank", rel: "noopener" }, h("b", {}, v.titulo)), h("small", { class: "bloco-p apagado" }, v.canal)),
        h("td", { class: "num" }, fmtN(v.insc)), h("td", { class: "num" }, h("b", {}, curto(v.views))), h("td", {}, v.licao)))))),
    h("p", { class: "plano-nota" }, P.provas_nota)));

  plano.append(bloco("", titulo("O que o nosso canal já mostrou", "Os nossos Shorts, por assunto."),
    h("div", { class: "tabela-rolagem" }, h("table", { class: "tabela plana" }, h("thead", {}, h("tr", {}, ["Assunto", "Shorts", "Views do vídeo típico", "Continuaram", "Assistido", "Inscritos por mil views"].map((x, i) => h("th", { class: i ? "num" : null }, x)))),
      h("tbody", {}, P.nossos.linhas.map(l => h("tr", {}, l.map((c, i) => h("td", { class: i ? "num" : null }, i ? String(c) : h("b", {}, c)))))))),
    h("p", { class: "plano-nota" }, P.nossos.leitura)));

  plano.append(bloco("", titulo("A mistura de assuntos", "Vale para os vídeos longos. O teste livre fica em 1 Short por semana."),
    h("div", { class: "mistura-barra", "aria-hidden": "true" }, P.mistura.map((m, i) => h("i", { class: "m" + i, style: `width:${m.pct}%` }, `${m.pct}%`))),
    h("div", { class: "plano-cols" }, P.mistura.map((m, i) => h("div", {}, h("h3", {}, h("i", { class: "q-m m" + i }), `${m.nome}, ${m.pct}%`), h("p", { class: "apagado" }, m.oque))))));

  plano.append(bloco("", titulo("As séries", "Mesmo molde de capa e título, para a pessoa reconhecer e voltar."),
    h("div", { class: "plano-series" }, P.series.map(s => h("div", {}, h("h3", {}, s.nome), h("p", { class: "quando" }, `${s.formato}, ${s.dia}`), h("p", {}, s.oque), h("p", { class: "apagado" }, "Estilo: ", s.estilo))))));

  const nomeSerie = Object.fromEntries(P.series.map(s => [s.id, s.nome]));
  plano.append(bloco("plano-cal", h("div", { class: "bloco-titulo" }, titulo("Calendário, semana a semana", "2 longos e 4 Shorts. Marque o andamento de cada longo."), contagem),
    P.semanas.map(s => h("article", { class: "semana" + (s.de <= hoje && hoje <= s.ate ? " agora" : "") },
      h("div", { class: "quando-s" }, h("b", {}, `Semana ${s.n}`), h("span", {}, `${dm(s.de)} a ${dm(s.ate)}`), s.de <= hoje && hoje <= s.ate ? h("span", { class: "etiqueta lima" }, "agora") : null),
      h("div", { class: "oque-s" }, h("p", { class: "evento" }, s.evento),
        s.longos.map(l => { const sel = h("select", { "aria-label": `Andamento: ${l.titulo}` }, PASSOS_P.map(([v, n]) => h("option", { value: v, selected: (est[l.id] || "") === v }, n)));
          const linha = h("div", { class: "longo-s", "data-passo": est[l.id] || "" }, h("div", {}, h("b", {}, l.titulo), h("small", {}, `${nomeSerie[l.serie]} · ${TEMAS_P[l.tema]}`)), sel);
          sel.addEventListener("change", async () => { const antes = linha.dataset.passo; if (await marcar(l.id, sel.value)) linha.dataset.passo = sel.value; else sel.value = antes; }); return linha; }),
        h("p", { class: "shorts-s" }, h("b", {}, "Shorts: "), s.shorts)))),
    h("p", { class: "plano-nota" }, P.calendario_nota)));

  plano.append(bloco("", titulo("Depois de março"), h("div", { class: "plano-cols" }, P.horizonte.map(([q, t]) => h("div", {}, h("h3", {}, q), h("p", { class: "apagado" }, t))))));
  plano.append(bloco("", titulo("Como aumentar o alcance"), h("ol", { class: "plano-lista" }, P.alcance.map(a => h("li", {}, h("b", {}, a.titulo), h("p", { class: "apagado" }, a.texto))))));
  plano.append(bloco("", titulo("Arrumar uma vez só", "Ajustes no canal, feitos no YouTube Studio."), h("div", { class: "plano-check" }, P.checklist.map(c => {
    const cx = h("input", { type: "checkbox", checked: est[c.id] === "feito" }); cx.addEventListener("change", async () => { if (!await marcar(c.id, cx.checked ? "feito" : "")) cx.checked = !cx.checked; });
    return h("label", {}, cx, h("span", {}, c.texto)); }))));
  plano.append(bloco("", titulo("Metas"), h("div", { class: "tabela-rolagem" }, h("table", { class: "tabela plana" }, h("thead", {}, h("tr", {}, ["O que medir", "Hoje", "Semana 6", "Semana 13"].map((x, i) => h("th", { class: i ? "num" : null }, x)))),
    h("tbody", {}, P.metas.map(l => h("tr", {}, l.map((c, i) => h("td", { class: i ? "num" : null }, i ? c : h("b", {}, c)))))))), h("p", { class: "plano-nota" }, P.metas_nota)));
  plano.append(bloco("", titulo("Quando decidir"), h("div", { class: "plano-cols" }, P.decisoes.map(([q, t]) => h("div", {}, h("h3", {}, q), h("p", { class: "apagado" }, t)))), h("p", { class: "plano-nota atencao" }, h("b", {}, "O risco: "), P.risco)));
  plano.append(h("p", { class: "plano-fontes apagado" }, "Fontes: ", P.fontes.map(([n, u], i) => [i ? ", " : "", h("a", { href: u, target: "_blank", rel: "noopener" }, n)]), "."));

  // --- guia e retrato (na tela, uma parte por vez; no PDF saem as três)
  tela.append(plano,
    h("div", { class: "plano-parte", hidden: aba !== "guia" }, bloco("", d.guia ? md(d.guia) : h("p", {}, "Guia não encontrado."))),
    h("div", { class: "plano-parte", hidden: aba !== "retrato" }, bloco("", d.retrato ? md(d.retrato) : h("p", {}, "Retrato não encontrado."))));
}

// ------------------------------------------------------------ início (produção)
function tipoDoTexto(t) {
  t = (t || "").trim();
  if (!t) return null;
  if (/^https?:\/\//i.test(t)) return /instagram\.com|tiktok\.com|\/shorts\/|facebook\.com\/reel/i.test(t) ? "modelar" : "cortar";
  if (/^[a-z]:\\|^\/|\.(mp4|mov|mkv|webm)$/i.test(t)) return "cortar";
  return "zero";
}
async function seguir(caminho, texto) {
  texto = (texto || "").trim();
  if (caminho === "cortar") return novaLive(/^https?:|^[a-z]:\\|\.(mp4|mov|mkv|webm)$/i.test(texto) ? texto : "");
  if (caminho === "modelar") {
    if (!/^https?:/i.test(texto)) { location.hash = "#/referencias"; return; }
    const id = (texto.match(/(reel|p|shorts|video)\/([\w-]{5,})/i) || [])[2] || Date.now().toString(36);
    const r = await tarefa(api("POST", "/api/referencias", { nome: ("ref-" + id).toLowerCase().slice(0, 40), fonte: texto }), "Baixando e analisando a referência. Leva uns minutos.");
    if (r) location.hash = `#/referencias/${r.nome}`;
    return;
  }
  estado.temaZero = texto; location.hash = "#/zero";
}
async function telaInicio() {
  const hora = new Date().getHours();
  const ola = hora < 12 ? "Bom dia" : hora < 18 ? "Boa tarde" : "Boa noite";
  tela.innerHTML = "";
  const entrada = h("input", { id: "comando", type: "text", autocomplete: "off", "aria-label": "Link ou ideia do vídeo",
    placeholder: "Cole o link de uma live ou de um vídeo que viralizou, ou descreva o vídeo que você quer" });
  const CAM = [["cortar", "tesoura", "Cortar uma live"], ["zero", "brilho", "Criar do zero"], ["modelar", "alvo", "Modelar um vídeo viral"]];
  const chips = h("div", { class: "caminhos", role: "group", "aria-label": "O que fazer" }, CAM.map(([id, icone, rot]) =>
    h("button", { type: "button", class: "caminho", "data-c": id, onclick: () => seguir(id, entrada.value) }, ic(icone), rot)));
  const marcarC = () => { const t = tipoDoTexto(entrada.value); $$(".caminho", chips).forEach(b => b.classList.toggle("sugerido", b.dataset.c === t)); };
  entrada.addEventListener("input", marcarC);
  const form = h("form", { class: "comando", onsubmit: (e) => { e.preventDefault(); const t = tipoDoTexto(entrada.value); if (!t) return entrada.focus(); seguir(t, entrada.value); } },
    ic("link"), entrada, h("button", { class: "btn gravar grande", type: "submit" }, "Começar"));
  const canalTxt = estado.canal === "todos" ? "todos os canais" : nomeCanal(estado.canal);
  tela.append(h("p", { class: "saudacao-sub" }, `${ola} · ${canalTxt}`), h("h1", { class: "saudacao" }, "O que vamos produzir hoje?"), form, chips);
  const kpis = h("div", { class: "kpis" });
  const grade = h("div", { class: "inicio-grade" });
  const esq = h("div", { class: "coluna" }), dir = h("div", { class: "coluna" });
  grade.append(esq, dir); tela.append(kpis, grade);

  const [bib, lives, filmes, sis, custos] = await Promise.all([api("GET", "/api/biblioteca"), api("GET", "/api/projetos"), api("GET", "/api/filmes"),
    api("GET", "/api/sistema"), api("GET", "/api/custos")].map(p => p.catch(() => null)));
  const vids = (bib || []).filter(i => !i.apagado && doCanal(i));
  const pra = vids.filter(i => situacao(i) === "pra-postar");
  const semana = Date.now() / 1000 - 7 * 86400;
  const post7 = vids.filter(i => postadoEm(i).some(d => new Date(d).getTime() / 1000 > semana)).length;
  const pend = vids.filter(i => (i.pendencias || []).length && situacao(i) === "pra-postar").length;
  const kpi = (rot, icone, v, base, href, atencao) => h("a", { class: `kpi ${atencao ? "atencao" : ""}`, href }, h("span", { class: "rot" }, rot, ic(icone)), h("span", { class: "v" }, v), h("span", { class: "base" }, base));
  kpis.append(kpi("Pra postar", "enviado", pra.length, "vídeos prontos", "#/biblioteca"),
    kpi("Postados", "check", post7, "nos últimos 7 dias", "#/biblioteca"),
    kpi("Com pendência", "alerta", pend, "créditos, capa ou texto", "#/biblioteca", pend > 0),
    kpi("Custo registrado", "moeda", custos ? `R$ ${brl(custos.brl_total, 0)}` : "—", custos ? `US$ ${brl(custos.usd_total, 0)} em API` : "", "#/custos"));

  // fila de postagem
  const listaPost = h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Fila de postagem"), h("a", { href: "#/biblioteca" }, "Biblioteca")));
  if (!pra.length) listaPost.append(h("p", { class: "apagado" }, "Nada esperando pra postar."));
  else {
    const ordem = pra.slice().sort((a, b) => ((a.estado || {}).validade || "9999").localeCompare((b.estado || {}).validade || "9999") || b.mudou - a.mudou);
    listaPost.append(h("div", { class: "lista" }, ordem.slice(0, 7).map(i => h("a", { class: "linha-item", href: "#/biblioteca", onclick: (e) => { e.preventDefault(); detalheVideo(i); } },
      h("div", { class: "tipo", style: `box-shadow: inset 0 -3px 0 ${corCanal(i.canal)}` }, h("b", { style: "font-size:12px" }, SIGLA[i.canal] || "·")),
      h("div", { style: "min-width:0" }, h("div", { class: "nome", style: "text-transform:capitalize" }, i.titulo), h("div", { class: "det" }, `${i.canal_nome || nomeCanal(i.canal)} · ${i.formato}${(i.pendencias || []).length ? " · " + i.pendencias.join(", ") : ""}`)),
      (i.estado || {}).validade ? h("span", { class: "etiqueta sinal" }, "até " + i.estado.validade.slice(5, 10).split("-").reverse().join("/")) : h("span", { class: "etiqueta" }, i.formato)))));
  }
  esq.append(listaPost);

  // continuar de onde parou
  const itens = [];
  for (const l of lives || []) itens.push({ t: l.mudou, ico: "tesoura", nome: l.nome, det: ETAPAS[l.etapa] || l.etapa, href: `#/p/${encodeURIComponent(l.nome)}`, tag: "Live" });
  for (const f of filmes || []) if (!/^_/.test(f.nome)) itens.push({ t: f.mudou, ico: "brilho", nome: f.nome.replace(/^\d{4}-\d{2}-\d{2}-/, ""), det: f.videos.length ? `${f.videos.length} vídeo${f.videos.length > 1 ? "s" : ""}` : "em produção", href: "#/zero", tag: "Do zero" });
  itens.sort((a, b) => b.t - a.t);
  esq.append(h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Continue de onde parou")),
    itens.length ? h("div", { class: "lista" }, itens.slice(0, 6).map(i => h("a", { class: "linha-item", href: i.href },
      h("div", { class: "tipo" }, ic(i.ico)), h("div", { style: "min-width:0" }, h("div", { class: "nome" }, i.nome), h("div", { class: "det" }, i.det)), h("span", { class: "etiqueta" }, i.tag))))
      : h("p", { class: "apagado" }, "Cole um link aí em cima pra começar.")));

  // destaque escuro: o próximo a postar
  const prox = pra.slice().sort((a, b) => ((a.estado || {}).validade || "9999").localeCompare((b.estado || {}).validade || "9999") || b.mudou - a.mudou)[0];
  if (prox) dir.append(h("div", { class: "cartao-escuro" }, h("span", { class: "apagado", style: "font-size:13px" }, "Próximo a postar"),
    h("div", { class: `video-mini ${prox.formato}` }, h("video", { src: urlR(prox.video) + "#t=1", preload: "metadata", muted: true }),
      h("div", {}, h("h2", { style: "text-transform:capitalize;font-size:17px" }, prox.titulo), h("div", { class: "det", style: "font-size:13px" }, `${prox.canal_nome || nomeCanal(prox.canal)} · ${prox.formato}`),
        (prox.estado || {}).validade ? h("div", { style: "color:#C8FF1F;font-size:13px;font-weight:600;margin-top:4px" }, "Vale até " + prox.estado.validade.slice(5).replace("-", "/").replace(" ", " às ")) : null)),
    h("button", { class: "btn gravar", type: "button", onclick: () => detalheVideo(prox) }, ic("enviado", "p"), "Abrir pra postar")));

  // vídeos por canal
  if (estado.canais.length && bib) {
    const box = h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Por canal"), h("span", { class: "apagado", style: "font-size:12.5px" }, "postados · pra postar")));
    const barras = h("div", { class: "barras-canal" });
    const maxN = Math.max(1, ...estado.canais.map(c => bib.filter(i => i.canal === c.id && !i.apagado && !(i.estado || {}).arquivado).length));
    estado.canais.forEach(c => {
      const l = bib.filter(i => i.canal === c.id && !i.apagado && !(i.estado || {}).arquivado), p = l.filter(i => situacao(i) === "postado").length, f = l.length - p;
      barras.append(h("div", { class: "barra-canal" }, h("span", { style: "display:flex;gap:6px;align-items:center;overflow:hidden;white-space:nowrap" }, h("span", { class: "ponto-canal", style: `background:${corCanal(c.id)}` }), SIGLA[c.id] ? c.nome.replace(/^O CLÁSSICO /, "") : c.nome),
        h("span", { class: "trilho-b", title: `${p} postados, ${f} pra postar` }, h("i", { class: "post", style: `width:${100 * p / maxN}%` }), h("i", { class: "pend", style: `width:${100 * f / maxN}%` })),
        h("span", { class: "num", style: "text-align:right;color:var(--apagado)" }, `${p}·${f}`)));
    });
    box.append(barras); dir.append(box);
  }
  if (sis) {
    const itensSis = [
      [sis.claude_instalado, "Diretor (Claude Code)", sis.claude_instalado ? (sis.diretor_confiavel === false ? "Falta confiar na pasta: rode claude em F:\\NetoCortes e aceite." : "Instalado e conectado.") : "Instale o Claude Code e entre com /login.", sis.diretor_confiavel !== false],
      [sis.elevenlabs, "Voz (ElevenLabs)", sis.elevenlabs ? "Chave configurada." : "Coloque a chave no .env pra narrar."],
      [sis.ffmpeg && sis.faster_whisper, "Montagem e transcrição", sis.ffmpeg && sis.faster_whisper ? "FFmpeg e Whisper prontos." : "Falta FFmpeg ou faster-whisper."],
      [sis.yt_dlp, "Download de vídeos", sis.yt_dlp ? "yt-dlp pronto." : "Falta o yt-dlp."],
    ];
    const faltando = itensSis.filter(([ok, , , extra]) => !(ok && extra !== false));
    dir.append(h("div", { class: "painel" }, h("div", { class: "bloco-titulo" }, h("h2", {}, "Estúdio"), h("a", { href: "#/sistema" }, "Detalhes")),
      faltando.length ? h("div", { class: "prontidao" }, faltando.map(([, tit, txt]) => h("div", { class: "pr falta" }, ic("alerta"), h("div", {}, h("b", {}, tit), h("span", {}, txt)))))
        : h("div", { class: "prontidao" }, h("div", { class: "pr ok" }, ic("check"), h("div", {}, h("b", {}, "Tudo pronto"), h("span", {}, "Diretor, voz, montagem e download funcionando."))))));
  }
}

// ------------------------------------------------------------ custo estimado
const brl = (x, c = 2) => Number(x || 0).toLocaleString("pt-BR", { minimumFractionDigits: c, maximumFractionDigits: c });
const mil = (x) => Number(x || 0).toLocaleString("pt-BR");
function custoBloco(c, compacto = false) {
  if (!c) return h("p", { class: "apagado custo-vazio" }, "Custo: ainda nada registrado.");
  const t = c.tokens;
  const det = `${mil(c.tokens_total)} tokens do Claude (${mil(t.cache_read)} relidos do cache, ${mil(t.output)} escritos) · ${mil(c.caracteres)} letras de voz`;
  if (compacto) return h("div", { class: "custo compacto", title: det }, h("b", {}, `US$ ${brl(c.usd_total)} · R$ ${brl(c.brl_total)}`), h("span", { class: "apagado" }, ` · ${mil(c.tokens_total)} tokens`));
  return h("div", { class: "custo" },
    h("div", { class: "custo-valores" }, h("b", {}, `US$ ${brl(c.usd_total)}`), h("b", {}, `R$ ${brl(c.brl_total)}`),
      h("span", { class: "apagado" }, `Claude US$ ${brl(c.usd.claude)} · ElevenLabs US$ ${brl(c.usd.elevenlabs)}${c.usd.outro ? ` · outros US$ ${brl(c.usd.outro)}` : ""}`)),
    h("p", { class: "apagado" }, det),
    h("p", { class: "apagado nota" }, `Estimativa. No plano do Claude os tokens não são cobrados à parte: o valor é o equivalente em API. Dólar a R$ ${brl(c.cotacao.usd_brl, 4)} (${c.cotacao.fonte}, ${c.cotacao.data}).`));
}
async function telaCustos() {
  const d = await api("GET", "/api/custos");
  tela.innerHTML = "";
  tela.append(h("div", { class: "cabeca" }, h("div", {}, h("h1", {}, "Custos"),
    h("p", { class: "sub" }, "Quanto cada vídeo custou: tokens do Claude e letras de voz do ElevenLabs, em dólar e real."))));
  tela.append(h("div", { class: "painel custo-total" },
    h("div", {}, h("div", { class: "apagado" }, "Total registrado"), h("div", { class: "grande" }, `R$ ${brl(d.brl_total)}`), h("div", {}, `US$ ${brl(d.usd_total)}`)),
    h("div", {}, h("div", { class: "apagado" }, "Tokens do Claude"), h("div", { class: "grande" }, mil(d.tokens_total))),
    h("div", {}, h("div", { class: "apagado" }, "Letras de voz"), h("div", { class: "grande" }, mil(d.caracteres))),
    h("div", { class: "apagado nota" }, `Dólar a R$ ${brl(d.cotacao.usd_brl, 4)} (${d.cotacao.fonte}, ${d.cotacao.data}). No plano Pro/Max o Claude não cobra por token: é o equivalente em API, pra comparar vídeos.`)));
  if (!d.itens.length) { tela.append(h("div", { class: "vazio" }, h("p", {}, "Nenhum custo registrado ainda. O Diretor e a narração anotam sozinhos."))); return; }
  const rota = { live: "#/p/", filme: "#/zero", referencia: "#/referencias/" };
  tela.append(h("table", { class: "tabela", style: "margin-top:18px" },
    h("thead", {}, h("tr", {}, h("th", {}, "Vídeo"), h("th", {}, "Tipo"), h("th", {}, "Tokens"), h("th", {}, "Letras de voz"), h("th", {}, "Claude"), h("th", {}, "ElevenLabs"), h("th", {}, "Total US$"), h("th", {}, "Total R$"))),
    h("tbody", {}, d.itens.sort((a, b) => b.usd_total - a.usd_total).map(i => h("tr", {},
      h("td", {}, h("a", { href: rota[i.area] + (i.area === "filme" ? "" : encodeURIComponent(i.nome)) }, i.nome)),
      h("td", {}, { live: "Live (cortes)", filme: "Do zero", referencia: "Referência" }[i.area]),
      h("td", { class: "num" }, mil(i.tokens_total)), h("td", { class: "num" }, mil(i.caracteres)),
      h("td", { class: "num" }, `US$ ${brl(i.usd.claude)}`), h("td", { class: "num" }, `US$ ${brl(i.usd.elevenlabs)}`),
      h("td", { class: "num" }, h("b", {}, `US$ ${brl(i.usd_total)}`)), h("td", { class: "num" }, h("b", {}, `R$ ${brl(i.brl_total)}`)))))));
}

preencherIcones();
document.addEventListener("keydown", (e) => { if (e.key === "Escape") menuMovel(); });
carregarCanais().then(rota);
atualizarFila();
