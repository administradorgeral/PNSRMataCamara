"use strict";

/* IA do "Pergunte ao mapa" — Gemini via BYOK (substitui a fase 3 local, D15).
   - A CHAVE NUNCA ESTÁ NESTE ARQUIVO nem em nenhum outro do repositório:
     o portal é estático e público (GitHub Pages) — qualquer chave embutida
     seria raspada. A chave vem do usuário (localStorage, no aparelho).
   - Recebe SOMENTE o pacote de evidências montado pelo motor D16
     (QA.ultimoPacote) com instrução fechada: responder só com os blocos,
     citar [[p.N]] como aparecem e declarar LACUNA quando não houver evidência.
   - Saída validada deterministicamente (D8): resposta sem citação e citação
     fora do pacote ganham aviso visível; a fonte citada prevalece.
   - Fluxo de dados honesto: a pergunta e trechos do acervo público são
     enviados à API do Google; não há servidor nosso no caminho.
   - Modelos: primário gemini-4-carbon com fallback automático para
     gemini-3.6-flash (bancada 2026-12-09: com thinkingBudget 0, carbon 5,5 s,
     flash 1,8 s; sem o budget, carbon levava 53 s e neon/hydrogen devolviam
     texto vazio — ver docs/pergunte-ao-mapa.md). */

const QAIA = {
  MODELOS: ["gemini-4-carbon", "gemini-3.6-flash"],
  API: "https://generativelanguage.googleapis.com/v1beta/models",
  CHAVE_STORAGE: "pnmsr-gemini-key",
  MAX_BLOCOS: 9,
  MAX_TRECHO: 400,
  gerando: false,
};

QAIA.chaveDe = function () {
  try {
    // remove TODA whitespace: cola no celular costuma trazer espaço/quebra
    return (localStorage.getItem(QAIA.CHAVE_STORAGE) || "").replace(/\s+/g, "");
  } catch (e) {
    return "";
  }
};

QAIA.salvarChave = function (valor) {
  try {
    localStorage.setItem(QAIA.CHAVE_STORAGE, String(valor || "").replace(/\s+/g, ""));
  } catch (e) { /* modo privado: funciona só nesta sessão */ }
};

QAIA.removerChave = function () {
  try { localStorage.removeItem(QAIA.CHAVE_STORAGE); } catch (e) { /* nada a fazer */ }
};

QAIA.mascara = function (k) {
  return k.length > 13 ? k.slice(0, 7) + "…" + k.slice(-4) : "•••";
};

/* ---------- pacote D16 → blocos de evidência + prompt fechado ---------- */

QAIA.blocosDe = function (pac) {
  const nomes = Object.fromEntries((QA.pack.entidades || []).map((e) => [e.id, e.nome || e.id]));
  const blocos = [];
  const add = (rotulo, texto) => {
    if (texto && blocos.length < QAIA.MAX_BLOCOS) blocos.push(`[${rotulo}] ${String(texto).trim()}`);
  };
  (pac.achados || []).slice(0, 3).forEach((a) => {
    const cit = (a.evidencias || []).map((e) => (e.paginas || []).map((p) => `[[p.${p}]]`).join(" ")).filter(Boolean).join(" ");
    add(`Julgamento curado do plano ${cit}`, a.texto);
  });
  (pac.normas || []).slice(0, 3).forEach((n) => {
    const cit = n.citacoes && n.citacoes[0] ? ` [[p.${n.citacoes[0].p}]]` : "";
    add(`Norma ${n.numero && n.numero !== "" ? n.numero : n.id}${cit}`, n.assunto || "");
  });
  (pac.trechos || []).slice(0, 3).forEach(({ item }) => {
    if (item.s.startsWith("analise:")) return; // análises já entram como julgamento curado
    add(`${qaTitulo(item.s)} [[p.${item.p}]]`, item.t.slice(0, QAIA.MAX_TRECHO));
  });
  (pac.contexto || []).slice(0, 2).forEach((r) => {
    const sujeito = nomes[r.sujeito] || r.sujeito, objeto = nomes[r.objeto] || r.objeto;
    add("Contexto territorial curado", `${sujeito} ${r.predicado} ${objeto} — evidência: ${r.evidencia || r.base || ""}`);
  });
  (pac.lacunas || []).slice(0, 2).forEach((l) => {
    add("Lacuna aberta do repositório", `${l.descricao} (o acervo ainda não responde a este ponto)`);
  });
  return blocos;
};

QAIA.montarPrompt = function (consulta) {
  const pac = QA.ultimoPacote || {};
  const blocos = QAIA.blocosDe(pac);
  if (!blocos.length) return null;
  const corpo = blocos.join("\n");
  const mapaPaginas = {};
  const permitidas = new Set();
  // mapa página→slug a partir dos dados ESTRUTURADOS do pacote (não do texto
  // do rótulo, que pode diferir do slug por acento/traço)
  const registra = (slug, paginas) => {
    if (!slug) return;
    (paginas || []).forEach((p) => {
      if (!mapaPaginas[p]) mapaPaginas[p] = slug;
      permitidas.add(Number(p));
    });
  };
  (pac.achados || []).slice(0, 3).forEach((a) => (a.evidencias || []).forEach((e) => registra(e.slug, e.paginas)));
  (pac.normas || []).slice(0, 3).forEach((n) => (n.citacoes || []).forEach((c) => registra(c.slug, [c.p])));
  (pac.trechos || []).slice(0, 3).forEach(({ item }) => {
    if (item.s.startsWith("analise:")) return;
    registra(item.s, [item.p]);
  });
  for (const m of corpo.matchAll(/\[\[p\.(\d+)\]\]/g)) permitidas.add(Number(m[1]));
  return {
    sistema: [
      "Você é o assistente do Plano de Manejo do Parque Natural Municipal de São Roque \"Mata da Câmara\".",
      "Responda SOMENTE com o conteúdo dos BLOCOS DE EVIDÊNCIA fornecidos.",
      "Regras obrigatórias:",
      "1. Toda afirmação deve trazer a citação da fonte exatamente como aparece nos blocos, por exemplo [[p.196]].",
      "2. Se os blocos não responderem à pergunta, comece a resposta com LACUNA: e explique em uma frase o que falta.",
      "3. Não use conhecimento externo. Não invente dados, números ou páginas.",
      "4. Português, no máximo 120 palavras, sem mostrar raciocínio.",
    ].join("\n"),
    usuario: `PERGUNTA: ${consulta}\n\nBLOCOS DE EVIDÊNCIA (única fonte permitida):\n${corpo}`,
    permitidas,
    mapaPaginas,
  };
};

/* ---------- validação determinística da saída (a máquina confere, D8) ---------- */

QAIA.validar = function (texto, permitidas) {
  const avisos = [];
  const citadas = [...String(texto).matchAll(/\[\[p\.(\d+)\]\]/g)].map((m) => Number(m[1]));
  if (!citadas.length && !/^lacuna/i.test(String(texto).trim())) {
    avisos.push("resposta sem citação verificável — confira no acervo antes de usar");
  }
  const fora = [...new Set(citadas)].filter((p) => !permitidas.has(p));
  if (fora.length) {
    avisos.push(`citação fora do pacote (não verificada): ${fora.map((p) => `[[p.${p}]]`).join(", ")}`);
  }
  return avisos;
};

QAIA.limpar = function (t) {
  const ABRE = "<" + "think" + ">";  // construídas em partes: o literal é mutilado em gravações desta cadeia
  const FECHA = "</" + "think" + ">";
  return String(t)
    .replace(new RegExp(ABRE + "[\\s\\S]*?" + FECHA, "gi"), "")
    .replace(new RegExp(ABRE + "[\\s\\S]*", "i"), "")
    .trim();
};

QAIA.renderTexto = function (texto, prompt) {
  let t = esc(texto);
  t = t.replace(/\[\[p\.(\d+)\]\]/g, (m, p) => {
    const slug = prompt.mapaPaginas[p];
    return slug ? `<a class="qa-md" href="fontes/ver.html?doc=${slug}&p=${p}">[[p.${p}]]</a>` : m;
  });
  return t;
};

/* ---------- chamada à API (generateContent, sem streaming — robustez) ---------- */

QAIA.progresso = function (txt) {
  const s = el("qa-ia-status");
  s.hidden = false;
  s.textContent = txt;
};

QAIA.chamarGemini = async function (prompt, chave) {
  let ultimoErro = null;
  for (let i = 0; i < QAIA.MODELOS.length; i++) {
    const modelo = QAIA.MODELOS[i];
    const resp = await fetch(`${QAIA.API}/${modelo}:generateContent`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-goog-api-key": chave },
      body: JSON.stringify({
        systemInstruction: { parts: [{ text: prompt.sistema }] },
        contents: [{ role: "user", parts: [{ text: prompt.usuario }] }],
        generationConfig: { temperature: 0, maxOutputTokens: 2048, thinkingConfig: { thinkingBudget: 0 } },
      }),
    });
    if (resp.ok) {
      const data = await resp.json();
      if (data.promptFeedback && data.promptFeedback.blockReason) {
        const e = new Error(`pedido bloqueado pela API (${data.promptFeedback.blockReason})`);
        e.tipo = "bloqueio";
        throw e;
      }
      const cand = data.candidates && data.candidates[0];
      if (!cand || !cand.content || !Array.isArray(cand.content.parts)) {
        throw new Error("resposta sem conteúdo (candidates vazio)");
      }
      // partes de raciocínio (thought) não são resposta; junta só o texto final
      const texto = cand.content.parts.filter((p) => !p.thought).map((p) => p.text || "").join("");
      if (!texto && cand.finishReason && cand.finishReason !== "STOP") {
        throw new Error(`geração interrompida (${cand.finishReason})`);
      }
      return texto;
    }
    let msg = `erro ${resp.status} da API`;
    try {
      const err = await resp.json();
      if (err.error && err.error.message) msg = err.error.message;
    } catch (e) { /* corpo não-JSON */ }
    // modelo indisponível/depreciado → tenta o próximo da lista
    if (resp.status === 404 && i < QAIA.MODELOS.length - 1) {
      ultimoErro = new Error(msg);
      continue;
    }
    const e = new Error(msg);
    if (resp.status === 400 || resp.status === 401) e.tipo = "chave";
    else if (resp.status === 403) e.tipo = "conta";
    else if (resp.status === 429) e.tipo = "cota";
    throw e;
  }
  throw ultimoErro || new Error("nenhum modelo disponível");
};

/* ---------- pergunta → resposta com guarda em cada passo ---------- */

QAIA.perguntar = async function () {
  if (QAIA.gerando) return;
  const chave = QAIA.chaveDe();
  if (!chave) {
    QAIA.abrirDialogo("");
    return;
  }
  const consulta = QA.ultimaConsulta;
  if (!consulta) {
    QAIA.progresso("Faça uma pergunta ao acervo primeiro — a IA só trabalha sobre o pacote já montado.");
    return;
  }
  const prompt = QAIA.montarPrompt(consulta);
  if (!prompt) {
    QAIA.progresso("O pacote desta pergunta não tem evidências para alimentar a IA — a resposta honesta é a lacuna.");
    return;
  }
  QAIA.gerando = true;
  el("qa-ia-btn").disabled = true;
  QAIA.progresso(`consultando ${QAIA.MODELOS[0]}…`);
  const saida = el("qa-ia-resposta");
  try {
    const texto = QAIA.limpar(await QAIA.chamarGemini(prompt, chave));
    if (!texto) throw new Error("resposta vazia do modelo");
    saida.hidden = false;
    saida.innerHTML = `<p class="qa-ia-aviso">Resposta gerada por IA (Gemini) a partir do pacote de evidências; a fonte citada prevalece. Sua pergunta e trechos do acervo foram enviados à API do Google. Validação: citações fora do pacote são marcadas.</p><div class="qa-ia-texto"></div><div class="qa-ia-avisos"></div>`;
    saida.querySelector(".qa-ia-texto").innerHTML = QAIA.renderTexto(texto, prompt);
    const avisos = QAIA.validar(texto, prompt.permitidas);
    saida.querySelector(".qa-ia-avisos").innerHTML = avisos.map((a) => `<p class="qa-ia-aviso">Atenção: ${esc(a)}.</p>`).join("");
    QAIA.progresso("");
  } catch (e) {
    const tipo = e.tipo || "";
    const prefixo = tipo === "chave" ? "Chave recusada" : tipo === "conta" ? "Pendência na conta da API (a chave está gravada; verifique cobrança/verificação no AI Studio)" : tipo === "cota" ? "Cota gratuita da API atingida — aguarde um instante" : "Falha na IA";
    QAIA.progresso(`${prefixo}: ${e.message || e} — a busca com citação continua disponível acima.`);
    if (tipo === "chave") QAIA.abrirDialogo("A chave gravada neste aparelho foi recusada pela API. Cole-a novamente (copie do AI Studio sem espaços):");
  } finally {
    QAIA.gerando = false;
    el("qa-ia-btn").disabled = false;
  }
};

QAIA.reset = function () {
  const r = el("qa-ia-resposta");
  if (r) { r.hidden = true; r.innerHTML = ""; }
  const s = el("qa-ia-status");
  if (s) { s.hidden = true; s.textContent = ""; }
};

/* ---------- fiação da interface (BYOK) ---------- */

QAIA.abrirDialogo = function (aviso) {
  const av = el("qa-ia-aviso-chave");
  if (av) {
    av.textContent = aviso || "";
    av.hidden = !aviso;
  }
  const previa = el("qa-ia-previa");
  const k = QAIA.chaveDe();
  if (previa) {
    previa.textContent = k ? `Chave gravada neste aparelho: ${QAIA.mascara(k)}` : "Nenhuma chave gravada neste aparelho.";
  }
  el("qa-ia-consent").hidden = false;
  el("qa-ia-key").focus();
};

el("qa-ia-btn").onclick = () => QAIA.perguntar();
el("qa-ia-trocar").onclick = () => QAIA.abrirDialogo("");
el("qa-ia-salvar").onclick = () => {
  const v = el("qa-ia-key").value;
  if (!v.trim()) return;
  QAIA.salvarChave(v);
  el("qa-ia-key").value = "";
  el("qa-ia-consent").hidden = true;
  QAIA.perguntar();
};
el("qa-ia-key").addEventListener("keydown", (ev) => {
  if (ev.key === "Enter" && el("qa-ia-key").value.trim()) el("qa-ia-salvar").click();
});
el("qa-ia-remover").onclick = () => {
  QAIA.removerChave();
  QAIA.abrirDialogo("Chave removida deste aparelho.");
};
el("qa-ia-cancel").onclick = () => {
  el("qa-ia-consent").hidden = true;
};

window.QAIA = QAIA; // exposto para testes e para o qa.js (reset a cada busca)
