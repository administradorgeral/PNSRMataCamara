"use strict";

(() => {
  const SVG_NS = "http://www.w3.org/2000/svg";
  const reduzirMovimento = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function el(tag, attrs, text) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const [k, v] of Object.entries(attrs)) {
        node.setAttribute(k, String(v));
      }
    }
    if (text !== undefined) node.textContent = text;
    return node;
  }

  /* --------------------------------------------------------------------------
   * Módulo 1 · Simulador conceitual: Efeito ilha vs. matriz paisagística
   * ------------------------------------------------------------------------ */
  const figPaisagem = document.getElementById("esquema-paisagem");
  if (figPaisagem) {
    const NOS = {
      pnmsr: {
        titulo: "Núcleo PNMSR · Mata da Câmara (120,05 ha · maciço de 2.249,65 ha)",
        ciencia:
          "Unidade de proteção integral cujo relatório técnico alerta para o risco de isolamento como ilha ecológica e perda de fluxo gênico (relatório técnico, pp. 102, 139 e 157). O anel uniforme de 500 m deixa de fora 134,18 ha de mata contínua imediata e corta o contato com o maciço florestal que liga o parque às serras regionais. Distingue-se registro de campo (Brachycephalus ephippium, p. 127) de citações bibliográficas de felinos (Santos et al., 2020, p. 142).",
        lei:
          "Lei nº 9.985/2000 (SNUC, arts. 2º, XVIII, 11, 25, 27 e 28): a zona de amortecimento é obrigatória para parque e suas normas vinculam o entorno no plano de manejo. Sob a Lei nº 15.190/2025 (arts. 43–44) e a Resolução CETESB nº 017/2026/P, a oitiva do gestor restringe-se à faixa formalizada."
      },
      saboo: {
        titulo: "Morro do Saboó · Trampolins intermunicipais (ZPPB 542,62 ha · AEIA 2 · via Araçariguama)",
        ciencia:
          "Embora o cume fique a 7,33 km do parque sem polígono contínuo de 0 m dentro de 1 km do topo, o maciço florestal do Saboó (2.269,11 ha no INV SP 2020) articula-se à Mata da Câmara por 4 trampolins ecológicos (1.092 ha → 96 ha → 143 ha) com gargalo mínimo de 16,8 m entre copas (15,6 m no PDA 2019). Evidência regional decisiva: o 1º salto cruza a divisa norte de São Roque e os saltos de 95,96 ha e 143,17 ha ficam integralmente em Araçariguama, provando que a fauna e a mata operam em escala supramunicipal.",
        lei:
          "LC 103/2020 (PDA, arts. 11–13) integra Morro do Saboó e Mata da Câmara na mesma Zona Prioritária de Proteção à Biodiversidade (ZPPB: 3.098,57 ha totais). Somam-se a AEIA 2 (LC 39/2006, arts. 69 e 71), o art. 225, § 4º, da Constituição Federal e o art. 26 do SNUC (mosaico e conectividade supramunicipal)."
      },
      noroeste: {
        titulo: "Vetor Noroeste · APTA Regional / CAVE, ZPPB e estreitamentos A–E",
        ciencia:
          "Apresenta 43,03 ha ligados no desenho original e 40,09 ha dentro da subzona de biodiversidade do PDA 2019 (que avança 51,15 ha além de 500 m). Nos 33 testes de deslocamento, o trajeto comum cai para 0,24 ha porque a ligação depende de gargalos estreitos (janelas A e B externas, C–E internas). A perda de qualquer desses gargalos rompe o eixo de saída rumo ao Morro do Saboó; ao redor do endereço da APTA (250 m), há 1,44 ha de mata ligada (44 ha informados pela unidade).",
        lei:
          "Art. 279, I e IV, da Lei Orgânica de São Roque (com Emenda 51/2025) protege a Mata da Câmara, adjacências até as estradas e a Estação Experimental do Cambará (APTA). LC 103/2020, arts. 11–13 (Subzona Mata da Câmara) e art. 272 da Constituição Paulista (patrimônio de instituto de pesquisa)."
      },
      sudoeste: {
        titulo: "Vetor Sudoeste · Maior resistência contínua (38,63 ha comuns · 1,97 km de drenagem)",
        ciencia:
          "Concentra 59,51 ha no desenho original e 38,63 ha com caminho comum permanente mesmo sob deslocamentos de 5 e 10 m em todas as direções. É o setor onde a vegetação contínua mais se aproxima de vias rurais (Estrada Carmem Ribeiro Salvetti com 2,21 ha e Estrada do Engenho com 1,87 ha; 2,41 ha distintos a 25 m), exigindo prevenir efeito de barreira viária, atropelamento e fragmentação de micro-habitats descrita por Becker et al. (2007).",
        lei:
          "LC 39/2006 (arts. 5º, XII, e 6º, II — função de transição das chácaras e patrimônio paisagístico) e LC 40/2006 (arts. 66, III, e 88–91): a classe cartográfica de Desenvolvimento/Interesse Turístico predomina no setor (107,07 ha no total ligado), vinculando parcelamentos a reservas permanentes não edificadas e 10% de áreas verdes."
      },
      sudeste: {
        titulo: "Vetor Sudeste · Efeito drenagem (+37,54 ha em 15 m) e transição para serras",
        ciencia:
          "Combina 26,55 ha de caminho comum robusto nos 33 testes (14,31 ha além de 1 km no original) com 37,54 ha adicionais conectados se a faixa ciliar de 15 m ao longo das drenagens mantiver continuidade funcional — totalizando 68,74 ha no setor e 171,72 ha no conjunto. Fragmentos de mata ligada a riachos sustentam anfíbios de larva aquática (p. ex. Crossodactylus caramaschii e Aplastodiscus leucopygius) e ligam o setor ao Alto da Serra e São João Novo.",
        lei:
          "LC 40/2006, art. 91: empreendimentos na ZUE-Interesse Turístico (37,39 dos 37,54 ha coincidem com a classe cartográfica de turismo) destinam áreas verdes públicas na AEIA 4 (Mata da Câmara) ou nas AEIAs Morro do Cruzeiro e Monjolinho. Somam-se Código Florestal (arts. 4º e 14 — APP e Reserva Legal em corredor), LC 39/2006 (arts. 73 e 78 — AEIA 9) e Lei 11.428/2006 (art. 11)."
      },
      altoserra: {
        titulo: "Alto da Serra & APA Itupararanga · Manancial regional em 8 municípios (ZPPB 1.926,10 ha)",
        ciencia:
          "Maior subzona da ZPPB (1.926,10 ha), cujo maciço florestal (5.396,32 ha no INV SP 2020) cruza a divisa sul/sudeste de São Roque para Ibiúna, Cotia e Vargem Grande Paulista dentro da APA Itupararanga (a 4,78 km do parque). A represa abastece 32% de São Roque, 74% de Sorocaba, 92% de Votorantim e 100% de Ibiúna. Liga-se à Mata da Câmara por 3 trampolins (gargalo de 37,1 m no INV SP 2020; 15,5 m na base municipal PDA 2019).",
        lei:
          "Lei Estadual nº 10.100/1998 e nº 11.579/2003 (APA Itupararanga — 8 municípios e Deliberação CONSEMA 16/2010), LC 39/2006 (art. 69, I — AEIA 1 Alto da Serra) e LC 103/2020 (ZPPB). O parque integra a UGRHI 10 (Sorocaba e Médio Tietê), sem inserção na APRM Alto Cotia (Lei Est. 16.568/2017)."
      },
      sjn: {
        titulo: "Serras de São João Novo · Conectividade leste (ZPPB 366,32 ha · gargalo 8,4 m)",
        ciencia:
          "Na vegetação arbórea municipal (Anexo 5.3.2.1-1 do PDA 2019, não coberta pelo recorte entorno do Inventário SP 2020 a leste), o maciço de São João Novo (1.789,81 ha) liga-se ao conjunto da Mata da Câmara em 6 saltos com gargalo máximo de apenas 8,4 m entre fragmentos >= 5 ha — aproximando o corredor leste da fronteira com a RMSP (Itapevi e Vargem Grande Paulista).",
        lei:
          "LC 103/2020 (arts. 11–13 — Subzona ZPPB São João Novo) e Lei nº 11.428/2006 (art. 11 — vedação de supressão em vegetação média/avançada de Mata Atlântica quando essencial para formação de corredores e entorno de UCs)."
      },
      regional: {
        titulo: "Contexto Regional · 7 limítrofes, RMS ↔ RMSP, APA Itupararanga e RBCV (UNESCO)",
        ciencia:
          "São Roque (307,01 km²) não opera como ilha municipal: no Inventário Florestal SP 2020 (19.658,59 ha no entorno), 21 grandes maciços que cruzam a divisa municipal respondem por 11.199,59 ha (57,0% da cobertura). A rota ao Morro do Saboó cruza para Araçariguama; o Alto da Serra segue por Ibiúna, Cotia e Vargem Grande Paulista (APA Itupararanga, 8 municípios). O município faz a dobradiça entre a RMS e a RMSP (divisor UGRHI 10 / UGRHI 06) e integra a Reserva da Biosfera do Cinturão Verde de São Paulo (RBCV/UNESCO, relatório técnico, p. 11).",
        lei:
          "CF/1988, art. 225, § 1º, III e § 4º (Mata Atlântica como patrimônio nacional indivisível por limite municipal); Lei nº 9.985/2000 (SNUC, arts. 25, 26 e 41 — ZA, mosaicos de UCs e Reservas da Biosfera); Lei nº 11.428/2006 (art. 11) e STF ADPF 747; Lei nº 13.089/2015 (Estatuto da Metrópole) e LC Estadual nº 1.241/2014 (RMS); Lei Estadual nº 11.579/2003 (APA) e Decreto Estadual nº 47.094/2002 (RBCV)."
      },
      urbano: {
        titulo: "Anel rígido de 3 km × Malha Urbana Consolidada (4.721,43 ha na LC 40/2006)",
        ciencia:
          "Todo o anel de 3 km cabe em São Roque (divisa municipal a 3,70 km), mas entre 1,5 km e 3 km acrescenta 3.036,78 ha de território sem acrescentar 1 hectare sequer de vegetação contínua de 0 m até o parque (saturação em 134,18 ha a 1,5 km). Dentro dos 3 km, o círculo uniforme abrange 1.297,41 ha de zonas urbanas consolidadas (ZDB 543,53 ha, ZDM 531,87 ha, ZCU 142,75 ha e ZC 79,26 ha), onde a função de corredor contínuo já está interrompida por malha urbana.",
        lei:
          "A regra decenal de 3 km das Resoluções CONAMA nº 428/2010 e nº 473/2015 expirou em 2020; a CONAMA nº 508/2025 manteve apenas ciência até 2 km sem EIA/RIMA fora de áreas urbanas consolidadas (STF AP 618). O art. 49, parágrafo único, do SNUC veda transformar ZA formal em zona urbana: por isso, uma ZA assimétrica por vetores com subzoneamento gradual evita conflito regulatório sobre bairros urbanos já consolidados."
      }
    };

    const CENARIOS = {
      anel500: {
        resumo: "Cenário A (500 m): corta 134,18 ha de mata ligada contínua e interrompe a saída para os trampolins serranos.",
        noPadrao: "pnmsr"
      },
      assimetrica: {
        resumo: "Cenário B (recomendado): estende a proteção pelos vetores SO, SE (+drenagens) e NO, articulando ZA, ZPPB, AEIAs e ZUE-IT.",
        noPadrao: "saboo"
      },
      anel3km: {
        resumo: "Cenário C (3 km uniforme): varre 1.297,41 ha urbanos consolidados sem ganho adicional de mata contínua após 1,5 km.",
        noPadrao: "urbano"
      }
    };

    const btnsCenario = [...figPaisagem.querySelectorAll("button[data-cenario]")];
    const btnsNo = [...figPaisagem.querySelectorAll("button[data-no]")];
    const svgNos = [...figPaisagem.querySelectorAll(".ep-no[data-no]")];
    const btnFluxo = figPaisagem.querySelector("#ep-toggle-fluxo");
    const svg = figPaisagem.querySelector("#ep-svg");
    const cortes = figPaisagem.querySelector("#ep-cortes");
    const rotas = figPaisagem.querySelectorAll(".ep-fluxo");
    const anel3km = figPaisagem.querySelector("#ep-anel-3km");
    const anel500 = figPaisagem.querySelector("#ep-anel-500");
    const camadaUrbana = figPaisagem.querySelector("#ep-camada-urbana");
    const zppb = figPaisagem.querySelector("#ep-zppb-no");

    let fluxoAtivo = !reduzirMovimento;

    function aplicarFluxo() {
      figPaisagem.classList.toggle("ep-animando", fluxoAtivo);
      if (btnFluxo) {
        btnFluxo.setAttribute("aria-pressed", String(fluxoAtivo));
        btnFluxo.textContent = fluxoAtivo ? "Pausar dispersão" : "Animar dispersão";
      }
    }

    function selecionarNo(chave) {
      const info = NOS[chave] || NOS.pnmsr;
      figPaisagem.querySelector("#ep-titulo-no").textContent = info.titulo;
      figPaisagem.querySelector("#ep-ciencia").textContent = info.ciencia;
      figPaisagem.querySelector("#ep-lei").textContent = info.lei;
      btnsNo.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.no === chave)));
      svgNos.forEach((g) => g.classList.toggle("ep-ativo", g.dataset.no === chave));
    }

    function aplicarCenario(cenario) {
      const cfg = CENARIOS[cenario] || CENARIOS.assimetrica;
      btnsCenario.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.cenario === cenario)));
      figPaisagem.querySelector("#ep-resumo-cenario").textContent = cfg.resumo;
      figPaisagem.dataset.cenario = cenario;

      if (cenario === "anel500") {
        cortes.setAttribute("opacity", "1");
        anel500.setAttribute("stroke", "#a8391f");
        anel500.setAttribute("stroke-width", "3.2");
        anel3km.setAttribute("opacity", "0.28");
        camadaUrbana.setAttribute("opacity", "0.22");
        zppb.setAttribute("opacity", "0.38");
        rotas.forEach((r) => {
          r.setAttribute("stroke", "#9c400d");
          r.setAttribute("opacity", "0.35");
          r.setAttribute("marker-end", "url(#ep-seta-alerta)");
        });
      } else if (cenario === "anel3km") {
        cortes.setAttribute("opacity", "0");
        anel500.setAttribute("stroke", "#9c400d");
        anel500.setAttribute("stroke-width", "1.6");
        anel3km.setAttribute("opacity", "1");
        anel3km.setAttribute("stroke", "#a8391f");
        anel3km.setAttribute("stroke-width", "3");
        camadaUrbana.setAttribute("opacity", "0.95");
        zppb.setAttribute("opacity", "0.65");
        rotas.forEach((r) => {
          r.setAttribute("stroke", "#176146");
          r.setAttribute("opacity", "0.85");
          r.setAttribute("marker-end", "url(#ep-seta)");
        });
      } else {
        cortes.setAttribute("opacity", "0");
        anel500.setAttribute("stroke", "#9c400d");
        anel500.setAttribute("stroke-width", "2.2");
        anel3km.setAttribute("opacity", "0.5");
        anel3km.setAttribute("stroke", "#8a5a18");
        anel3km.setAttribute("stroke-width", "1.6");
        camadaUrbana.setAttribute("opacity", "0.28");
        zppb.setAttribute("opacity", "1");
        rotas.forEach((r) => {
          r.setAttribute("stroke", "#176146");
          r.setAttribute("opacity", "1");
          r.setAttribute("marker-end", "url(#ep-seta)");
        });
      }
      selecionarNo(cfg.noPadrao);
    }

    btnsCenario.forEach((b) => b.addEventListener("click", () => aplicarCenario(b.dataset.cenario)));
    btnsNo.forEach((b) => b.addEventListener("click", () => selecionarNo(b.dataset.no)));
    svgNos.forEach((g) => {
      g.addEventListener("click", () => selecionarNo(g.dataset.no));
      g.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          selecionarNo(g.dataset.no);
        }
      });
    });
    if (btnFluxo) {
      btnFluxo.addEventListener("click", () => {
        fluxoAtivo = !fluxoAtivo;
        aplicarFluxo();
      });
    }
    if (svg) aplicarFluxo();
    aplicarCenario("assimetrica");
  }

  /* --------------------------------------------------------------------------
   * Módulo 2 · Gráfico analítico: Curva 500m->3km, Setores & Zonas LC 40/2006
   * ------------------------------------------------------------------------ */
  const figGrafico = document.getElementById("grafico-setores");
  if (figGrafico) {
    const svg = figGrafico.querySelector("#gs-svg");
    const tituloDet = figGrafico.querySelector("#gs-detalhe-titulo");
    const textoDet = figGrafico.querySelector("#gs-detalhe-texto");
    const resumo = figGrafico.querySelector("#gs-resumo-visao");
    const btnsVisao = [...figGrafico.querySelectorAll("button[data-visao]")];

    const CURVA = [
      { label: "500 m", mata: 0.0, faixa: 0.0, dren: "0,00 km", nota: "Marco inicial da proposta no relatório técnico (p. 236). A faixa até 500 m tem 430,32 ha externos; a contagem cumulativa além dos 500 m parte de zero." },
      { label: "750 m", mata: 55.28, faixa: 257.5, dren: "1,59 km", nota: "Primeiros 257,50 ha adicionais capturam 55,28 ha de mata contínua (41,2% de todo o conjunto ligado além dos 500 m) e 1,59 km de drenagens." },
      { label: "1,0 km", mata: 101.31, faixa: 551.53, dren: "4,11 km", nota: "551,53 ha adicionais capturam 101,31 ha contínuos dentro do recorte (ou 104,62 ha quando se incluem 3,31 ha que saem e retornam a sudoeste)." },
      { label: "1,25 km", mata: 123.79, faixa: 883.64, dren: "4,67 km", nota: "Atinge 100% da rede de drenagem conectada nas duas bases (4,67 km) e 92,3% da mata ligada contínua." },
      { label: "1,5 km", mata: 134.18, faixa: 1254.33, dren: "4,67 km", nota: "PONTO DE SATURAÇÃO DE 0 m: captura integralmente os 134,18 ha de mata contínua imediata (104,62 ha até 1 km + 29,56 ha além de 1 km). Base técnica sólida para os vetores contínuos sem invadir a malha urbana central." },
      { label: "2,0 km", mata: 134.18, faixa: 2111.08, dren: "4,67 km", nota: "Acrescenta +856,75 ha de faixa uniforme sem acrescentar mata contínua de 0 m (+0,00 ha). Referência da Resolução CONAMA nº 508/2025 para ciência não vinculante fora de áreas urbanas consolidadas (sem EIA/RIMA)." },
      { label: "3,0 km", mata: 134.18, faixa: 4291.11, dren: "4,67 km", nota: "Acrescenta +3.036,78 ha em relação a 1,5 km com ganho zero (+0,00 ha) de mata contínua de 0 m, enquanto recobre 1.297,41 ha de zonas urbanas consolidadas (ZDB/ZDM/ZCU/ZC). Regra decenal da CONAMA 428/2010 expirou em 2020 (STF AP 618)." }
    ];

    const SETORES = [
      { nome: "Sudoeste", orig: 59.51, fixo: 38.63, dren15: 0.0, totalDren: 59.51, nota: "Maior robustez espacial: 38,63 ha mantêm caminho comum idêntico nos 33 alinhamentos e 1,97 km de drenagem conectada. Predomina classe ZUE-Desenvolvimento Turístico (LC 40/2006, arts. 88–91) junto às estradas Salvetti e do Engenho." },
      { nome: "Sudeste", orig: 31.19, fixo: 26.55, dren15: 37.54, totalDren: 68.74, nota: "Com 15 m nas drenagens, a mata comum alcançada salta de 31,19 para 68,74 ha (+37,54 ha, dos quais 37,39 ha em ZUE-Turístico). Faz interface direta com a rota de trampolins para Alto da Serra (37,1 m) e São João Novo (8,4 m)." },
      { nome: "Noroeste", orig: 43.03, fixo: 0.24, dren15: 0.0, totalDren: 43.03, nota: "43,03 ha no original e 37,33 ha com mesma área nos 33 testes, mas só 0,24 ha pelo mesmo traçado — indicando gargalos sensíveis (A–E). Concentra 40,09 ha da Subzona ZPPB (LC 103/2020) e eixo rumo à APTA e ao Morro do Saboó (16,8 m)." },
      { nome: "Nordeste", orig: 0.45, fixo: 0.0, dren15: 0.0, totalDren: 0.45, nota: "0,45 ha contínuos de 0 m no original e 0,00 ha nos deslocamentos extremos. Não significa irrelevância ecológica: o setor contém fragmentos isolados e integra a rota leste de trampolins de São João Novo (8,4 m na base municipal PDA)." }
    ];

    const ZONAS = [
      { sigla: "ZUE-DT", nome: "ZUE Desenvolvimento Turístico", ha: 2822.33, tipo: "transicao", nota: "59,8% do anel de 3 km. LC 40/2006, arts. 88–91: baixa densidade, reservas paisagísticas permanentes não edificadas e 10% de áreas verdes fora da gleba destináveis à AEIA Mata da Câmara, Morro do Cruzeiro e Monjolinho." },
      { sigla: "ZDB", nome: "Zona Densidade Baixa (urbana)", ha: 543.53, tipo: "urbana", nota: "11,5% do anel de 3 km. Área urbana já consolidada na LC 40/2006: incluí-la em anel rígido de 3 km trava o art. 49, parágrafo único, do SNUC sem proteção ambiental proporcional." },
      { sigla: "ZDM", nome: "Zona Densidade Média (urbana)", ha: 531.87, tipo: "urbana", nota: "11,3% do anel de 3 km. Mancha urbana consolidada (inclui eixos do centro e bairros contínuos), evidenciando por que o desenho assimétrico por vetores é juridicamente superior ao raio circular de 3 km." },
      { sigla: "ZR", nome: "Zona Rural (LC 40/2006)", ha: 338.73, tipo: "rural", nota: "7,2% do anel de 3 km. Área rural com aplicação do Código Florestal (arts. 4º e 14 — APP e Reserva Legal prioritária para corredores) e AEIA 9 (LC 39/2006, art. 78)." },
      { sigla: "ZP", nome: "Zona de Preservação (LC 40/2006)", ha: 166.83, tipo: "protecao", nota: "3,5% do anel de 3 km. Inclui a própria Mata da Câmara / núcleo de proteção ambiental (AEIA 4)." },
      { sigla: "ZCU", nome: "Corredor Urbano (urbana)", ha: 142.75, tipo: "urbana", nota: "3,0% do anel de 3 km. Eixos viários urbanos consolidados da LC 40/2006." },
      { sigla: "ZC", nome: "Zona Central (urbana)", ha: 79.26, tipo: "urbana", nota: "1,7% do anel de 3 km. Centro histórico de São Roque (inclui entorno da Brasital / AEIA 10)." },
      { sigla: "ZDA", nome: "Zona Densidade Alta (urbana)", ha: 50.06, tipo: "urbana", nota: "1,1% do anel de 3 km. Parcela urbana adensada; reforça a inviabilidade de aplicar raio rígido indiscriminado sobre a cidade consolidada." },
      { sigla: "ZI", nome: "Zona Industrial", ha: 46.00, tipo: "urbana", nota: "1,0% do anel de 3 km. Sujeita a licenciamento CETESB (Res. 017/2026/P) condicionando atendimento ao zoneamento e às restrições da ZA formal." }
    ];

    function atualizarDetalhe(titulo, texto) {
      tituloDet.textContent = titulo;
      textoDet.textContent = texto;
    }

    function limparSvg() {
      while (svg.firstChild) svg.removeChild(svg.firstChild);
    }

    function desenharCurva() {
      limparSvg();
      svg.setAttribute("viewBox", "0 0 820 350");
      resumo.textContent = "Saturação plena da conexão contínua de 0 m em 1,5 km (134,18 ha); +3.036,78 ha até 3 km têm ganho zero de mata ligada contínua.";
      svg.appendChild(el("rect", { width: 820, height: 350, fill: "#faf9f3", rx: 6 }));

      const padL = 68, padR = 76, padT = 44, padB = 56;
      const w = 820 - padL - padR, h = 350 - padT - padB;
      const maxMata = 160, maxFaixa = 4800;

      // Grid & axes
      for (let i = 0; i <= 4; i++) {
        const y = padT + (h * i) / 4;
        const valM = Math.round(maxMata * (1 - i / 4));
        const valF = Math.round(maxFaixa * (1 - i / 4));
        svg.appendChild(el("line", { x1: padL, y1: y, x2: padL + w, y2: y, stroke: "#e2e6da", "stroke-width": 1 }));
        svg.appendChild(el("text", { x: padL - 10, y: y + 4, "text-anchor": "end", "font-size": 11, fill: "#1d5d44", "font-weight": 600 }, `${valM} ha`));
        svg.appendChild(el("text", { x: padL + w + 10, y: y + 4, "text-anchor": "start", "font-size": 11, fill: "#825517" }, `${valF.toLocaleString("pt-BR")} ha`));
      }
      svg.appendChild(el("text", { x: padL, y: 24, "font-size": 11.5, "font-weight": 700, fill: "#1d5d44" }, "Barra verde: Mata ligada além de 500 m (ha)"));
      svg.appendChild(el("text", { x: padL + w, y: 24, "text-anchor": "end", "font-size": 11.5, "font-weight": 700, fill: "#825517" }, "Linha âmbar: Área da faixa adicional (ha)"));

      // Plateau marker >= 1.5 km
      const step = w / CURVA.length;
      const x15 = padL + step * 4;
      svg.appendChild(el("rect", { x: x15 - 4, y: padT, width: w - step * 4 + 4, height: h, fill: "#f0e4c8", opacity: 0.35 }));
      svg.appendChild(el("line", { x1: x15, y1: padT, x2: x15, y2: padT + h, stroke: "#9c400d", "stroke-dasharray": "4 3", "stroke-width": 1.5 }));
      svg.appendChild(el("text", { x: x15 + 8, y: padT + 16, "font-size": 11, "font-weight": 700, fill: "#8a3609" }, "Saturação em 1,5 km (134,18 ha) · ganho zero após 1,5 km"));

      const pts = [];
      CURVA.forEach((d, idx) => {
        const cx = padL + step * idx + step / 2;
        const barH = (d.mata / maxMata) * h;
        const by = padT + h - barH;
        const fy = padT + h - (d.faixa / maxFaixa) * h;
        pts.push(`${cx.toFixed(1)},${fy.toFixed(1)}`);

        const grp = el("g", { class: "gs-item", tabindex: 0, role: "button", "aria-label": `${d.label}: ${d.mata.toFixed(2)} ha de mata ligada` });
        grp.appendChild(el("rect", { x: cx - 22, y: padT, width: 44, height: h + 28, fill: "transparent" }));
        grp.appendChild(el("rect", {
          x: cx - 18, y: by, width: 36, height: Math.max(barH, 2), rx: 3,
          fill: idx >= 4 ? "#1d6f50" : "#4b9575", stroke: "#134733", "stroke-width": 1
        }));
        grp.appendChild(el("text", { x: cx, y: by - 6, "text-anchor": "middle", "font-size": 11, "font-weight": 700, fill: "#134733" }, d.mata.toFixed(2).replace(".", ",")));
        grp.appendChild(el("text", { x: cx, y: padT + h + 20, "text-anchor": "middle", "font-size": 11.5, "font-weight": 700, fill: "#283e33" }, d.label));
        grp.appendChild(el("text", { x: cx, y: padT + h + 35, "text-anchor": "middle", "font-size": 10, fill: "#4d6053" }, d.dren));

        const ativar = () => {
          figGrafico.querySelectorAll(".gs-item").forEach((n) => n.classList.remove("gs-ativo"));
          grp.classList.add("gs-ativo");
          atualizarDetalhe(`Recorte até ${d.label} · ${d.mata.toFixed(2).replace(".", ",")} ha ligados / ${d.faixa.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} ha adicionais`, d.nota);
        };
        grp.addEventListener("click", ativar);
        grp.addEventListener("mouseenter", ativar);
        grp.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") { e.preventDefault(); ativar(); }
        });
        svg.appendChild(grp);
      });

      svg.appendChild(el("polyline", { points: pts.join(" "), fill: "none", stroke: "#9c5e14", "stroke-width": 2.6 }));
      pts.forEach((p, idx) => {
        const [px, py] = p.split(",");
        svg.appendChild(el("circle", { cx: px, cy: py, r: 4.5, fill: "#fffefa", stroke: "#9c5e14", "stroke-width": 2, "pointer-events": "none" }));
        if (idx === 4 || idx === 6) {
          svg.appendChild(el("text", {
            x: Number(px) - (idx === 6 ? 8 : 0), y: Number(py) - 10,
            "text-anchor": idx === 6 ? "end" : "middle", "font-size": 10.5, "font-weight": 700, fill: "#825517"
          }, `${CURVA[idx].faixa.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} ha`));
        }
      });

      atualizarDetalhe("Recorte até 1,5 km · 134,18 ha ligados / 1.254,33 ha adicionais", CURVA[4].nota);
    }

    function desenharSetores() {
      limparSvg();
      svg.setAttribute("viewBox", "0 0 820 350");
      resumo.textContent = "Sudoeste e Sudeste concentram 65,18 dos 65,42 ha com caminho comum nos 33 testes; +37,54 ha emergem no Sudeste com 15 m na drenagem.";
      svg.appendChild(el("rect", { width: 820, height: 350, fill: "#faf9f3", rx: 6 }));

      const padL = 110, padR = 46, padT = 48, padB = 42;
      const w = 820 - padL - padR, h = 350 - padT - padB;
      const maxX = 80;

      // Legend
      svg.appendChild(el("rect", { x: padL, y: 15, width: 12, height: 12, rx: 2, fill: "#d9942a" }));
      svg.appendChild(el("text", { x: padL + 18, y: 25, "font-size": 11.5, fill: "#283e33" }, "Ligada no original (ha)"));
      svg.appendChild(el("rect", { x: padL + 185, y: 15, width: 12, height: 12, rx: 2, fill: "#0d523a" }));
      svg.appendChild(el("text", { x: padL + 203, y: 25, "font-size": 11.5, fill: "#283e33" }, "Caminho comum nos 33 alinhamentos (ha)"));
      svg.appendChild(el("rect", { x: padL + 470, y: 15, width: 12, height: 12, rx: 2, fill: "#df6d27" }));
      svg.appendChild(el("text", { x: padL + 488, y: 25, "font-size": 11.5, fill: "#283e33" }, "Ganho por drenagem 15 m (SE)"));

      for (let v = 0; v <= 80; v += 20) {
        const x = padL + (v / maxX) * w;
        svg.appendChild(el("line", { x1: x, y1: padT, x2: x, y2: padT + h, stroke: "#e2e6da", "stroke-width": 1 }));
        svg.appendChild(el("text", { x, y: padT + h + 18, "text-anchor": "middle", "font-size": 11, fill: "#4d6053" }, `${v} ha`));
      }

      const rowH = h / SETORES.length;
      SETORES.forEach((s, idx) => {
        const y0 = padT + idx * rowH + 10;
        const grp = el("g", { class: "gs-item", tabindex: 0, role: "button", "aria-label": `${s.nome}: ${s.orig.toFixed(2)} ha original` });
        grp.appendChild(el("rect", { x: 8, y: y0 - 6, width: 804, height: rowH - 8, fill: "transparent", rx: 4 }));
        grp.appendChild(el("text", { x: padL - 12, y: y0 + 26, "text-anchor": "end", "font-size": 13, "font-weight": 700, fill: "#193a2d" }, s.nome));

        // Barra 1: Original + Drenagem 15m (empilhada)
        const wOrig = (s.orig / maxX) * w;
        const wDren = (s.dren15 / maxX) * w;
        grp.appendChild(el("rect", { x: padL, y: y0 + 2, width: Math.max(wOrig, 2), height: 18, rx: 3, fill: "#d9942a" }));
        if (s.dren15 > 0) {
          grp.appendChild(el("rect", { x: padL + wOrig, y: y0 + 2, width: wDren, height: 18, rx: 3, fill: "#df6d27" }));
        }
        const lblTop = s.dren15 > 0 ? `${s.totalDren.toFixed(2).replace(".", ",")} ha (+${s.dren15.toFixed(2).replace(".", ",")} ha em 15 m)` : `${s.orig.toFixed(2).replace(".", ",")} ha`;
        grp.appendChild(el("text", { x: padL + wOrig + wDren + 8, y: y0 + 15, "font-size": 11, "font-weight": 700, fill: "#6e3d0a" }, lblTop));

        // Barra 2: Consenso 33 alinhamentos
        const wFixo = (s.fixo / maxX) * w;
        grp.appendChild(el("rect", { x: padL, y: y0 + 24, width: Math.max(wFixo, 2), height: 18, rx: 3, fill: "#0d523a" }));
        grp.appendChild(el("text", { x: padL + Math.max(wFixo, 2) + 8, y: y0 + 37, "font-size": 11, "font-weight": 700, fill: "#0d523a" }, `${s.fixo.toFixed(2).replace(".", ",")} ha (comum)`));

        const ativar = () => {
          figGrafico.querySelectorAll(".gs-item").forEach((n) => n.classList.remove("gs-ativo"));
          grp.classList.add("gs-ativo");
          atualizarDetalhe(`Setor ${s.nome} · Original ${s.orig.toFixed(2).replace(".", ",")} ha · Caminho comum ${s.fixo.toFixed(2).replace(".", ",")} ha`, s.nota);
        };
        grp.addEventListener("click", ativar);
        grp.addEventListener("mouseenter", ativar);
        grp.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") { e.preventDefault(); ativar(); }
        });
        svg.appendChild(grp);
      });

      atualizarDetalhe("Setor Sudoeste · Original 59,51 ha · Caminho comum 38,63 ha", SETORES[0].nota);
    }

    function desenharZonas() {
      limparSvg();
      svg.setAttribute("viewBox", "0 0 820 385");
      resumo.textContent = "Anel de 3 km cobre 4.721,43 ha em São Roque: 2.822,33 ha em ZUE-DT e 1.347,47 ha em zonas urbanas consolidadas (ZDB, ZDM, ZCU, ZC, ZDA) e ZI.";
      svg.appendChild(el("rect", { width: 820, height: 385, fill: "#faf9f3", rx: 6 }));

      const padL = 86, padR = 96, padT = 46, padB = 30;
      const w = 820 - padL - padR, h = 385 - padT - padB;
      const maxHa = 3000;
      const cores = { transicao: "#2b7a53", urbana: "#9c400d", rural: "#638c45", protecao: "#0d523a" };

      svg.appendChild(el("rect", { x: padL, y: 14, width: 12, height: 12, rx: 2, fill: cores.transicao }));
      svg.appendChild(el("text", { x: padL + 18, y: 24, "font-size": 11.5, fill: "#283e33" }, "ZUE Desenvolvimento Turístico (art. 91)"));
      svg.appendChild(el("rect", { x: padL + 265, y: 14, width: 12, height: 12, rx: 2, fill: cores.urbana }));
      svg.appendChild(el("text", { x: padL + 283, y: 24, "font-size": 11.5, fill: "#283e33" }, "Zonas urbanas consolidadas / industrial"));
      svg.appendChild(el("rect", { x: padL + 530, y: 14, width: 12, height: 12, rx: 2, fill: cores.rural }));
      svg.appendChild(el("text", { x: padL + 548, y: 24, "font-size": 11.5, fill: "#283e33" }, "Rural / Preservação"));

      for (let v = 0; v <= 3000; v += 750) {
        const x = padL + (v / maxHa) * w;
        svg.appendChild(el("line", { x1: x, y1: padT, x2: x, y2: padT + h, stroke: "#e2e6da", "stroke-width": 1 }));
        svg.appendChild(el("text", { x, y: padT + h + 16, "text-anchor": "middle", "font-size": 10.5, fill: "#4d6053" }, `${v.toLocaleString("pt-BR")} ha`));
      }

      const rowH = h / ZONAS.length;
      ZONAS.forEach((z, idx) => {
        const y0 = padT + idx * rowH + 4;
        const bw = (z.ha / maxHa) * w;
        const grp = el("g", { class: "gs-item", tabindex: 0, role: "button", "aria-label": `${z.sigla}: ${z.ha} ha` });
        grp.appendChild(el("rect", { x: 8, y: y0 - 2, width: 804, height: rowH - 2, fill: "transparent", rx: 3 }));
        grp.appendChild(el("text", { x: padL - 10, y: y0 + 16, "text-anchor": "end", "font-size": 12, "font-weight": 700, fill: "#193a2d" }, z.sigla));
        grp.appendChild(el("rect", { x: padL, y: y0 + 2, width: Math.max(bw, 4), height: rowH - 12, rx: 3, fill: cores[z.tipo] }));
        grp.appendChild(el("text", { x: padL + Math.max(bw, 4) + 8, y: y0 + 16, "font-size": 11, "font-weight": 700, fill: "#283e33" }, `${z.ha.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} ha`));

        const ativar = () => {
          figGrafico.querySelectorAll(".gs-item").forEach((n) => n.classList.remove("gs-ativo"));
          grp.classList.add("gs-ativo");
          atualizarDetalhe(`${z.sigla} · ${z.nome} (${z.ha.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} ha em 3 km)`, z.nota);
        };
        grp.addEventListener("click", ativar);
        grp.addEventListener("mouseenter", ativar);
        grp.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") { e.preventDefault(); ativar(); }
        });
        svg.appendChild(grp);
      });

      atualizarDetalhe(`ZUE-DT · ${ZONAS[0].nome} (${ZONAS[0].ha.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} ha em 3 km)`, ZONAS[0].nota);
    }

    function trocarVisao(visao) {
      btnsVisao.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.visao === visao)));
      if (visao === "setores") desenharSetores();
      else if (visao === "zonas") desenharZonas();
      else desenharCurva();
    }

    btnsVisao.forEach((b) => b.addEventListener("click", () => trocarVisao(b.dataset.visao)));
    trocarVisao("curva");
  }
})();
