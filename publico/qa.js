"use strict";

/* Pergunte ao mapa (D15) — fases 1 e 2:
   (1) dossiê determinístico por toque no mapa (interseção com vetores + contexto curado);
   (2) busca BM25 no acervo integral, resposta verbatim com citação [[p.N]] linkada.
   Fonte dos dados: dados/qa/pack.json (derivado por ferramentas/09_qa.py).
   Sem modelo, sem chave: fases 3-4 (IA opt-in) virão depois. */

const QA_REPO = "https://github.com/administradorgeral/PNSRMataCamara/blob/main/";
const QA = { pack: null, carregando: null, indice: null, vetores: null, marcador: null };

const QA_STOP = new Set(("a o e de da do das dos em no na nos nas um uma uns umas por para com que se ao aos à às ou mas como mais ser é são sua seu suas seus esta este isso tudo toda todos onde entre sobre pela pelo das isto aquilo dos das pela pelas pelo pelos qual quais quando onde sendo dado dados frente após até desde muito muitos").split(/\s+/));

function qaTokenizar(s) {
  return s.toLowerCase().normalize("NFC").replace(/[^\p{L}\p{N} ]+/gu, " ")
    .split(/\s+/).filter((w) => w.length > 2 && !QA_STOP.has(w));
}

/* ---------- carregamento do pack + índice BM25 (uma passada) ---------- */
function qaCarregar() {
  if (QA.pack) return Promise.resolve();
  if (!QA.carregando) {
    QA.carregando = fetch("dados/qa/pack.json")
      .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then((pack) => {
        const t0 = performance.now();
        const postings = new Map(); // termo -> [[i, tf], ...]
        const tamanhos = [];
        pack.chunks.forEach((c, i) => {
          const toks = qaTokenizar(c.t);
          tamanhos.push(toks.length);
          const tf = new Map();
          for (const w of toks) tf.set(w, (tf.get(w) || 0) + 1);
          for (const [w, n] of tf) {
            if (!postings.has(w)) postings.set(w, []);
            postings.get(w).push([i, n]);
          }
        });
        const avgdl = tamanhos.reduce((a, b) => a + b, 0) / Math.max(1, tamanhos.length);
        QA.indice = { postings, tamanhos, avgdl, N: pack.chunks.length };
        QA.pack = pack;
        return performance.now() - t0;
      })
      .then((ms) => {
        const nAbertas = QA.pack.lacunas.filter((l) => l.status === "aberta").length;
        qaStatus(`Acervo carregado: ${QA.pack.chunks.length} trechos · ${QA.pack.documentos ? Object.keys(QA.pack.documentos).length : 28} documentos · ${nAbertas} lacunas abertas (índice em ${Math.round(ms)} ms)`);
      })
      .catch((e) => {
        qaStatus("Falha ao carregar dados/qa/pack.json — verifique a publicação.");
        console.error(e);
      });
  }
  return QA.carregando;
}

function qaStatus(txt) { el("qa-status").textContent = txt; }

/* ---------- BM25 ---------- */
function qaBuscar(consulta, k) {
  if (!QA.indice) return [];
  const { postings, tamanhos, avgdl, N } = QA.indice;
  const termos = qaTokenizar(consulta);
  const scores = new Map();
  for (const w of new Set(termos)) {
    const post = postings.get(w);
    if (!post) continue;
    const idf = Math.log(1 + (N - post.length + 0.5) / (post.length + 0.5));
    for (const [i, tf] of post) {
      const dl = tamanhos[i] || 1;
      const s = idf * ((tf * 2.2) / (tf + 1.2 * 0.75 + 0.25 * dl / avgdl));
      scores.set(i, (scores.get(i) || 0) + s);
    }
  }
  return [...scores].sort((a, b) => b[1] - a[1]).slice(0, k)
    .map(([i, s]) => ({ item: QA.pack.chunks[i], score: s }));
}

function qaResaltar(texto, consulta) {
  const termos = [...new Set(qaTokenizar(consulta))];
  let t = esc(texto);
  for (const w of termos) {
    t = t.replace(new RegExp(`(${w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "gi"), "<mark>$1</mark>");
  }
  return t;
}

/* rótulo do documento na citação: usa o título do pack se existir;
   caso contrário, apenas humaniza o slug (não inventa conteúdo) */
function qaTitulo(slug) {
  const base = (QA.pack.documentos[slug] || {}).titulo;
  if (base && base !== slug) return base;
  return slug.charAt(0).toUpperCase() + slug.slice(1).replace(/-/g, " ");
}

function qaRenderResultados(consulta) {
  const alvo = el("qa-resultados");
  const rs = qaBuscar(consulta, 5);
  if (!rs.length) {
    alvo.innerHTML = `<p class="qa-vazio">Nada encontrado no acervo para “${esc(consulta)}”. Isso pode ser uma lacuna registrada — veja as lacunas no dossiê ou em <a href="${QA_REPO}blob/main/eixos/lacunas.yaml" target="_blank" rel="noopener">eixos/lacunas.yaml</a>.</p>`;
    return;
  }
  alvo.innerHTML = rs.map(({ item }) => {
    const trecho = item.t.slice(0, 240);
    let cit, extra = "";
    if (item.s.startsWith("analise:")) {
      const caminho = "eixos/analises/" + item.s.slice(8) + ".md";
      cit = `<a href="${QA_REPO + caminho}" target="_blank" rel="noopener">${esc(item.s.slice(8))}</a>`;
      extra = " <small>(análise curada do repositório)</small>";
    } else {
      const doc = qaTitulo(item.s);
      cit = `<a href="fontes/ver.html?doc=${item.s}&p=${item.p}" target="_blank" rel="noopener">${esc(doc)} [[p.${item.p}]]</a>`;
    }
    return `<div class="qa-item">${qaResaltar(trecho, consulta)}… <span class="qa-cit">${cit}${extra}</span></div>`;
  }).join("");
}

/* ---------- dossiê do ponto (determinístico) ---------- */
function qaGeoVetores() {
  if (QA.vetores) return Promise.resolve(QA.vetores);
  const vetores = (typeof camadas !== "undefined" ? camadas : []).filter((c) => c.cfg.tipo === "vetor");
  const tarefas = vetores.map((c) =>
    fetch(c.cfg.arquivo).then((r) => r.json()).then((gj) => [c.cfg.id, gj])
  );
  return Promise.all(tarefas).then((pares) => {
    QA.vetores = Object.fromEntries(pares);
    return QA.vetores;
  });
}

/* extrai a lista de polígonos de qualquer geometria — os vetores do acervo
   têm Polygon, MultiPolygon E GeometryCollection (zoneamento PDA 2019, RBCV) */
function qaPoligonosDe(g) {
  if (!g) return [];
  if (g.type === "Polygon") return [g.coordinates];
  if (g.type === "MultiPolygon") return g.coordinates;
  if (g.type === "GeometryCollection") return g.geometries.flatMap(qaPoligonosDe);
  return [];
}

function qaPontoEmPoligono(lat, lon, poligono) {
  for (let anel = 0; anel < poligono.length; anel++) {
    if (qaPontoEmAro(lat, lon, poligono[anel])) return anel === 0; // anel 0 = exterior; 1+ = vazio
  }
  return false;
}

function qaPontoEmAro(lat, lon, aro) {
  let dentro = false;
  for (let i = 0, j = aro.length - 1; i < aro.length; j = i++) {
    const xi = aro[i][0], yi = aro[i][1], xj = aro[j][0], yj = aro[j][1];
    if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) dentro = !dentro;
  }
  return dentro;
}

function qaDistMetros(lat1, lon1, lat2, lon2) {
  const x = (lon2 - lon1) * Math.cos(((lat1 + lat2) / 2) * Math.PI / 180) * 111320;
  const y = (lat2 - lat1) * 110540;
  return Math.sqrt(x * x + y * y);
}

/* distância geodésica aproximada: ponto→segmento (projeta no segmento), linhas e
   qualquer geometria — os vetores do acervo têm Polygon, MultiPolygon,
   GeometryCollection, LineString e MultiLineString */
function qaDistPontoSegmentoMetros(lat, lon, a, b) {
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const l2 = dx * dx + dy * dy;
  let t = l2 ? ((lon - a[0]) * dx + (lat - a[1]) * dy) / l2 : 0;
  t = Math.max(0, Math.min(1, t));
  return qaDistMetros(lat, lon, a[1] + t * dy, a[0] + t * dx);
}

function qaDistLinhasMetros(lat, lon, linhas) {
  let melhor = Infinity;
  for (const linha of linhas) {
    for (let i = 0; i < linha.length - 1; i++) {
      melhor = Math.min(melhor, qaDistPontoSegmentoMetros(lat, lon, linha[i], linha[i + 1]));
    }
  }
  return melhor;
}

function qaDistAGeometriaMetros(lat, lon, g) {
  if (!g) return Infinity;
  if (g.type === "GeometryCollection") {
    return Math.min(...g.geometries.map((s) => qaDistAGeometriaMetros(lat, lon, s)));
  }
  if (g.type === "Polygon") return qaDistLinhasMetros(lat, lon, g.coordinates);
  if (g.type === "MultiPolygon") return Math.min(...g.coordinates.map((p) => qaDistLinhasMetros(lat, lon, p)));
  if (g.type === "LineString") return qaDistLinhasMetros(lat, lon, [g.coordinates]);
  if (g.type === "MultiLineString") return qaDistLinhasMetros(lat, lon, g.coordinates);
  if (g.type === "Point") return qaDistMetros(lat, lon, g.coordinates[1], g.coordinates[0]);
  return Infinity;
}

function qaCorta(s, n) {
  return s.length > n ? s.slice(0, n).replace(/\s+\S*$/, "").replace(/[,;]\s*$/, "") + "…" : s;
}

function qaPropRotulo(p, cfgId) {
  if (cfgId === "zoneamento-vigente-lc40-2006") return p.denominacao || p.sigla || "";
  if (cfgId === "zoneamento-ambiental-pda-2019") return p.classe || p.codigo_classe || "";
  if (cfgId === "apa-itupararanga") return "APA da Represa de Itupararanga";
  if (cfgId === "rbcv-cinturao-verde") return p.nome || p.categoria || "RBCV — Cinturão Verde";
  return p.nome_classe || p.zoneamento || p.zona || p.classe || p.nome || "";
}

function qaIntersecao(lat, lon) {
  const achados = {};
  for (const [id, gj] of Object.entries(QA.vetores || {})) {
    for (const f of gj.features || []) {
      const g = f.geometry;
      if (!g) continue;
      if (qaPoligonosDe(g).some((pol) => qaPontoEmPoligono(lat, lon, pol))) {
        (achados[id] = achados[id] || []).push(f.properties || {});
      }
    }
  }
  return achados;
}

function qaFormatarContexto() {
  const nomes = Object.fromEntries(QA.pack.entidades.map((e) => [e.id, e.nome || e.id]));
  const fmt = (id) => String(id).startsWith("papel:") ? id.slice(6).replace(/-/g, " ") : (nomes[id] || id);
  return QA.pack.contexto.map((r) =>
    `<p><strong>${esc(fmt(r.sujeito))}</strong> ${esc(r.predicado)} <strong>${esc(fmt(r.objeto))}</strong> <small>(${esc(r.confianca)}${r.evidencia ? " · " + esc(qaCorta(r.evidencia, 100)) : ""})</small></p>`
  ).join("");
}

function qaLinkFonteExterna(fe) {
  const m = String(fe || "").match(/(fontes_externas\/[^\s,;)"]+\.pdf)/);
  return m ? `<a href="${QA_REPO + m[1]}" target="_blank" rel="noopener">PDF</a>` : "";
}

function qaDossie(latlng) {
  qaGeoVetores().then((gjs) => {
    const lat = latlng.lat, lon = latlng.lng;
    if (QA.marcador) mapa.removeLayer(QA.marcador);
    QA.marcador = L.circleMarker([lat, lon], { radius: 7, color: "#fff", weight: 2, fillColor: "#c0392b", fillOpacity: 0.95 }).addTo(mapa);

    const achados = qaIntersecao(lat, lon);
    const cartas = (typeof camadas !== "undefined" ? camadas : [])
      .filter((c) => c.cfg.tipo !== "vetor")
      .filter((c) => { const b = boundsDe(c.cfg); return lat <= b[1][0] && lat >= b[0][0] && lon <= b[1][1] && lon >= b[0][1]; });

    const linha = (rotulo, corpo) => corpo ? `<div class="qa-linha"><strong>${rotulo}</strong>${corpo}</div>` : "";
    let html = `<p class="qa-coord">${lat.toFixed(5)}, ${lon.toFixed(5)}</p>`;

    const z40 = (achados["zoneamento-vigente-lc40-2006"] || [])[0];
    const z40Fonte = [z40 && z40.lei_regulamentadora ? esc(z40.lei_regulamentadora) : "",
      z40 && z40.fonte_oficial ? esc(z40.fonte_oficial) : ""].filter(Boolean).join(" · ");
    html += linha("Zoneamento vigente (LC 40/2006):", z40
      ? `<span class="qa-zona" style="border-color:${z40.cor_hex || "#888"}">${esc(z40.denominacao || z40.sigla || "—")}</span> ${z40.descricao ? esc(z40.descricao) : ""}${z40Fonte ? ` <small>(${z40Fonte})</small>` : ""}`
      : "sem feição vetorial neste ponto");

    const pda = (achados["zoneamento-ambiental-pda-2019"] || [])[0];
    html += linha("Zoneamento ambiental (PDA 2019):", pda
      ? `<span class="qa-zona" style="border-color:${pda.cor_hex || "#888"}">${esc(pda.classe || pda.codigo_classe || "—")}</span> ${pda.implicacao_uso ? esc(pda.implicacao_uso) : ""}${pda.diretriz_ambiental ? ` <small>Diretriz: ${esc(pda.diretriz_ambiental)}</small>` : ""}`
      : "sem feição vetorial neste ponto");

    const apa = (achados["apa-itupararanga"] || [])[0];
    html += linha("APA Itupararanga:", apa
      ? `DENTRO — ${esc(apa.descricao || "")} ${apa.implicacao_juridica ? `<small>${esc(apa.implicacao_juridica)}</small>` : ""}`
      : (() => {
          let melhor = Infinity;
          for (const f of (gjs["apa-itupararanga"] || { features: [] }).features || []) {
            melhor = Math.min(melhor, qaDistAGeometriaMetros(lat, lon, f.geometry));
          }
          return `FORA${melhor < Infinity ? ` · limite mais próximo ≈ ${(melhor / 1000).toFixed(1)} km` : ""} <small>(teste espacial do repositório: o parque é inteiramente fora; parte do município está na APA — PM APA p.4)</small>`;
        })());

    html += linha("Reserva da Biosfera (RBCV/UNESCO):", (() => {
      let melhor = Infinity;
      for (const f of (gjs["rbcv-cinturao-verde"] || { features: [] }).features || []) {
        melhor = Math.min(melhor, qaDistAGeometriaMetros(lat, lon, f.geometry));
      }
      const dist = melhor < Infinity ? `limite da RBCV mais próximo ≈ ${(melhor / 1000).toFixed(1)} km` : "sem feição vetorial carregada";
      return `o parque integra o sistema da RBCV — <a class="qa-md" href="fontes/ver.html?doc=relatorio-tecnico&p=11">relatorio-tecnico [[p.11]]</a> <small>· ${dist}</small>`;
    })());

    html += linha("Cartas que cobrem o ponto:", cartas.length
      ? cartas.map((c) => `<span class="qa-chip-carta">${esc(c.cfg.nome)}</span>${c.cfg.origem_md ? ` <a class="qa-md" href="fontes/ver.html?doc=${String(c.cfg.origem_md).replace(/^markdown\//, "").replace(/\.md$/, "")}">texto</a>` : ""}`).join(" ")
      : "nenhuma");

    html += `<div class="qa-linha"><strong>Contexto territorial do parque</strong>${qaFormatarContexto()}</div>`;

    const idsNormas = ["lei-municipal-2499-1999", "lei-complementar-39-2006", "lei-complementar-40-2006", "lei-complementar-103-2020-pda", "lei-federal-11428-2006-mata-atlantica", "resolucao-conama-428-2010"].concat(apa ? ["lei-estadual-11579-2003-apa-itupararanga", "plano-de-manejo-apa-itupararanga"] : []);
    html += linha("Normas aplicáveis:", QA.pack.normas
      .filter((n) => idsNormas.includes(n.id))
      .map((n) => `<p class="qa-norma">${esc(n.numero && n.numero !== "" ? n.numero : n.id)} — ${esc((n.assunto || "").slice(0, 120))} ${n.fonte_externa ? qaLinkFonteExterna(n.fonte_externa) : ""}</p>`)
      .join(""));

    const abertas = QA.pack.lacunas.filter((l) => l.status === "aberta").slice(0, 4);
    html += linha("Lacunas abertas (o que ainda não há):", abertas
      .map((l) => `<p class="qa-lacuna">${esc(l.id)} — ${esc(l.descricao.slice(0, 130))}</p>`)
      .join(""));

    el("qa-dossie").innerHTML = html;
  }).catch((e) => {
    el("qa-dossie").innerHTML = `<p class="qa-vazio">Falha ao montar o dossiê: ${esc(String(e))}</p>`;
    console.error(e);
  });
}

/* ---------- painel ---------- */
function qaAbrir() {
  fecharPainel();
  el("painel-qa").hidden = false;
  el("scrim").hidden = false;
  qaCarregar();
}
function qaFechar() {
  el("painel-qa").hidden = true;
  el("scrim").hidden = true;
}
function qaArrasto(zona) {
  let y0 = null;
  zona.addEventListener("pointerdown", (ev) => {
    if (ev.target.closest("#qa-fechar")) return;
    y0 = ev.clientY;
    zona.setPointerCapture(ev.pointerId);
    el("painel-qa").style.transition = "none";
  });
  zona.addEventListener("pointermove", (ev) => {
    if (y0 === null) return;
    el("painel-qa").style.transform = `translateY(${Math.max(0, ev.clientY - y0)}px)`;
  });
  const soltar = (ev) => {
    if (y0 === null) return;
    const dy = ev.clientY - y0;
    y0 = null;
    el("painel-qa").style.transition = "";
    el("painel-qa").style.transform = "";
    if (dy > 90) qaFechar();
  };
  zona.addEventListener("pointerup", soltar);
  zona.addEventListener("pointercancel", () => { y0 = null; el("painel-qa").style.transition = ""; el("painel-qa").style.transform = ""; });
}

el("btn-perguntar").onclick = () => (el("painel-qa").hidden ? qaAbrir() : qaFechar());
el("qa-fechar").onclick = qaFechar;
el("scrim").onclick = () => { fecharPainel(); qaFechar(); };
window.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape") { fecharPainel(); qaFechar(); }
});
qaArrasto(el("qa-alca"));
qaArrasto(el("qa-cabeca"));

el("qa-btn").onclick = () => {
  const q = el("qa-input").value.trim();
  if (q) qaRenderResultados(q);
};
el("qa-input").addEventListener("keydown", (ev) => {
  if (ev.key === "Enter") el("qa-btn").onclick();
});

["trilhas e uso público", "nascentes e córregos", "zona de amortecimento", "fauna ameaçada", "incêndio"].forEach((q) => {
  const b = document.createElement("button");
  b.className = "acao qa-chip";
  b.textContent = q;
  b.onclick = () => { el("qa-input").value = q; qaRenderResultados(q); };
  el("qa-chips").appendChild(b);
});

/* toque no mapa com o painel aberto → dossiê */
mapa.on("click", (e) => {
  if (el("painel-qa").hidden) return;
  qaDossie(e.latlng);
});
