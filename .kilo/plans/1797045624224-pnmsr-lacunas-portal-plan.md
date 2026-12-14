# Plano de Ação — PNMSR: Lacunas, Portal e Validação Técnica

**Data:** 2026-12-12  
**Base:** `memoria/estado.json` (fase D20), `registro.md` (57 entradas), `decisoes.md` (D1–D20)  
**Objetivo:** Fechar lacunas críticas (especialmente lac-15), validar portal em produção, garantir integridade do pipeline.

---

## 1. Lacuna Crítica: lac-15 — Critérios do Perímetro da ZA

### Problema
- Relatório adota **500 m** (p.236)
- Oficina propôs **faixa assimétrica até 3 km** em áreas não consolidadas (p.225)
- **Não há comparação por setor** com mesmos dados (conectividade, drenagem, ameaças, usos)
- Faltam: devolutiva da oficina, matriz de fragilidade por trecho, desenho georreferenciado da alternativa, ato municipal com cartografia correspondente

### Ações
| # | Ação | Responsável | Evidência de Conclusão |
|---|------|-------------|------------------------|
| 1.1 | Localizar no processo FEHIDRO 166/2019 (2018-SMT_COB-245): máscaras 165,03/430,32 ha, traçado GT, matriz fragilidade, devolutiva | Pesquisa documental | Arquivos PDF/GeoJSON arquivados em `fontes_externas/` com hash no MANIFESTO |
| 1.2 | Conferir documentos da audiência pública 16/12/2026 (Prefeitura) | Pesquisa documental | Ata/material da audiência arquivado |
| 1.3 | Gerar comparativo técnico por setor (mesma base cartográfica, mesma data, mesma escala):<br>- Fragmentos conectados incluídos/excluídos<br>- Microbacias, nascentes, sentido escoamento<br>- Notas erosão/incêndio/desmatamento por trecho<br>- Ônus conservação × incentivos vizinhos | Análise GIS + `06_ponto.py` + `conferir_area_entorno.py` | Tabela comparativa (markdown) + camada vetorial no portal |
| 1.4 | Atualizar estudo canônico `eixos/analises/juridico-territorial/zona-de-amortecimento-e-revisao-rejeitada.md` com evidências novas | Edição de análise | Frontmatter `elaborado_em` atualizado, achados/lacunas revisados |
| 1.5 | Registrar fechamento da lac-15 em `eixos/lacunas.yaml` com `como_fechada` e evidência | Atualização YAML | `lacunas.yaml` validado por `04_eixos.py` |

---

## 2. Validação Completa do Pipeline Técnico

### Ferramentas a executar (ordem de dependência)
```bash
# 1. Validação fidelidade conversão (28 PDFs → markdown/CSV/PNG)
./.venv/Scripts/python.exe ferramentas/03_validar.py

# 2. Validação eixos (vínculos, normas, entidades, contexto, lacunas, índice)
./.venv/Scripts/python.exe ferramentas/04_eixos.py

# 3. Checagem citações das análises (acervo + externo)
./.venv/Scripts/python.exe ferramentas/08_citacoes.py

# 4. Regenerar pack QA (após qualquer mudança no acervo/eixos)
./.venv/Scripts/python.exe ferramentas/09_qa.py

# 5. Testes portal (estudos + leitor + QA)
./.venv/Scripts/python.exe ferramentas/teste_estudos.py
./.venv/Scripts/python.exe ferramentas/teste_leitor.py
```

### Critérios de Aceite
- `03_validar.py`: 0 erros, 0 avisos, cobertura texto ≥95%/página
- `04_eixos.py`: exit 0, `indice.json` regenerado com entidades/FKs válidas
- `08_citacoes.py`: 28 pares acervo + 7 externas OK
- `09_qa.py`: `pack.json` 0,69 MB, 1.064 chunks, 38 normas, 12 relações, 14 lacunas
- Testes jsdom: 56/56 verdes (regressão 13 + motor 9 + IA 34)

---

## 3. Portal em Produção — UX/UI e Ergonomia

### Estado Atual (D20, commit c8ac915, deploy 48920593691)
- **index.html** — 4 estudos, 32 achados, destaque "Por que 500 m?"
- **mapa.html** — 9 cartas WebP (≤2048px), 4 vetores lazy-load, comparação A/B, painel touch 3-vias
- **Pergunte ao mapa** — BM25 client-side, dossiê por toque, IA Gemini BYOK (opt-in), validação citações
- **4 estudos HTML** gerados via `portal_estudos.py` a partir de `eixos/analises/` + `eixos/portal.yaml`

### Verificações Necessárias
| Item | Método | Critério |
|------|--------|----------|
| Cache-busting `?v=` | Conferir `index.html`, `mapa.html` referências CSS/JS | Versão atual `20261211b/c/d` nas tags |
| Painel fecha (×, scrim, gesto >90px) | Teste manual 320/390/1280px + jsdom | 13/13 regressão passam |
| "Perguntar" aguarda pack carregado | Teste manual + jsdom | Botão desabilitado até `QA.pronto` |
| IA carrega após `qa.js` | Ordem `<script>` em `mapa.html` | `qa-ia.js` por último |
| Acessibilidade (WCAG 2.1 AA) | axe-core / Lighthouse | Sem violações críticas |
| Performance móvel | Lighthouse 3G lento | FCP < 3s, TTI < 5s, CLS < 0.1 |
| Links evidência (`[[p.N]]` → `ver.html`) | Teste amostral 10 citações | 100% abrem página correta |

### Correções Identificadas (do registro)
- **Blob/main duplicado** em links de evidência — corrigir em `qa.js`/`portal_estudos.py`
- **Anéis internos ignorados** na consulta de ponto — `06_ponto.py` precisa `contains` com `GeometryCollection`
- **p.10 retorna aviso** — conferir se página existe no catálogo

---

## 4. Lacunas Restantes (pós lac-15)

| Lacuna | Prioridade | Ação Inicial |
|--------|------------|--------------|
| lac-04 | Alta | Validar reconstruções PDA/RBCV contra mapas oficiais (Fundação Florestal) |
| lac-07 | Alta | Comparativo espacial 500 m (parcialmente coberto pela 1.3) |
| lac-10 | Média | Obter texto integral LC 103/2020 (legislacaodigital) |
| lac-11 | Média | Série climática: tentar BDMEP/INMET manual ou IAG-USP |
| lac-12 | Baixa | Série visitação: solicitar ao Município/Parque |
| lac-05/06 | Baixa | LC 82/2015, Código Florestal, CONAMA, Mata Atlântica — baixar manuais |

---

## 5. Memória do Projeto — Atualizações Obrigatórias

Após cada marco acima, atualizar:

1. **`memoria/registro.md`** (append-only): entrada 1–3 linhas `[data/hora] agente — o que foi feito — artefatos — próxima ação`
2. **`memoria/estado.json`**: `fase_atual`, `tarefa_atual`, `proxima_acao`, `bloqueios`, `notas`
3. **`memoria/decisoes.md`**: se houver nova decisão técnica (formato Dn)

---

## 6. Riscos e Mitigação

| Risco | Prob. | Impacto | Mitigação |
|-------|-------|---------|-----------|
| Processo FEHIDRO não tem arquivos digitais acessíveis | Média | Alto | Solicitar via LAI/SIC; usar carta 2021 como proxy cartográfico |
| Audiência 16/12 não gerou ata pública | Média | Médio | Registrar como lacuna; usar convocação + materiais prévios |
| GPTS zoneamentos incompatível não corrigível sem SIG original | Alta | Médio | Manter `confianca: baixa`; usar grade UTM impressa (D10) |
| IA Gemini 403 billing persiste | Baixa | Médio | Fallback `gemini-3.6-flash` já implementado; BYOK user-side |
| Cache CSS/JS antigo no navegador do usuário | Alta | Baixo | `?v=` versioning + `Cache-Control: max-age=31536000, immutable` no Pages |

---

## 7. Próximos Passos Imediatos (Esta Sessão)

1. **Executar validação completa** (Seção 2) — confirmar integridade atual
2. **Iniciar busca documental lac-15** (Seção 1.1–1.2) — FEHIDRO + audiência 16/12
3. **Corrigir links blob/main + anéis internos** — `qa.js`, `06_ponto.py`
4. **Atualizar `estado.json`** com nova `proxima_acao` focada em lac-15
5. **Registrar entrada no `registro.md`** desta sessão de planejamento

---

## 8. Fora de Escopo (Por Enquanto)

- Migração para SQLite/grafo (gatilho D13: ~200 docs / ~500 relações)
- OCR de anexos fotográficos (D2: adiado, condicionado)
- Backend próprio para IA (D15: descartado, site estático)
- Modelo LLM por padrão (D15: opt-in only)

---

## Validação Final do Plano

- [ ] Pipeline roda sem erros (`03_validar.py` → `09_qa.py`)
- [ ] lac-15 tem comparativo por setor publicado no portal
- [ ] Portal passa Lighthouse móvel ≥90 performance/acessibilidade
- [ ] `memoria/` trilha completa: qualquer IA retoma em `estado.json`
- [ ] Deploy GitHub Pages verificado em 320/390/1280px + toque real