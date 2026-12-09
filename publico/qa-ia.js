"use strict";

/* Fase 3 do D15 (sobre o motor D16): IA local OPT-IN, experimental.
   - DESLIGADA por padrão: nada baixa, nada roda sem consentimento explícito;
   - o modelo (Qwen3-0.6B, Apache-2.0, via transformers.js) roda NO APARELHO;
     nenhuma pergunta, trecho ou resposta sai do navegador;
   - recebe SOMENTE o pacote de evidências montado pelo motor (QA.ultimoPacote);
   - instrução fechada: responder só com os blocos, citar [[p.N]] como aparecem
     e declarar LACUNA quando os blocos não responderem;
   - saída validada deterministicamente: citação fora do pacote é marcada como
     não verificada; resposta sem citação é marcada como indevida;
   - disclaimer permanente: a fonte citada prevalece. */

const QAIA = {
  consent: false,
  pronto: null,
  gerando: false,
};

QAIA.CDN = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.7.5";
QAIA.MODELO = "onnx-community/Qwen3-0.6B-ONNX";
QAIA.MAX_BLOCOS = 9;
QAIA.MAX_TRECHO = 400;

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
  const blocos = QAIA.blocosDe(QA.ultimoPacote || {});
  if (!blocos.length) return null;
  const corpo = blocos.join("\n");
  const mapaPaginas = {};
  const permitidas = new Set();
  for (const m of corpo.matchAll(/\[\[p\.(\d+)\]\]/g)) permitidas.add(Number(m[1]));
  for (const b of blocos) {
    const slugM = b.match(/^\[[^\]]*\]\s/);
    const paginaM = [...b.matchAll(/\[\[p\.(\d+)\]\]/g)];
    if (!slugM) continue;
    let slug = null;
    const tagTrecho = b.match(/^\[([^\]]+)\s+\[\[p\.\d+\]\]\]/);
    if (tagTrecho) {
      const titulo = tagTrecho[1].toLowerCase();
      const hit = Object.entries(QA.pack.documentos || {}).find(([s, d]) => (d.titulo || s).toLowerCase() === titulo || s.toLowerCase() === titulo);
      slug = hit ? hit[0] : null;
    }
    if (!slug) {
      const hit2 = Object.keys(QA.pack.documentos || {}).find((s) => b.includes(s));
      slug = hit2 || null;
    }
    if (slug) paginaM.forEach((m) => { if (!mapaPaginas[m[1]]) mapaPaginas[m[1]] = slug; });
  }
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
    .replace(/<\|?(im_start|im_end|endoftext)\|?>/g, "")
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

/* ---------- carregamento do modelo (opt-in, com progresso) ---------- */

QAIA.progresso = function (txt) {
  const s = el("qa-ia-status");
  s.hidden = false;
  s.textContent = txt;
};

QAIA.carregar = function () {
  if (QAIA.pronto) return QAIA.pronto;
  QAIA.pronto = (async () => {
    let mod;
    try {
      mod = await import(/* webpackIgnore: true */ QAIA.CDN);
    } catch (e) {
      throw new Error("não foi possível carregar a biblioteca de IA (CDN) — verifique a conexão");
    }
    const tentativas = [["webgpu", "q4f16"], ["wasm", "q4"], ["wasm", "q4f16"]];
    let ultimoErro = null;
    for (const [device, dtype] of tentativas) {
      try {
        const gen = await mod.pipeline("text-generation", QAIA.MODELO, {
          device,
          dtype,
          progress_callback: (p) => {
            if (p && p.status === "progress" && p.progress != null && p.file) {
              QAIA.progresso(`baixando modelo — ${String(p.file).split("/").pop()} ${Math.round(p.progress)}% (uma única vez; fica em cache)`);
            }
          },
        });
        return { gen, mod };
      } catch (e) {
        ultimoErro = e;
      }
    }
    throw ultimoErro || new Error("este aparelho não suporta a IA local");
  })().catch((e) => {
    QAIA.pronto = null; // permite tentar de novo depois
    throw e;
  });
  return QAIA.pronto;
};

/* ---------- pergunta → resposta com guarda em cada passo ---------- */

QAIA.perguntar = async function () {
  if (QAIA.gerando) return;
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
  QAIA.progresso("preparando modelo… (pode levar minutos em aparelhos simples)");
  const saida = el("qa-ia-resposta");
  try {
    const { gen, mod } = await QAIA.carregar();
    QAIA.progresso("gerando resposta…");
    saida.hidden = false;
    saida.innerHTML = `<p class="qa-ia-aviso">IA local pode errar; a fonte citada prevalece. Roda no seu aparelho — nada é enviado a servidores. Validação: citações fora do pacote são marcadas.</p><div class="qa-ia-texto"></div><div class="qa-ia-avisos"></div>`;
    const alvo = saida.querySelector(".qa-ia-texto");
    const alvoAvisos = saida.querySelector(".qa-ia-avisos");
    let acumulado = "";
    const streamer = new mod.TextStreamer(gen.tokenizer, {
      skip_prompt: true,
      skip_special_tokens: true,
      callback_function: (txt) => {
        acumulado += txt;
        alvo.textContent = acumulado;
      },
    });
    const res = await gen(
      [
        { role: "system", content: prompt.sistema },
        { role: "user", content: prompt.usuario },
      ],
      { max_new_tokens: 220, do_sample: false, streamer }
    );
    let texto = "";
    try {
      const ultima = res[0].generated_text;
      texto = typeof ultima === "string" ? ultima : (ultima[ultima.length - 1] && ultima[ultima.length - 1].content) || "";
    } catch (e) {
      texto = acumulado;
    }
    texto = QAIA.limpar(texto) || QAIA.limpar(acumulado);
    if (!texto) throw new Error("resposta vazia do modelo");
    alvo.innerHTML = QAIA.renderTexto(texto, prompt);
    const avisos = QAIA.validar(texto, prompt.permitidas);
    alvoAvisos.innerHTML = avisos.map((a) => `<p class="qa-ia-aviso">Atenção: ${esc(a)}.</p>`).join("");
    QAIA.progresso("");
  } catch (e) {
    QAIA.progresso(`Falha na IA local: ${e.message || e} — a busca com citação continua disponível acima.`);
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

/* ---------- fiação da interface ---------- */

el("qa-ia-btn").onclick = () => {
  if (!QAIA.consent) {
    el("qa-ia-consent").hidden = false;
    return;
  }
  QAIA.perguntar();
};
el("qa-ia-ok").onclick = () => {
  QAIA.consent = true;
  try { localStorage.setItem("pnmsr-ia-consent", "1"); } catch (e) { /* modo privado */ }
  el("qa-ia-consent").hidden = true;
  QAIA.perguntar();
};
el("qa-ia-cancel").onclick = () => {
  el("qa-ia-consent").hidden = true;
};

try { QAIA.consent = localStorage.getItem("pnmsr-ia-consent") === "1"; } catch (e) { QAIA.consent = false; }

window.QAIA = QAIA; // exposto para testes e para o qa.js (reset a cada busca)
