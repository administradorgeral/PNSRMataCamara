---
eixo: juridico-territorial
escopo: qual o regime urbanístico VIGENTE aplicável ao entorno do PNMSR — com a rejeição dos PL-C 03/04-2026 (08/12/2026) como fato que o estabiliza?
documentos: [relatorio-tecnico, anexo-i]
normas: [lei-complementar-39-2006, lei-complementar-40-2006, lei-complementar-41-2006-codigo-obras, lei-complementar-65-2008-modifica-lc-40, lei-complementar-102-2020-altera-lc-39, lei-complementar-103-2020-pda, lei-estadual-11579-2003-apa-itupararanga, lei-federal-11428-2006-mata-atlantica, lei-federal-9985-2000, lei-municipal-2499-1999, proposta-plc-03-2026-pdm, proposta-plc-04-2026-luos, lei-complementar-125-2022-anulada]
elaborado_em: 2026-12-09
elaborado_por: Mistral Vibe (julgamento conforme eixos/analises/_MODELO.md; fontes externas citadas por `arquivo.pdf, p.N` — os colchetes [[p.N]] são reservados ao acervo)
---

# Qual o regime urbanístico vigente aplicável ao entorno do PNMSR?

## Achados
- O regime vigente do entorno direto é o ZUE da LC 40/2006: lote mínimo 1.000 m², coef. de aproveitamento 0,6 (lote)/0,3 (gleba), ocupação 30%, permeabilidade 70%, altura máxima 8 m — evidência: anexo-i [[p.2]] (acervo, consulta primária municipal) e relatorio-tecnico [[p.159]]; texto integral da lei: fontes_externas/legislacao/lc-40-2006-uso-ocupacao-solo-vigente.pdf (75 p.)
- A cadeia de alterações vigente agora está no repositório: LC 65/2008 (modificativa do zoneamento da LC 40), LC 41/2006 (Código de Obras e Edificações) e LC 102/2020 (altera art. 58 da LC 39, ZUR Maylasky) — evidência: fontes_externas/legislacao/lc-65-2008-modifica-zoneamento-lc-40-vigente.pdf, lc-41-2006-codigo-obras-vigente.pdf, lc-102-2020-altera-art-58-lc-39-vigente.pdf (primárias oficiais); a LC 125/2022 está ANULADA pelo TJSP (ADI 2048131-35.2024, acórdão arquivado) — exemplo do controle de vigência agora praticado no caderno
- O Plano Diretor vigente segue a LC 39/2006, qualificado pelo PDA — identificado como LC 103/2020 — que insere o parque na Subzona Prioritária para Conservação da Biodiversidade — evidência: relatorio-tecnico [[p.12]]; fontes_externas/pda-2019/pda-2019-texto-integral.pdf (estudo que fundamentou a lei, 144 p.)
- A revisão de 2026 foi REJEITADA pela Câmara (08/12/2026, Sessão Ordinária nº 42, 9 × 5, nominal — Relatórios de Votação arquivados): os PL-C 03/04 não criavam lei nova, alteravam as LCs 39/40; rejeitados, o permissivo de 2006 permanece íntegro — evidência: proposta-plc-03-2026-pdm e proposta-plc-04-2026-luos (mensagens e textos em fontes_externas/legislacao/; rejeição primária nos relatórios de votação)
- A restrição estadual mais forte candidata NÃO alcança o parque: o PNMSR está FORA da APA Itupararanga (teste espacial 09/12/2026 — 0 de 6.542 amostras de ~5 m dentro do polígono; parque ~2,9 km ao norte do limite da APA; a ZA de 500 m também não alcança) — evidência: lei-estadual-11579-2003-apa-itupararanga (fontes_externas/legislacao/, p.1) e eixos/contexto-territorial.yaml (ctx-pnmsr-fora-apa-itupararanga, confiança alta; camada no portal)
- O regime do BIOMA Mata Atlântica alcança o parque por si (independe da APA): Lei Federal 11.428/2006 e ADPF 747/2021 qualificam a vegetação nativa como proteção absoluta — evidência: relatorio-tecnico [[p.101]]; eixos/contexto-territorial.yaml (ctx-pnmsr-integra-bioma-mata-atlantica; hub pd2, cruzamentos)
- A exigência de Plano de Manejo e a Zona de Amortecimento continuam fundadas no SNUC, independentes do resultado municipal — evidência: relatorio-tecnico [[p.16]], [[p.149]]
- Registro histórico: o desenho de 33 zonas da proposta rejeitada (fontes_externas/geodados/geojson/zoneamentos-pl-2026-rejeitado.geojson — mantido como registro, fora do portal) não continha normas específicas de ZA exigidas pelo SNUC — evidência: relatorio-tecnico [[p.225]]; com a rejeição, a ZA volta a ser tarefa do processo do manejo (delta espacial em lac-07)

## Relações entre eixos
- Permissivo vigente × proteção da borda — juridico-territorial ↔ ambiental: tensão — o permissivo de 2006 admite usos residenciais/serviços no ZUE (anexo-i [[p.2]]; relatorio-tecnico [[p.159]]) enquanto a pressão de ocupação registrada segue (relatorio-tecnico [[p.161]]-[[p.162]]); sem mudança normativa, o custo recai sobre fiscalização e monitoramento da borda.
- Plano Diretor vigente × PDA — juridico-territorial ↔ gestao: harmonia — a LC 39/2006 vigente e o PDA/LC 103/2020 convergem ao classificar o território do parque como prioritário para conservação (relatorio-tecnico [[p.12]]); a rejeição de 2026 não afetou essa convergência.
- Proteção por APA × proteção por bioma e ZA — juridico-territorial ↔ ambiental: complementaridade — a APA protege o sul do município (bacia da represa, 35,19% do território) e NÃO o parque; a proteção do PNMSR vem do regime próprio (SNUC + ZA em construção, relatorio-tecnico [[p.225]]) e do regime do bioma (Lei 11.428/2006) — camadas de proteção distintas, que não se substituem.
- Participação municipal × participação do manejo — social ↔ juridico-territorial: complementaridade — a consulta do PDM registrou demandas territoriais por bairro (análise social deste repositório, expectativas-da-populacao) que complementam as oficinas do manejo (relatorio-tecnico [[p.212]]); decidir o entorno sem as duas escutas seria ouvir só metade dos atores.

## Lacunas do acervo
- lac-04 — validar as reconstruções vetoriais (PDA, RBCV) contra os mapas oficiais arquivados em fontes_externas/pda-2019/.
- lac-05 — textos das alterações não trazidas (LC 82/2015, Lei 4.988/2019, Decreto 9.059/2019).
- lac-07 — comparativo espacial vigente × proposto no anel de 500 m (as duas malas estão no repositório; julgamento não produzido).
- lac-08 — delimitação OFICIAL da APA/APM (o polígono em uso é integração do hub).
- lac-10 — texto integral da LC 103/2020 (o arquivado é o estudo de 2019 que a fundamentou).

## Qualidade da evidência
- Primária legislativa: textos oficiais arquivados com hash (LCs 39/40/41/65/66/102/125, Lei 5.496/2022, Lei Estadual 11.579/2003, acórdão TJSP, PLs 2026 + emendas + Relatórios de Votação) — censitário da cadeia normativa municipal disponível.
- Primária cartográfica oficial: zoneamento vigente (PEC Classe A, hub com registro auditável).
- Reconstrução/integração (confiança média): zoneamento ambiental PDA 2019 e APA Itupararanga — a validar contra os mapas/atos oficiais (lac-04, lac-08).
- Teste espacial do contexto: censitário por amostragem de malha ~5 m sobre o perímetro público da UC (reprodutível; método em eixos/contexto-territorial.yaml).

## Conclusão
- O regime VIGENTE do entorno do PNMSR é: LC 40/2006 (ZUE e índices) sobre a LC 39/2006, ambas com suas alterações arquivadas (LC 65/2008, LC 102/2020), mais a LC 41/2006 para edificação; qualificado pelo PDA (LC 103/2020) e fundado no SNUC para a ZA. A rejeição de 08/12/2026 (9 × 5, nominal) não altera o conteúdo do regime — estabiliza-o: o esforço de gestão desloca-se da mudança normativa para a ZA (em construção, relatorio-tecnico [[p.225]]) e para a fiscalização da borda. O parque não está na APA Itupararanga (teste espacial, confiança alta), mas segue sob o regime do bioma Mata Atlântica — a proteção estadual candidata não alcança o território, e a proteção que alcança é federal (bioma) e municipal (SNUC/PDA). Confiança alta no marco vigente (textos primários arquivados com hash), alta no fato da rejeição, média na incidência espacial das alterações da LC 40 (lac-07 pendente).
