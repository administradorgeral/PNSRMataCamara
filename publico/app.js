"use strict";

/* Portal de mapas do PNMSR — leve, sem build, mobile-first.
   Método e confiança da georreferência constam no catálogo de cada carta. */

function linkPagina(slug, pagina) {
  const params = new URLSearchParams({ doc: slug, p: pagina });
  if (parametrosPortal.has("estudo")) params.set("estudo", parametrosPortal.get("estudo"));
  return "fontes/ver.html?" + params;
}
const mapa = L.map("mapa", { zoomControl: false, attributionControl: false });
L.control.zoom({ position: "topright" }).addTo(mapa);
L.control.attribution({ position: "bottomleft", prefix: false })
  .addAttribution("PNMSR · PDA 2019 · Prefeitura de São Roque · MMA/CNUC · Base © OpenStreetMap").addTo(mapa);

let camadas = [];          // {cfg, overlay, visivel, opacidade}
let baseOsm = null;
let modoComparar = null;   // {a, b} ids
let estudosDoPortal = {};

const el = (id) => document.getElementById(id);
const lista = el("lista-camadas");
const ehPda = c => c.cfg.tipo === "carta-pda";
// Ponto representativo arredondado e verificado dentro do CNUC 5060.35.3845 (08/2025).
const pontoParque = L.latLng(-23.529, -47.113);
const localizador = L.circleMarker(pontoParque, {
  radius: 6, pane: "markerPane", interactive: false, weight: 3, color: "#fff",
  fillColor: "#1f2b38", fillOpacity: 1,
}).bindTooltip("Mata da Câmara", { permanent: true, direction: "bottom", offset: [0, 7] });

function focarEntorno() {
  mapa.fitBounds(pontoParque.toBounds(8200), { padding: [10, 10], animate: false });
}
function sinalizarParque() {
  const visiveis = camadas.filter(c => c.visivel && ehPda(c));
  const apa = camadas.some(c => c.visivel && c.cfg.id === "apa-itupararanga");
  if ((apa || visiveis.length) && el("legenda-matas").hidden) localizador.addTo(mapa);
  else localizador.remove();
  if (!modoComparar && visiveis.length) el("dica-geo").textContent = visiveis.map(c => c.cfg.nome).join(" · ") + " · PDA 2019";
}

function boundsDe(cfg) {
  const ll = cfg.georef ? cfg.georef.latlon : cfg.bbox;
  return [[ll.sul, ll.oeste], [ll.norte, ll.leste]];
}

/* vetores: cor por feição, opacidade aplicada ao grupo */
function estiloVetor(c, f) {
  const p = (f && f.properties) || {};
  const cor = p.cor_hex || p.cor || "#8b8b8b";
  return { color: cor, fillColor: cor, weight: 1.4,
           opacity: Math.min(1, 0.35 + c.opacidade),
           fillOpacity: 0.08 + 0.42 * c.opacidade };
}

function criarOverlay(c) {
  if (c.overlay) return c.overlay;
  if (c.cfg.tipo === "vetor") {
    c.overlay = L.geoJSON(null, {
      pane: "vetores",
      style: (f) => estiloVetor(c, f),
      onEachFeature: (f, l) => {
        const p = f.properties || {};
        const rotulo = String(p.nome_classe || p.zoneamento || p.zona || p.classe || p.name || p.nome || "");
        const diretriz = String(p.diretriz_ambiental || p.base_legal || p.description || "").slice(0, 200);
        l.bindPopup(`<strong>${esc(rotulo)}</strong>${diretriz ? `<br><small>${esc(diretriz)}</small>` : ""}`);
      },
    });
    fetch(c.cfg.arquivo).then((r) => r.json())
      .then((gj) => { c.overlay.addData(gj); if (c.visivel) aplicarOpacidadeVetor(c); })
      .catch(() => {
        if (mapa.hasLayer(c.overlay)) mapa.removeLayer(c.overlay);
        c.overlay = null;
        c.visivel = false;
        el("dica-geo").textContent = "Falha ao carregar " + c.cfg.nome + ". Toque na camada para tentar novamente.";
        renderLista();
      });
    return c.overlay;
  }
  c.overlay = L.imageOverlay(c.cfg.imagem, boundsDe(c.cfg), {
    opacity: c.opacidade, interactive: false, alt: c.cfg.titulo,
  });
  if (ehPda(c)) c.overlay.on("error", () => {
    el("dica-geo").textContent = "Não foi possível abrir a camada. Consulte o PDF em Camadas.";
  });
  return c.overlay;
}

function aplicarOpacidadeVetor(c) {
  if (!c.overlay || !mapa.hasLayer(c.overlay)) return;
  c.overlay.eachLayer((l) => { if (l.feature) l.setStyle(estiloVetor(c, l.feature)); });
}

function aplicarZIndex() {
  camadas.forEach((c, i) => {
    const imagem = c.overlay?.getElement?.();
    if (imagem) imagem.style.zIndex = 10 + camadas.length - i;
  });
}

function atualizarCamada(c) {
  if (c.visivel) {
    criarOverlay(c);
    if (!mapa.hasLayer(c.overlay)) c.overlay.addTo(mapa);
    if (c.cfg.tipo === "vetor") aplicarOpacidadeVetor(c);
    else c.overlay.setOpacity(c.opacidade);
  } else if (c.overlay && mapa.hasLayer(c.overlay)) {
    mapa.removeLayer(c.overlay);
  }
  aplicarZIndex();
}

function enquadrarTudo() {
  // vetores municipais têm abrangência maior que as cartas: enquadra só as cartas
  const b = L.latLngBounds(camadas.filter((c) => c.cfg.tipo !== "vetor" && !ehPda(c)).map((c) => boundsDe(c.cfg)));
  mapa.fitBounds(b, { padding: [16, 16] });
}

/* ---------- legenda ---------- */
const SEM_META = /^(Escala|Proje|Datum|Fuso|Respons|Desenho|Analista|Metros|Meters)/i;
function legendaHtml(cfg) {
  if (cfg.tipo === "carta-pda") {
    return `<div class="legenda legenda-pda"><p>${esc(cfg.leitura)}</p>
      <a href="${esc(cfg.simbolos)}"><img alt="Ampliar a legenda original de ${esc(cfg.nome)}" loading="lazy" src="${esc(cfg.simbolos)}"></a>
      <p>${esc(cfg.titulo)}. O ponto indica o parque no cadastro do MMA de 2025. Leitura municipal, sem delimitação por imóvel.</p>
      <div class="links-doc"><a href="${esc(cfg.pdf)}">PDF original · ${(cfg.bytes/1e6).toLocaleString("pt-BR",{maximumFractionDigits:1})} MB</a>
      <a href="estudos/zona-de-amortecimento-e-revisao-rejeitada.html#mapas-ambientais-de-sao-roque">Ver as cartas do PDA</a></div></div>`;
  }
  if (cfg.tipo === "vetor") {
    const chips = (cfg.legenda_cores || [])
      .map((l) => `<p><span class="cor-chip" style="background:${l.cor}"></span>${esc(l.texto)}</p>`)
      .join("");
    const meta = Object.entries(cfg.metadados)
      .map(([k, v]) => `<tr><td>${k}</td><td>${esc(v)}</td></tr>`).join("");
    return `<div class="legenda">${chips || "<p><em>(sem classes derivadas)</em></p>"}</div>
      ${meta ? `<table class="meta-tabela">${meta}</table>` : ""}
      <div class="links-doc"><small>${esc(String(cfg.feicoes))} feições · carregada sob demanda</small></div>`;
  }
  const vistos = new Set();
  const linhas = cfg.legenda.filter((l) => {
    if (SEM_META.test(l)) return false;
    const k = l.toLowerCase();
    if (vistos.has(k)) return false;
    vistos.add(k);
    return true;
  });
  const p = linhas.map((l) => `<p>${esc(l)}</p>`).join("");
  const meta = Object.entries(cfg.metadados)
    .map(([k, v]) => `<tr><td>${k}</td><td>${esc(v)}</td></tr>`).join("");
  const links = [cfg.origem_md ? `<a href="${linkPagina(cfg.id, 1)}">Ler fonte</a> <a href="${esc(cfg.origem_md)}">Markdown</a>` : ""]
    .concat((cfg.csv || []).map((c) => `<a href="${esc(c)}">CSV ${esc(c.split("__p")[1] || "")}</a>`))
    .filter(Boolean).join("");
  return `<div class="legenda">${p || "<p><em>(legenda não textualizada na carta)</em></p>"}</div>
    ${meta ? `<table class="meta-tabela">${meta}</table>` : ""}
    <div class="links-doc">${links}</div>`;
}
const esc = (s) => s.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[ch]));

/* ---------- lista de camadas ---------- */
function renderLista() {
  lista.innerHTML = "";
  camadas.forEach((c, i) => {
    const li = document.createElement("li");
    li.className = "camada";
    li.dataset.camada = c.cfg.id;
    li.innerHTML = `
      <div class="camada-topo">
        <button class="btn-icone bt-vis" aria-pressed="${c.visivel}" title="mostrar/ocultar">${c.visivel ? "●" : "○"}</button>
        <div class="camada-nome"><strong>${esc(c.cfg.nome)}</strong><small>${esc(c.cfg.titulo)}</small></div>
        <button class="btn-icone bt-cima" title="subir" ${i === 0 ? "disabled" : ""}>↑</button>
        <button class="btn-icone bt-baixo" title="descer" ${i === camadas.length - 1 ? "disabled" : ""}>↓</button>
      </div>
      <div class="linha-controles">
        <input type="range" min="0" max="100" value="${Math.round(c.opacidade * 100)}" aria-label="transparência">
        <span class="pct">${Math.round(c.opacidade * 100)}%</span>
        <button class="btn-icone bt-fit" title="enquadrar">⛶</button>
      </div>
      <details><summary>Legenda e metadados</summary>${legendaHtml(c.cfg)}</details>`;
    const linksEstudo = Object.entries(estudosDoPortal).filter(([, estudo]) => estudo.camada === c.cfg.id);
    for (const [id, estudo] of linksEstudo) {
      const a = document.createElement("a");
      a.href = urlEstudo(id);
      a.textContent = "Ler o estudo · " + estudo.titulo;
      li.querySelector("details").append(a);
    }
    const botao = li.querySelector(".bt-vis");
    botao.setAttribute("aria-label", (c.visivel ? "Ocultar " : "Mostrar ") + c.cfg.nome);
    botao.onclick = () => {
      if (modoComparar) desativarComparar();
      c.visivel = !c.visivel;
      renderLista();
      atualizarCamada(c);
      if (!camadas.some(v => v.visivel && ehPda(v))) el("dica-geo").textContent = "Mapa do parque";
      sinalizarParque();
    };
    li.querySelector(".bt-cima").onclick = () => { [camadas[i - 1], camadas[i]] = [camadas[i], camadas[i - 1]]; renderLista(); camadas.forEach(atualizarCamada); };
    li.querySelector(".bt-baixo").onclick = () => { [camadas[i + 1], camadas[i]] = [camadas[i], camadas[i + 1]]; renderLista(); camadas.forEach(atualizarCamada); };
    li.querySelector(".bt-fit").onclick = () => mapa.fitBounds(boundsDe(c.cfg), { padding: [10, 10] });
    const range = li.querySelector("input[type=range]");
    range.oninput = () => {
      c.opacidade = range.value / 100;
      li.querySelector(".pct").textContent = `${range.value}%`;
      atualizarCamada(c);
    };
    lista.appendChild(li);
  });
}

/* ---------- comparação A/B ---------- */
const divisor = el("divisor");
function porId(id) { return camadas.find((c) => c.cfg.id === id); }

function ativarComparar() {
  const a = porId(el("sel-a").value), b = porId(el("sel-b").value);
  if (!a || !b || a === b) return;
  modoComparar = { a: a.cfg.id, b: b.cfg.id, pct: 50, dica: el("dica-geo").textContent, estados: new Map(camadas.map(c => [c.cfg.id, c.visivel])) };
  camadas.forEach((c) => { c.visivel = c === a || c === b; atualizarCamada(c); });
  divisor.hidden = false;
  el("nota-comparar").hidden = false;
  el("btn-comparar").textContent = "Desativar";
  if (ehPda(a) || ehPda(b)) focarEntorno();
  else mapa.fitBounds(boundsDe(a.cfg).concat(boundsDe(b.cfg)), { padding: [12, 12] });
  sinalizarParque();
  el("dica-geo").textContent = "← " + a.cfg.nome + "   |   " + b.cfg.nome + " →";
  posDivisor(ehPda(a) || ehPda(b) ? 63 : 50);
  renderLista();
}

function desativarComparar() {
  if (!modoComparar) return;
  camadas.forEach(c => {
    c.visivel = modoComparar.estados.get(c.cfg.id);
    const imagem = c.overlay?.getElement?.();
    if (imagem) imagem.style.clipPath = "";
    atualizarCamada(c);
  });
  el("dica-geo").textContent = modoComparar.dica;
  modoComparar = null;
  sinalizarParque();
  divisor.hidden = true;
  el("nota-comparar").hidden = true;
  el("btn-comparar").textContent = "Ativar";
  renderLista();
}

function posDivisor(pct) {
  const r = el("area-mapa").getBoundingClientRect();
  divisor.style.left = `${(pct / 100) * r.width}px`;
  modoComparar.pct = pct;
  divisor.setAttribute("aria-valuenow", Math.round(pct));
  const corte = r.left + pct * r.width / 100;
  // O divisor é relativo à tela. As imagens podem ter extensões e zoom diferentes.
  for (const lado of ["a", "b"]) {
    const img = porId(modoComparar[lado]).overlay?.getElement();
    if (!img) continue;
    const caixa = img.getBoundingClientRect();
    if (!caixa.width) continue;
    const x = Math.min(100, Math.max(0, (corte - caixa.left) * 100 / caixa.width));
    img.style.clipPath = lado === "a" ? `inset(0 ${100 - x}% 0 0)` : `inset(0 0 0 ${x}%)`;
  }
}
mapa.on("move zoom resize zoomend", () => {
  if (modoComparar) posDivisor(modoComparar.pct);
});
divisor.addEventListener("keydown", ev => {
  if (!modoComparar || !["ArrowRight", "ArrowLeft"].includes(ev.key)) return;
  ev.preventDefault();
  posDivisor(Math.max(0, Math.min(100, modoComparar.pct + (ev.key === "ArrowRight" ? 5 : -5))));
});
divisor.addEventListener("pointerdown", (ev) => divisor.setPointerCapture(ev.pointerId));
divisor.addEventListener("pointermove", (ev) => {
  if (!modoComparar || !divisor.hasPointerCapture(ev.pointerId)) return;
  const r = el("area-mapa").getBoundingClientRect();
  posDivisor(Math.min(100, Math.max(0, ((ev.clientX - r.left) / r.width) * 100)));
});

/* ---------- painel: abrir/fechar (botão, scrim, alça e gesto de arraste) ---------- */
function abrirPainel() {
  el("painel").hidden = false;
  el("scrim").hidden = false;
  el("btn-camadas").setAttribute("aria-expanded", "true");
}
function fecharPainel() {
  el("painel").hidden = true;
  el("scrim").hidden = true;
  el("painel").style.transform = "";
  el("btn-camadas").setAttribute("aria-expanded", "false");
}
el("btn-camadas").onclick = () => (el("painel").hidden ? abrirPainel() : fecharPainel());
el("btn-fechar").onclick = fecharPainel;
el("scrim").onclick = fecharPainel;

function ligarArrasto(zona) {
  let y0 = null;
  zona.addEventListener("pointerdown", (ev) => {
    if (ev.target.closest("#btn-fechar")) return;
    y0 = ev.clientY;
    zona.setPointerCapture(ev.pointerId);
    el("painel").style.transition = "none";
  });
  zona.addEventListener("pointermove", (ev) => {
    if (y0 === null) return;
    el("painel").style.transform = `translateY(${Math.max(0, ev.clientY - y0)}px)`;
  });
  const soltar = (ev) => {
    if (y0 === null) return;
    const dy = ev.clientY - y0;
    y0 = null;
    el("painel").style.transition = "";
    el("painel").style.transform = "";
    if (dy > 90) fecharPainel();
  };
  zona.addEventListener("pointerup", soltar);
  zona.addEventListener("pointercancel", () => {
    y0 = null;
    el("painel").style.transition = "";
    el("painel").style.transform = "";
  });
}
ligarArrasto(el("alca"));
ligarArrasto(el("painel-cabeca"));

/* ---------- montagem ---------- */
const mapaPronto = fetch("dados/camadas.json").then((r) => r.json()).then((dados) => {
  mapa.createPane("vetores").style.zIndex = 390;   // entre o fundo (200) e as cartas (400)
  camadas = dados.camadas.map((cfg) => ({ cfg, overlay: null, visivel: false, opacidade: 0.75 }));
  (dados.vetores || []).forEach((cfg) => camadas.push({ cfg, overlay: null, visivel: false, opacidade: 0.6 }));
  const pda = (dados.cartas_pda || []).filter(c => c.georef);
  pda.forEach(cfg => camadas.push({ cfg, overlay: null, visivel: false, opacidade: 1 }));
  el("btn-pda").hidden = !pda.length;
  el("btn-pda").onclick = () => {
    const ativa = camadas.find(c => ehPda(c) && c.visivel);
    const alvo = lista.querySelector('[data-camada="' + (ativa?.cfg.id || pda[0].id) + '"]');
    for (const c of camadas.filter(c => c.visivel && ehPda(c))) {
      lista.querySelector('[data-camada="' + c.cfg.id + '"] details').open = true;
    }
    alvo.scrollIntoView({ block: "start" });
    alvo.querySelector("button").focus({ preventScroll: true });
  };
  const nV = (dados.vetores || []).length;
  el("dica-geo").textContent = `${camadas.length - nV} cartas georreferenciadas` + (nV ? ` + ${nV} camadas de contexto municipal` : "");

  const selA = el("sel-a"), selB = el("sel-b");
  const rasters = camadas.filter((c) => c.cfg.tipo !== "vetor");
  rasters.forEach((c) => {
    const nome = (ehPda(c) ? "PDA · " : "") + c.cfg.nome;
    selA.add(new Option(nome, c.cfg.id));
    selB.add(new Option(nome, c.cfg.id));
  });
  selA.value = rasters[0].cfg.id;
  selB.value = rasters.filter(c => !ehPda(c)).at(-1).cfg.id;
  const reaplicarComparar = () => { if (modoComparar) { desativarComparar(); ativarComparar(); } };
  selA.onchange = reaplicarComparar;
  selB.onchange = reaplicarComparar;

  const semGeo = el("lista-sem-geo");
  (dados.sem_georef || []).forEach((s) => {
    const li = document.createElement("li");
    const imgs = (s.pranchas || []).map((p) =>
      `<a href="${linkPagina(s.id, p.pagina)}" aria-label="Página ${p.pagina} · ${esc(p.titulo)}">p. ${p.pagina}${p.situacao === "proposta-rejeitada" ? " · proposta rejeitada" : ""}</a>`).join("");
    li.innerHTML = `<strong>${s.id === "anexo-iii" ? "Anexo III · Zona de amortecimento" : esc(s.titulo)}</strong><small>${esc(s.motivo)}</small>
      <div class="links-doc"><a href="${linkPagina(s.id, 1)}">Ler fonte</a> <a href="${esc(s.origem_md)}">Markdown</a></div>
      ${imgs ? `<div class="imagens">${imgs}</div>` : ""}`;
    semGeo.appendChild(li);
  });

  const pedida = porId(parametrosPortal.get("camada"));
  const inicial = pedida || camadas.find((c) => c.cfg.id.includes("3-3-6-1")) || camadas[0];
  inicial.visivel = parametrosPortal.has("camada") || parametrosPortal.get("matas") !== "1";
  renderLista();
  camadas.forEach(atualizarCamada);
  enquadrarTudo();
  if (pedida) {
    if (ehPda(pedida)) focarEntorno();
    else if (pedida.cfg.id === "apa-itupararanga") {
      mapa.fitBounds(L.latLngBounds(boundsDe(pedida.cfg)).extend(pontoParque), { padding: [18, 18] });
      sinalizarParque();
    }
    else if (pedida.cfg.tipo !== "vetor") mapa.fitBounds(boundsDe(pedida.cfg), { padding: [12, 12] });
    el("dica-geo").textContent = pedida.cfg.nome;
    if (ehPda(pedida)) {
      selA.value = pedida.cfg.id;
      const outra = porId(parametrosPortal.get("comparar"));
      sinalizarParque();
      if (outra && ehPda(outra) && outra !== pedida) {
        selB.value = outra.cfg.id;
        ativarComparar();
      }
    }
  } else if (parametrosPortal.has("camada")) {
    el("dica-geo").textContent = "Camada indisponível. Consulte as camadas do catálogo.";
  }

  el("btn-enquadrar").onclick = () => { enquadrarTudo(); fecharPainel(); };
  el("btn-municipio").onclick = () => {
    const tema = camadas.find(c => ehPda(c) && c.visivel);
    const referencia = tema || porId("zoneamento-vigente-lc40-2006");
    if (referencia) mapa.fitBounds(boundsDe(referencia.cfg), { padding: [12, 12] });
    fecharPainel();
  };
  el("chk-osm").onchange = (ev) => {
    if (ev.target.checked && !baseOsm) {
      baseOsm = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(mapa);
    } else if (baseOsm) {
      ev.target.checked ? baseOsm.addTo(mapa) : mapa.removeLayer(baseOsm);
    }
  };
  el("btn-comparar").onclick = () => (modoComparar ? desativarComparar() : ativarComparar());
}).catch((e) => {
  el("dica-geo").textContent = "Falha ao carregar dados/camadas.json — verifique a publicação";
  console.error(e);
});

indiceEstudos.then(estudos => {
  estudosDoPortal = estudos;
  if (camadas.length) renderLista();
});
window.addEventListener("DOMContentLoaded", () => {
  if (parametrosPortal.get("painel") === "camadas") abrirPainel();
  if (parametrosPortal.get("painel") === "perguntar") qaAbrir();
});
