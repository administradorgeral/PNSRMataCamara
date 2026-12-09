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
     enviados à API do Google; não há servidor nosso no caminho. */

const QAIA = {
  MODELO: "gemini-3.6-flash",
  API: "https://generativelanguage.googleapis.com/v1beta/models",
  CHAVE_STORAGE: "pnmsr-gemini-key",
  MAX_BLOCOS: 9,
  MAX_TRECHO: 400,
  gerando: false,
};

QAIA.chaveDe = function () {
  try {
    return (localStorage.getItem(QAIA.CHAVE_STORAGE) || "").trim();
  } catch (e) {
    return "";
  }
};

QAIA.salvarChave = function (valor) {
  try {
    localStorage.setItem(QAIA.CHAVE_STORAGE, String(valor || "").trim());
  } catch (e) { /* modo privado: funciona só nesta sessão */ }
};

QAIA.removerChave = function () {
  try { localStorage.removeItem(QAIA.CHAVE_STORAGE); } catch (e) { /* nada a fazer */ }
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
  return String(t)
    .replace(/<think>[\s\S]*?<\/think>/gi, "")
    .replace(/<think>[\s\S]*/i, "")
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
  const resp = await fetch(`${QAIA.API}/${QAIA.MODELO}:generateContent`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "x-goog-api-key": chave },
    body: JSON.stringify({
      systemInstruction: { parts: [{ text: prompt.sistema }] },
      contents: [{ role: "user", parts: [{ text: prompt.usuario }] }],
      generationConfig: { temperature: 0, maxOutputTokens: 2048 },
    }),
  });
  if (!resp.ok) {
    let msg = `erro ${resp.status} da API`;
    try {
      const err = await resp.json();
      if (err.error && err.error.message) msg = err.error.message;
    } catch (e) { /* corpo não-JSON */ }
    if (resp.status === 400 || resp.status === 401 || resp.status === 403) {
      throw new Error(`chave recusada (${resp.status}) — confira a chave no AI Studio. Detalhe: ${msg}`);
    }
    if (resp.status === 429) {
      throw new Error(`cota gratuita da API atingida (429) — aguarde um instante e tente de novo. Detalhe: ${msg}`);
    }
    throw new Error(msg);
  }
  const data = await resp.json();
  if (data.promptFeedback && data.promptFeedback.blockReason) {
    throw new Error(`pedido bloqueado pela API (${data.promptFeedback.blockReason})`);
  }
  const cand = data.candidates && data.candidates[0];
  if (!cand || !cand.content || !Array.isArray(cand.content.parts)) {
    throw new Error("resposta sem conteúdo (candidates vazio)");
  }
  // partes de raciocínio (thought) não são resposta; junta só o texto final
  const texto = cand.content.parts.filter((p) => !p.thought).map((p) => p.text || "").join("");
  if (cand.finishReason && cand.finishReason !== "STOP" && !texto) {
    throw new Error(`geração interrompida (${cand.finishReason})`);
  }
  return texto;
};

/* ---------- pergunta → resposta com guarda em cada passo ---------- */

QAIA.perguntar = async function () {
  if (QAIA.gerando) return;
  const chave = QAIA.chaveDe();
  if (!chave) {
    el("qa-ia-consent").hidden = false;
    el("qa-ia-key").focus();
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
  QAIA.progresso(`consultando ${QAIA.MODELO}…`);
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
    QAIA.progresso(`Falha na IA: ${e.message || e} — a busca com citação continua disponível acima.`);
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

el("qa-ia-btn").onclick = () => QAIA.perguntar();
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
  el("qa-ia-consent").hidden = false;
};
el("qa-ia-cancel").onclick = () => {
  el("qa-ia-consent").hidden = true;
};

window.QAIA = QAIA; // exposto para testes e para o qa.js (reset a cada busca)
