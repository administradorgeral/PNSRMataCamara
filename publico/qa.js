"use strict";

/* Pergunte ao mapa (D15) — fases 1 e 2:
   (1) dossiê determinístico por toque no mapa (interseção com vetores + contexto curado);
   (2) busca BM25 no acervo integral, resposta verbatim com citação [[p.N]] linkada.
   Fonte dos dados: dados/qa/pack.json (derivado por ferramentas/09_qa.py).
   Sem modelo, sem chave: fases 3-4 (IA opt-in) virão depois. */

const QA_REPO = "https://github.com/administradorgeral/PNSRMataCamara/blob/main/";
const QA = { pack: null, carregando: null, indice: null, vetores: null, marcador: null, ponto: null };

const QA_STOP = new Set(("a o e de da do das dos em no na nos nas um uma uns umas por para com que se ao aos à às ou mas como mais ser e sao sua seu suas seus esta este isso tudo toda todos onde entre sobre pela pelo das isto aquilo dos das pela pelas pelo pelos qual quais quando onde sendo dado dados frente apos ate desde muito muitos").split(/\s+/));

function qaTokenizar(s) {
  // Acentos ignorados para recuperar o mesmo termo em OCR, grafia corrigida ou busca sem diacríticos.
  return qaNormalizar(s)
    .replace(/\baeia\s*[-–]?\s*(\d+)\b/g, "aeia$1")
    .replace(/(?<![\p{L}\p{N}])za(?![\p{L}\p{N}])/gu, "zona de amortecimento")
    .replace(/\b(tr[eê]s|quinhentos|\d+(?:[.,]\d+)?)\s*(km|quil[oô]metros?|metros?|m)\b/gu,
      (_, valor, unidade) => {
        const n = valor === "quinhentos" ? "500" : valor.startsWith("tr") ? "3" : valor.replace(/[.,]/, "d");
        return n + (unidade.startsWith("m") ? "m" : "km");
      })
    .replace(/[^\p{L}\p{N} ]+/gu, " ")
    .split(/\s+/).filter((w) => (w.length > 2 || /^\dm$/.test(w)) && !QA_STOP.has(w));
}

/* ---------- carregamento do pack + índice BM25 (uma passada) ---------- */
function qaCarregar() {
  if (QA.pack) return Promise.resolve();
  if (!QA.carregando) {
    const carregamento = fetch("dados/qa/pack.json", { cache: "no-cache" })
      .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then((pack) => {
        const t0 = performance.now();
        pack.mapa_fontes_externas = pack.mapa_fontes_externas || {};
        QA.indiceExterno = qaIndiceExterno(pack);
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
        const nLimites = QA.pack.lacunas.filter(qaTemLimite).length;
        const nExternos = Object.values(QA.pack.mapa_fontes_externas).filter(d => Object.keys(d.paginas).length).length;
        qaStatus(`Acervo carregado: ${QA.pack.chunks.length} trechos · ${QA.pack.documentos ? Object.keys(QA.pack.documentos).length : 28} documentos · ${nExternos} fontes externas por página · ${nLimites} questões com limitações (índice em ${Math.round(ms)} ms)`);
      })
      .catch((e) => {
        qaStatus("Falha ao carregar o acervo. Toque em Buscar para tentar novamente.");
        console.error(e);
      });
    QA.carregando = carregamento.finally(() => { QA.carregando = null; });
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

/* ---------- D16: motor de julgamento — interpretar → montar → compor.
   Síntese GUIADA sobre o conhecimento curado do pack (análises, normas,
   contexto, lacunas): a máquina compõe com citações, nunca inventa texto.
   Este mesmo pacote é o que a fase 3 (LLM opt-in) receberá como RAG. ---------- */

function qaScoreTexto(texto, toks) {
  let n = 0;
  for (const t of new Set(qaTokenizar(texto))) if (toks.has(t)) n++;
  return n;
}

/* D26. A unidade de recuperação é uma passagem contígua da página física.
   Os termos da matriz orientam a busca. Só o trecho literal vincula um artigo. */
function qaNormalizar(s) {
  return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
}

function qaTermosLei(texto) {
  return qaTokenizar(texto).filter(t => !/^(?:art|artigo|arts|lei|codigo|municipio|florestal|funcao|complementar|\d+)$/.test(t))
    .map(t => t.replace(/^corredores$/, "corredor").replace(/^ecologicos$/, "ecologico"));
}

function qaPassagensExternas(texto) {
  // Inclui "Art.\n78", mas não referências no meio da frase. Não juntar seções.
  return texto.split(/(?=^[ \t]*(?:Art(?:igo\s*|\.\s*|\s+)\s*\d+|(?:Seção|Capítulo|Título|Anexo)\s+[IVX\d]+\b))/gimu)
    .map(s => s.replace(/\s+/gu, " ").trim()).filter(Boolean);
}

function qaIndiceExterno(pack) {
  const blocos = [], df = new Map();
  for (const [id, fonte] of Object.entries(pack.mapa_fontes_externas)) {
    const refs = (pack.instrumentos || []).flatMap(it => it.evidencias
      .filter(e => e.documento === id && e.trecho).map(e => ({ ...e, instrumento: it.id, principal: e === it.evidencias[0] })));
    for (const [p, corpo] of Object.entries(fonte.paginas)) {
      const pagina = Number(p);
      for (const texto of qaPassagensExternas(corpo)) {
        const termos = new Set(qaTermosLei(texto));
        let artigo = texto.match(/^Art(?:igo\s*|\.\s*|\s+)\s*(\d+)\b/iu)?.[1];
        const evidencias = refs.filter(e => e.pagina_pdf === pagina && texto.includes(e.trecho));
        const continuacao = evidencias.find(e => e.continuacao_artigo);
        if (!artigo && continuacao) artigo = String(continuacao.continuacao_artigo);
        for (const t of termos) df.set(t, (df.get(t) || 0) + 1);
        blocos.push({ id, pagina, artigo, texto, termos, evidencias });
      }
    }
  }
  return { blocos, df };
}

function qaExcertoExterno(texto, termos, ancora, limite = 780) {
  if (texto.length <= limite) return texto;
  const palavras = [...texto.matchAll(/\S+/gu)];
  const posicoes = palavras.filter(m => qaTermosLei(m[0]).some(t => termos.has(t))).map(m => m.index);
  const foco = ancora ? texto.indexOf(ancora) : posicoes[0] ?? 0;
  // Melhor janela contígua que inclui o foco, com corte apenas entre palavras.
  let inicio = 0, max = -1;
  for (const { index: i } of palavras) {
    if (i > foco) break;
    if (i + limite < foco + (ancora?.length || 1)) continue;
    const s = posicoes.filter(p => p >= i && p < i + limite).length + (i + limite > foco + 180 ? 1 : 0);
    if (s > max) { inicio = i; max = s; }
  }
  const fim = texto.length <= inicio + limite ? texto.length : texto.lastIndexOf(" ", inicio + limite);
  return (inicio ? "… " : "") + texto.slice(inicio, fim) + (fim < texto.length ? " …" : "");
}

function qaPesquisaJuridica(consulta) {
  const { blocos, df } = QA.indiceExterno;
  const q = qaNormalizar(consulta);
  const numeros = [...q.matchAll(/\b(lc|lei complementar|lei(?: federal| estadual)?|conama|cetesb)\s*(?:n[ºo°.]?\s*)?(\d+(?:\.\d{3})?)(?:\/(\d{4}))?\b/g)];
  if (/\b(rejeitad\w*|anulad\w*|plc|projeto de lei)\b/.test(q) && !numeros.length) {
    return { instrumentos: [], fontesExternas: [] };
  }
  const restritas = new Set(numeros.map(([, tipo, n, ano]) => {
    const prefixo = tipo.startsWith("lei") && tipo !== "lei complementar" ? "lei" : tipo === "lei complementar" ? "lc" : tipo;
    return prefixo + "-" + n.replace(".", "").padStart(prefixo === "cetesb" ? 3 : 1, "0") + "-" + (ano || "");
  }));
  if (q.includes("codigo florestal")) restritas.add("lei-12651-");
  if (q.includes("mata atlantica")) restritas.add("lei-11428-");
  const snuc = /\bsnuc\b/.test(q) || [...restritas].some(t => t.startsWith("lei-9985-"));
  if (snuc) restritas.add("lei-9985-");
  const aceita = id => !restritas.size || [...restritas].some(prefixo => id.startsWith(prefixo));
  const artigo = q.match(/\bart(?:igo|\.)?\s*(\d+)\b/)?.[1];
  const termos = new Set(qaTermosLei(consulta));
  const frase = " " + qaTermosLei(consulta).join(" ") + " ";
  const aeias = [...termos].filter(t => /^aeia\d+$/.test(t));
  const afinidades = new Map();
  const pesos = [...termos].map(t => [t, Math.log(1 + blocos.length / (1 + (df.get(t) || 0)))]);
  const pontuar = palavras => pesos.reduce((s, [t, peso]) => s + (palavras.has(t) ? peso : 0), 0);
  const candidatos = [];
  for (const it of QA.pack.instrumentos || []) {
    const alias = it.termos.map(qaTermosLei).filter(ts => ts.length && frase.includes(" " + ts.join(" ") + " "));
    const palavras = new Set(qaTermosLei([...it.termos, it.efeito_pratico].join(" ")));
    if (aeias.length && !aeias.some(t => palavras.has(t))) continue;
    const s = pontuar(palavras);
    const forca = alias.length ? Math.max(...alias.map(ts => ts.length)) : 0;
    if (snuc && it.norma_id === "lei-federal-9985-2000") {
      if (!artigo || it.artigos.match(/\d+/g).includes(artigo)) afinidades.set(it.id, s + 30);
    } else if (forca || (s >= 7 && [...termos].filter(t => palavras.has(t)).length >= 2)) {
      afinidades.set(it.id, s + 12 * forca);
    }
  }
  const artigosEncontrados = new Set();
  for (const b of blocos) {
    if (!aceita(b.id) || (artigo && b.artigo !== artigo)) continue;
    if (aeias.length && !aeias.some(t => b.termos.has(t))) continue;
    const lexical = pontuar(b.termos);
    const refs = b.evidencias.filter(e => afinidades.has(e.instrumento) || artigo);
    const apoio = refs.map(e => (afinidades.get(e.instrumento) || 0) + (e.principal ? 9 : 0));
    const identifica = aeias.some(t => qaTokenizar(b.texto.slice(0, 35)).includes(t));
    const score = (identifica ? 3 : 0) + lexical + Math.max(0, ...apoio) + (b.artigo ? 1 : 0);
    const coincidencias = pesos.filter(([t]) => b.termos.has(t)).length;
    if (artigo && !restritas.size && termos.size && !lexical && !refs.some(e => afinidades.has(e.instrumento))) continue;
    if (!artigo && !refs.length && (lexical < 3 || coincidencias < Math.min(2, termos.size))) continue;
    if (artigo) refs.forEach(e => artigosEncontrados.add(e.instrumento));
    candidatos.push({ b, score, refs });
  }
  const instrumentos = (QA.pack.instrumentos || [])
    .filter(it => snuc && it.norma_id === "lei-federal-9985-2000" ? afinidades.has(it.id)
      : (artigo ? artigosEncontrados.has(it.id) : afinidades.has(it.id))
      && (!restritas.size || it.evidencias.some(e => aceita(e.documento))))
    .sort((a, b) => (afinidades.get(b.id) || 0) - (afinidades.get(a.id) || 0)).slice(0, 3);
  const fontesExternas = candidatos.sort((a, b) => b.score - a.score).slice(0, 6).map(({ b, score, refs }) => {
    const fonte = QA.pack.mapa_fontes_externas[b.id];
    const alvos = refs.map(e => e.trecho);
    const melhor = alvos.sort((a, c) => pontuar(new Set(qaTermosLei(c))) - pontuar(new Set(qaTermosLei(a))))[0];
    const texto = qaExcertoExterno(b.texto, termos, melhor);
    return { id: b.id, titulo: fonte.titulo, pagina: b.pagina, artigo: b.artigo, texto, score, metodo: fonte.metodo,
      instrumento: refs.find(e => texto.includes(e.trecho))?.instrumento };
  });
  return { instrumentos, fontesExternas };
}

function qaInterpretar(consulta) {
  const q = qaNormalizar(consulta);
  const toks = new Set(qaTokenizar(consulta));
  const tem = (...palavras) => palavras.some((w) => q.includes(w));
  const forcar = [];
  if (tem("posso", "pode", "permitido", "permitida", "construir", "constru", "desmatar", "supress", "licen", "lote", "edificar", "ocupar", "15.190", "lgla", "cetesb", "conama", "street view", "panoramax", "lgpd", "zppb", "zpbio", "zue", "aeia", "amplia")) forcar.push("juridico-territorial");
  if (tem("população", "populacao", "espera", "deseja", "morador", "vizinho", "visita", "participa")) forcar.push("social");
  if (tem("água", "agua", "nascente", "córrego", "corrego", "bacia", "drenagem", "abastecimento", "inunda", "chuva", "clima", "manancia")) forcar.push("fisico");
  if (tem("fauna", "flora", "espécie", "especie", "ave", "vegeta", "mata", "conserva", "saboó", "saboo", "serra", "morro", "trampol", "paisagem", "matriz", "dispers", "corredor", "alto da serra", "sao joao novo", "zppb", "zpbio")) forcar.push("ambiental");
  if (tem("trilha", "uso público", "uso publico", "infraestrutura", "gestão", "gestao", "programa", "amortecimento", "zoneamento", "icms", "saboó", "saboo", "serra", "trampol", "amplia")) forcar.push("gestao");
  const hits = new Map();
  for (const e of QA.pack.eixos || []) {
    let s = 0;
    for (const sin of e.sinais || []) {
      const ts = qaTokenizar(sin);
      if (ts.length && ts.every((t) => toks.has(t))) s += 2;
      else if (ts.some((t) => toks.has(t))) s += 1;
    }
    if (s > 0) hits.set(e.id, s);
  }
  forcar.forEach((id) => hits.set(id, (hits.get(id) || 0) + 3));
  const eixos = [...hits].sort((a, b) => b[1] - a[1]).slice(0, 2).map(([id]) => id);
  return {
    toks, eixos,
    lugar: !!QA.ponto,
    permissao: tem("posso", "pode", "permitido", "permitida", "construir", "constru", "desmatar", "supress", "licen", "lote", "edificar", "ocupar"),
    conflito: tem("conflito", "tensão", "tensao", "diverg", "contrad", "choque"),
    lacuna: tem("falta", "não há", "nao ha", "lacuna", "inexist", "desconhec", "pendent"),
  };
}

function qaPacote(consulta) {
  const p = qaInterpretar(consulta);
  // lente: docs vinculados aos eixos acionados restringem a busca verbatim
  const docsLente = p.eixos.length
    ? new Set(Object.entries(QA.pack.vinculos || {})
        .filter(([, es]) => es.some((e) => p.eixos.includes(e)))
        .map(([slug]) => slug))
    : null;
  const bruto = qaBuscar(consulta, 40);
  let trechos = docsLente ? bruto.filter((r) => docsLente.has(r.item.s)).slice(0, 4) : bruto.slice(0, 4);
  if (!trechos.length) trechos = bruto.slice(0, 4);

  const achados = [];
  for (const a of QA.pack.analises_estruturadas || []) {
    const eixosDaAnalise = [a.eixo, ...(a.eixos_complementares || [])];
    if (p.eixos.length && !p.eixos.some((e) => eixosDaAnalise.includes(e))) continue;
    for (const ach of a.achados) {
      const s = qaScoreTexto(ach.texto, p.toks);
      if (s > 0) achados.push({ s, analise: a.id, eixo: a.eixo, ...ach });
    }
  }
  achados.sort((a, b) => b.s - a.s);

  const relacoes = [];
  for (const a of QA.pack.analises_estruturadas || []) {
    for (const r of a.relacoes || []) {
      const s = qaScoreTexto(r.fato + " " + r.detalhe, p.toks);
      if (s > 0 || (p.conflito && r.termo)) relacoes.push({ s, analise: a.id, ...r });
    }
  }
  relacoes.sort((a, b) => b.s - a.s);

  const documentos = QA.pack.normas.map((n) => {
    const uso = n.tipo === "projeto-de-lei" ? "historico" : n.uso || n.tipo;
    const complementar = uso === "historico" || uso === "referencial";
    const afinidade = !complementar && (n.eixos || []).some((e) => p.eixos.includes(e)) ? 2 : 0;
    const s = afinidade + qaScoreTexto([n.numero, n.assunto, n.base].join(" "), p.toks);
    return { n, s, uso, complementar };
  }).filter((x) => x.s > 0).sort((a, b) => b.s - a.s);
  const normas = documentos.filter((x) => !x.complementar).slice(0, 5).map((x) => x.n);
  const historico = documentos.filter((x) => x.uso === "historico").slice(0, 3).map((x) => x.n);
  const referenciais = documentos.filter((x) => x.uso === "referencial").slice(0, 2).map((x) => x.n);
  const { instrumentos, fontesExternas } = qaPesquisaJuridica(consulta);

  const nomeEnt = Object.fromEntries((QA.pack.entidades || []).map((e) => [e.id, (e.nome || e.id)]));
  const contexto = (QA.pack.contexto || [])
    .map((r) => ({ r, s: qaScoreTexto((nomeEnt[r.sujeito] || r.sujeito) + " " + (nomeEnt[r.objeto] || r.objeto), p.toks) }))
    .filter((x) => x.s > 0).sort((a, b) => b.s - a.s).slice(0, 3).map((x) => x.r);

  const lacunas = QA.pack.lacunas.filter(qaTemLimite)
    .map((l) => ({ l, s: (p.eixos.includes(l.eixo) ? 2 : 0) + qaScoreTexto(l.sintese || l.descricao || "", p.toks) }))
    .filter((x) => x.s > 0 || (p.lacuna && !p.eixos.length))
    .sort((a, b) => b.s - a.s).slice(0, 4).map((x) => x.l);

  return { p, trechos, achados: achados.slice(0, 4), relacoes: relacoes.slice(0, 3), normas, historico, referenciais, instrumentos, fontesExternas, contexto, lacunas };
}

function qaCitacoesDoc(evs, max = 3) {
  const partes = [];
  for (const e of evs || []) {
    const titulo = esc(qaTitulo(e.slug));
    (e.paginas || []).slice(0, 2).forEach((pag, i) => {
      partes.push(`<a class="qa-md" href="fontes/ver.html?doc=${e.slug}&p=${pag}">${i === 0 ? titulo + " " : ""}[[p.${pag}]]</a>`);
    });
    if (partes.length >= max) break;
  }
  return partes.slice(0, max).join(" · ");
}

function qaNomeEixo(id) {
  const e = (QA.pack.eixos || []).find((x) => x.id === id);
  return e ? e.nome || id : id;
}

function qaCabecalhoLente(pac) {
  const lente = pac.p.eixos.length ? pac.p.eixos.map(qaNomeEixo).join(" + ") : "busca livre";
  const lugar = pac.p.lugar ? ` · lugar tocado: ${QA.ponto.lat.toFixed(5)}, ${QA.ponto.lon.toFixed(5)}` : "";
  return `<p class="qa-lente">Lente de julgamento: <strong>${esc(lente)}</strong>${lugar} — síntese montada do acervo; confira as evidências.</p>`;
}

function qaLinkPaginaExterna(id, p, rotulo = `[[p.${p}]]`) {
  const fonte = QA.pack.mapa_fontes_externas[id];
  if (!fonte?.paginas[p]) return esc(rotulo);
  const url = "fontes/referencias/" + fonte.arquivo;
  return `<a class="qa-md" href="${esc(url)}#page=${p}" target="_blank" rel="noopener" title="${esc(fonte.titulo)}">${esc(rotulo)}</a>`;
}

function qaEvidenciasInstrumento(it) {
  if (!it.evidencias.length) return qaLinkFonteExterna(it.fonte_externa) + " · texto sem paginação";
  const lidas = new Set();
  const links = [];
  for (const { documento, pagina_pdf: p, origem } of it.evidencias) {
    const chave = documento + "/" + p;
    if (lidas.has(chave)) continue;
    lidas.add(chave);
    if (origem) {
      const nome = documento === "elo51" ? "DO 785" : "Expediente 204719";
      links.push(`<a href="${esc(origem)}#page=${p}" target="_blank" rel="noopener">${nome} [[p.${p}]]</a> (referência externa)`);
    } else {
      const nome = QA.pack.documentos_externos[documento]?.titulo.split(" — ")[0] || documento;
      links.push(qaLinkPaginaExterna(documento, p, `${nome} [[p.${p}]]`));
    }
  }
  return links.join(" · ");
}

function qaSecaoJuridica(pac) {
  let html = "";
  if (pac.instrumentos.length) {
    html += `<div class="qa-resposta qa-instrumentos"><strong>Instrumentos de proteção territorial</strong><ul>`
      + pac.instrumentos.map(it => {
        const condicao = it.aplicabilidade_imediata === "vigente-sem-nova-lei"
          ? "Conferir os requisitos do caso" : it.aplicabilidade_imediata === "depende-lei-especifica-perimetro" ? "Depende de lei que delimite o perímetro"
          : it.aplicabilidade_imediata.replace(/-/g, " ").replace("depende ", "Depende de ");
        return `<li><strong>${esc(it.termos[0])}</strong> · ${esc(it.artigos)}<br>${esc(it.efeito_pratico)} <small>${esc(condicao)}.</small><br>${qaEvidenciasInstrumento(it)}</li>`;
      }).join("") + "</ul></div>";
  }
  if (pac.fontesExternas.length) {
    html += `<div class="qa-resposta qa-externas"><strong>Dispositivos nas fontes jurídicas externas</strong>
      <p>Trechos para conferir no PDF. A busca não certifica vigência nem incidência no ponto do mapa.</p><ul>`
      + pac.fontesExternas.map(r => `<li><strong>${esc(r.titulo)} ${qaLinkPaginaExterna(r.id, r.pagina)}</strong>`
        + (r.artigo && !/^Art/i.test(r.texto) ? " · Art. " + esc(r.artigo) + " (trecho)" : "")
        + (r.metodo === "ocr_winrt_ptbr" ? " · OCR" : "") + `<br><span>${esc(r.texto)}</span></li>`).join("")
      + "</ul></div>";
  }
  return html;
}

function qaSecaoResposta(pac) {
  let html = "";
  if (pac.p.permissao && QA.ponto) {
    const z40 = (QA.ponto.porVetor["zoneamento-vigente-lc40-2006"] || [])[0];
    const pda = (QA.ponto.porVetor["zoneamento-ambiental-pda-2019"] || [])[0];
    html += `<div class="qa-resposta"><strong>No lugar tocado</strong> (${QA.ponto.lat.toFixed(5)}, ${QA.ponto.lon.toFixed(5)}): `
      + (z40 ? `zona <strong>${esc(z40.denominacao || z40.sigla || "—")}</strong> da LC 40/2006 — ${esc(qaCorta(z40.descricao || "", 160))}` : "sem feição do zoneamento vigente")
      + (pda ? ` · classe na reconstrução do PDA 2019 <strong>${esc(qaPropRotulo(pda, "zoneamento-ambiental-pda-2019") || "—")}</strong> · leitura aproximada, sem efeito cadastral` : "")
      + `.</div>`;
  }
  html += qaSecaoJuridica(pac);
  if (pac.achados.length) {
    html += `<div class="qa-resposta"><strong>O que o julgamento curado diz</strong><ul>`
      + pac.achados.map((a) => a.simulacao
        ? `<li>${esc(a.texto)} <a class="qa-md" href="${urlEstudo(a.analise)}#${a.secao || "matas-alem-dos-500-metros"}">Mapa e cálculo do projeto</a>${a.evidencias.length ? " · Proposta da oficina em " + qaCitacoesDoc(a.evidencias) : ""}</li>`
        : `<li>${esc(a.texto)} ${qaCitacoesDoc(a.evidencias)}${a.qualidade ? ` <small>(${esc(a.qualidade)})</small>` : ""} <a class="qa-md" href="${urlEstudo(a.analise)}#achados">análise ${esc(qaNomeEixo(a.eixo))}</a></li>`).join("")
      + `</ul></div>`;
  }
  for (const [titulo, lista] of [["Normas para conferir", pac.normas], ["Histórico legislativo e documental", pac.historico], ["Estudos e referências técnicas", pac.referenciais]]) {
    if (!lista?.length) continue;
    html += `<div class="qa-resposta"><strong>${titulo}</strong><ul>`
      + lista.map((n) => {
        const cit = (n.citacoes || [])[0];
        const relFonte = String(n.fonte_externa || "").replace(/^fontes_externas\//, "").replace(/\\/g, "/");
        const externo = Object.values(QA.pack.documentos_externos || {}).find(d => d.arquivo === relFonte.split(" ")[0]);
        const faixa = externo ? " · " + externo.paginas + " p." : "";
        return `<li>${esc(n.numero && n.numero !== "" ? n.numero : n.id)} — ${esc(n.assunto)}`
          + (cit ? ` <a class="qa-md" href="fontes/ver.html?doc=${cit.slug}&p=${cit.p}">[[p.${cit.p}]]</a>` : "")
          + faixa + (n.fonte_externa ? " " + qaLinkFonteExterna(n.fonte_externa) : "") + `</li>`;
      }).join("")
      + `</ul></div>`;
  }
  if (pac.contexto.length) {
    html += `<div class="qa-resposta"><strong>Contexto territorial pertinente</strong>${qaFormatarContexto(pac.contexto)}</div>`;
  }
  return html;
}

const QA_COR_TERMO = { harmonia: "#2e7d32", complementaridade: "#1565c0", "tensão": "#ef6c00", conflito: "#c62828" };

function qaSecaoRelacoes(pac) {
  if (!pac.relacoes.length) return "";
  return `<div class="qa-resposta"><strong>Relações entre eixos</strong>`
    + pac.relacoes.map((r) => `<p class="qa-rel">${r.termo ? `<span class="qa-termo" style="background:${QA_COR_TERMO[r.termo] || "#666"}">${esc(r.termo)}</span> ` : ""}${esc(r.fato)}${r.a ? ` — ${esc(r.a)} ↔ ${esc(r.b)}` : ""} <a class="qa-md" href="${urlEstudo(r.analise)}#relacoes-entre-eixos">análise</a><br><small>${esc(r.detalhe)}</small></p>`).join("")
    + `</div>`;
}

function qaTemLimite(l) {
  return l.status === "aberta" || ["limite", "parcial"].includes(l.desfecho);
}

function qaSecaoLacunas(pac) {
  if (!pac.lacunas.length) return "";
  return `<div class="qa-resposta"><strong>Limites das evidências</strong>`
    + pac.lacunas.map((l) => `<p class="qa-lacuna">${esc(l.id)} — ${esc(l.sintese || l.descricao)}</p>`).join("")
    + `<p class="qa-vazio">Consulte o registro de cada questão em <a href="${QA_REPO}eixos/lacunas.yaml" target="_blank" rel="noopener">eixos/lacunas.yaml</a>.</p></div>`;
}

function qaSecaoEvidencias(pac, consulta) {
  if (!pac.trechos.length) return "";
  return `<div class="qa-resposta"><strong>Evidências no acervo (verbatim)</strong>`
    + pac.trechos.map(({ item }) => {
      const trecho = item.t.slice(0, 240);
      let cit, extra = "";
      if (item.s.startsWith("analise:")) {
        const caminho = urlEstudo(item.s.slice(8));
        cit = `<a href="${caminho}">${esc(item.s.slice(8))}</a>`;
        extra = " <small>(análise curada do repositório)</small>";
      } else {
        const doc = qaTitulo(item.s);
        cit = `<a href="fontes/ver.html?doc=${item.s}&p=${item.p}" target="_blank" rel="noopener">${esc(doc)} [[p.${item.p}]]</a>`;
      }
      return `<div class="qa-item">${qaResaltar(trecho, consulta)}… <span class="qa-cit">${cit}${extra}</span></div>`;
    }).join("")
    + `</div>`;
}

async function qaRenderResultados(consulta) {
  if (!QA.pack) {
    qaStatus("Carregando o acervo para responder à pergunta…");
    await qaCarregar();
    if (!QA.pack) return;
  }
  const alvo = el("qa-resultados");
  const pac = qaPacote(consulta);
  QA.ultimaConsulta = consulta; // consumido pela IA local (qa-ia.js)
  QA.ultimoPacote = pac;
  if (typeof QAIA !== "undefined" && QAIA.reset) QAIA.reset(); // resposta anterior não vale para a nova pergunta
  const temAlgo = pac.trechos.length || pac.achados.length || pac.relacoes.length || pac.lacunas.length || pac.normas.length || pac.historico.length || pac.referenciais.length || pac.instrumentos.length || pac.fontesExternas.length || pac.contexto.length;
  if (!temAlgo) {
    alvo.innerHTML = `<p class="qa-vazio">Nada encontrado no acervo para “${esc(consulta)}”. Isso pode ser uma lacuna registrada — veja as lacunas no dossiê ou em <a href="${QA_REPO}eixos/lacunas.yaml" target="_blank" rel="noopener">eixos/lacunas.yaml</a>.</p>`;
    return;
  }
  alvo.innerHTML = qaCabecalhoLente(pac) + qaSecaoResposta(pac) + qaSecaoRelacoes(pac) + qaSecaoLacunas(pac) + qaSecaoEvidencias(pac, consulta);
}

/* ---------- dossiê do ponto (determinístico) ---------- */
function qaGeoVetores() {
  if (QA.vetores) return Promise.resolve(QA.vetores);
  const vetores = (typeof camadas !== "undefined" ? camadas : []).filter((c) => c.cfg.tipo === "vetor");
  const tarefas = vetores.map((c) =>
    fetch(c.cfg.arquivo).then((r) => r.json()).then((gj) => [c.cfg.id, gj])
  );
  const serrasPromessa = QA.redeSerras
    ? Promise.resolve(QA.redeSerras)
    : fetch("dados/entorno/rede-serras.json").then((r) => r.ok ? r.json() : null).catch(() => null);
  return Promise.all([Promise.all(tarefas), serrasPromessa]).then(([pares, serras]) => {
    QA.vetores = Object.fromEntries(pares);
    if (serras) QA.redeSerras = serras;
    return QA.vetores;
  });
}

/* extrai a lista de polígonos de qualquer geometria — os vetores do acervo
   têm Polygon, MultiPolygon E GeometryCollection (zoneamento PDA 2019, RBCV).
   Cada polígono = array de anéis [exterior, hole1, hole2...]. */
function qaPoligonosDe(g) {
  if (!g) return [];
  if (g.type === "Polygon") return [g.coordinates];
  if (g.type === "MultiPolygon") return g.coordinates;
  if (g.type === "GeometryCollection") {
    const polys = [];
    for (const geom of g.geometries) {
      if (geom.type === "Polygon") polys.push(geom.coordinates);
      else if (geom.type === "MultiPolygon") polys.push(...geom.coordinates);
      else if (geom.type === "GeometryCollection") polys.push(...qaPoligonosDe(geom));
    }
    return polys;
  }
  return [];
}

function qaPontoEmPoligono(lat, lon, poligono) {
  const [exterior, ...vazios] = poligono;
  return Boolean(exterior && qaPontoEmAro(lat, lon, exterior))
    && !vazios.some(anel => qaPontoEmAro(lat, lon, anel));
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
  if (cfgId === "zoneamento-ambiental-pda-2019") return p.nome_classe || p.classe || p.codigo_classe || "";
  if (cfgId === "apa-itupararanga") return "APA da Represa de Itupararanga";
  if (cfgId === "rbcv-cinturao-verde") return p.nome || p.categoria || "RBCV — Cinturão Verde";
  return p.nome_classe || p.zoneamento || p.zona || p.classe || p.nome || "";
}

function qaIntersecao(lat, lon) {
  const achados = {};
  for (const [id, gj] of Object.entries(QA.vetores || {})) {
    if (id === "rbcv-cinturao-verde") continue; // Somente contexto regional.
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

function qaFormatarContexto(lista) {
  const linhas = lista || QA.pack.contexto;
  const nomes = Object.fromEntries(QA.pack.entidades.map((e) => [e.id, e.nome || e.id]));
  const fmt = (id) => String(id).startsWith("papel:") ? id.slice(6).replace(/-/g, " ") : (nomes[id] || id);
  return linhas.map((r) =>
    `<p><strong>${esc(fmt(r.sujeito))}</strong> ${esc(r.predicado)} <strong>${esc(fmt(r.objeto))}</strong> <small>(${esc(r.confianca)}${r.evidencia ? " · " + esc(qaCorta(r.evidencia, 100)) : ""})</small></p>`
  ).join("");
}

function qaLinkFonteExterna(fe) {
  if (/^https:\/\/[^\s]+$/.test(fe)) {
    return `<a href="${esc(fe)}" target="_blank" rel="noopener">Fonte original</a>`;
  }
  const m = String(fe || "").match(/(fontes_externas\/[^\s,;)"]+\.pdf)/);
  return m ? `<a href="${QA_REPO + m[1]}" target="_blank" rel="noopener">PDF</a>` : "";
}

function qaDossie(latlng) {
  qaGeoVetores().then((gjs) => {
    const lat = latlng.lat, lon = latlng.lng;
    if (QA.marcador) mapa.removeLayer(QA.marcador);
    QA.marcador = L.circleMarker([lat, lon], { radius: 7, color: "#fff", weight: 2, fillColor: "#c0392b", fillOpacity: 0.95 }).addTo(mapa);

    const achados = qaIntersecao(lat, lon);
    QA.ponto = { lat, lon, porVetor: achados };  // alimenta a lente de julgamento (D16)
    const cartas = (typeof camadas !== "undefined" ? camadas : [])
      .filter((c) => c.cfg.tipo !== "vetor" && c.cfg.tipo !== "carta-pda")
      .filter((c) => { const b = boundsDe(c.cfg); return lat <= b[1][0] && lat >= b[0][0] && lon <= b[1][1] && lon >= b[0][1]; });

    const linha = (rotulo, corpo) => corpo ? `<div class="qa-linha"><strong>${rotulo}</strong>${corpo}</div>` : "";
    let html = `<p class="qa-coord">${lat.toFixed(5)}, ${lon.toFixed(5)}</p>`;

    const z40 = (achados["zoneamento-vigente-lc40-2006"] || [])[0];
    const z40Fonte = [z40 && z40.lei_regulamentadora ? esc(z40.lei_regulamentadora) : "",
      z40 && z40.fonte_oficial ? esc(z40.fonte_oficial) : ""].filter(Boolean).join(" · ");
    html += linha("Zoneamento vigente (LC 40/2006):", z40
      ? `<span class="qa-zona" style="border-color:${z40.cor || z40.cor_hex || "#888"}">${esc(z40.denominacao || z40.sigla || "—")}</span> ${z40.descricao ? esc(z40.descricao) : ""}${z40Fonte ? ` <small>(${z40Fonte})</small>` : ""}`
      : "sem feição vetorial neste ponto");

    const pda = (achados["zoneamento-ambiental-pda-2019"] || [])[0];
    html += linha("PDA 2019 · reconstrução", (pda
      ? `<span class="qa-zona" style="border-color:${pda.cor_hex || "#888"}">${esc(qaPropRotulo(pda, "zoneamento-ambiental-pda-2019") || "—")}</span>`
      : "Sem classe identificada") + " · leitura aproximada, sem efeito cadastral.");

    html += linha("Zona de amortecimento da Mata da Câmara", `A incidência neste ponto depende de ato e cartografia validados. A equipe propôs 500 m. <a class="qa-md" href="fontes/ver.html?doc=relatorio-tecnico&amp;p=236">Ler a proposta técnica</a> · <a class="qa-md" href="fontes/ver.html?doc=relatorio-tecnico&amp;p=225">Ver a alternativa da oficina</a> · <a class="qa-md" href="fontes/ver.html?doc=anexo-iii&amp;p=7">Ver a prancha</a>`);

    const subzonasSerras = QA.redeSerras?.subzonas_zppbio || [];
    const subzTexto = subzonasSerras.length
      ? subzonasSerras.map(s => `${esc(s.nome)} (centro a ${(qaDistMetros(lat, lon, s.centro_latlon[0], s.centro_latlon[1]) / 1000).toFixed(1)} km)`).join(" · ")
      : "Mata da Câmara, Saboó, Alto da Serra e São João Novo";
    html += linha("Rede de serras e trampolins (ZPPB / LC 103/2020):", (pda?.codigo_classe === "ZPBIO"
      ? "<strong>Ponto dentro de subzona ZPPB</strong> · "
      : "") + `Saboó a 16,8 m (hiato direto 33,3 m), Alto da Serra a 37,1 m e São João Novo a 8,4 m por trampolins ecológicos. Centros ZPPB: ${subzTexto}. <a class="qa-md" href="mapa.html?serras=1&amp;estudo=zona-de-amortecimento-e-revisao-rejeitada">Abrir rede no mapa</a> · <a class="qa-md" href="estudos/zona-de-amortecimento-e-revisao-rejeitada.html#morro-do-saboo">Ler análise completa</a>`);

    const apa = (achados["apa-itupararanga"] || [])[0];
    html += linha("APA Itupararanga:", apa
      ? `Dentro no mapa · ${esc(apa.descricao || "")} ${apa.implicacao_juridica ? `<small>${esc(apa.implicacao_juridica)}</small>` : ""}`
      : (() => {
          let melhor = Infinity;
          for (const f of (gjs["apa-itupararanga"] || { features: [] }).features || []) {
            melhor = Math.min(melhor, qaDistAGeometriaMetros(lat, lon, f.geometry));
          }
          return `Fora no mapa${melhor < Infinity ? ` · limite mais próximo ≈ ${(melhor / 1000).toFixed(1)} km` : ""} <small>(SEMIL/SIAP, escala regional. A divisa da APA fica a cerca de 4,78 km do parque. A distância acima é a do ponto consultado.)</small>`;
        })());

    html += linha("Reserva da Biosfera (RBCV/UNESCO)",
      'O <a class="qa-md" href="fontes/ver.html?doc=relatorio-tecnico&amp;p=11">relatório, p. 11</a> situa o parque na reserva. ' +
      'A reconstrução regional diverge da carta de 2019. A distância até o limite fica indeterminada neste ponto.');

    html += linha("Cartas que cobrem o ponto:", cartas.length
      ? cartas.map((c) => `<span class="qa-chip-carta">${esc(c.cfg.nome)}</span>${c.cfg.origem_md ? ` <a class="qa-md" href="${linkPagina(c.cfg.id, 1)}">texto</a>` : ""}`).join(" ")
      : "nenhuma");

    html += `<div class="qa-linha"><strong>Contexto territorial do parque</strong>${qaFormatarContexto()}</div>`;

    const idsNormas = ["lei-municipal-2499-1999", "lei-complementar-39-2006", "lei-complementar-40-2006", "lei-complementar-103-2020-pda", "lei-federal-11428-2006-mata-atlantica", "resolucao-conama-428-2010"].concat(apa ? ["lei-estadual-11579-2003-apa-itupararanga", "plano-de-manejo-apa-itupararanga"] : []);
    html += linha("Normas aplicáveis:", QA.pack.normas
      .filter((n) => idsNormas.includes(n.id))
      .map((n) => `<p class="qa-norma">${esc(n.numero && n.numero !== "" ? n.numero : n.id)} — ${esc((n.assunto || "").slice(0, 120))} ${n.fonte_externa ? qaLinkFonteExterna(n.fonte_externa) : ""}</p>`)
      .join(""));

    html += linha("Limites dos dados", QA.pack.lacunas.filter(qaTemLimite)
      .map(l => `<p class="qa-lacuna">${esc(l.sintese || l.descricao)}</p>`).join(""));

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

["Posso construir no entorno do parque?", "Como a Mata da Câmara se conecta ao Saboó e às serras?", "Quais os conflitos entre uso urbano e conservação?", "Para onde vai a água do parque?", "O que a população espera do parque?", "O que falta ao plano de manejo?"].forEach((q) => {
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
