---
eixo: juridico-territorial
escopo: qual permissivo urbanístico se aplica ao entorno do PNMSR após a rejeição dos PL-C 03/2026 e 04/2026 pela Câmara (08/12/2026)?
documentos: [relatorio-tecnico, anexo-i]
normas: [lei-complementar-39-2006, lei-complementar-40-2006, proposta-plc-03-2026-pdm, proposta-plc-04-2026-luos, plano-diretor-ambiental-2019, lei-federal-9985-2000, lei-municipal-2499-1999]
elaborado_em: 2026-12-09
elaborado_por: Mistral Vibe (julgamento conforme eixos/analises/_MODELO.md; fontes externas em fontes_externas/ e eixos/normas.yaml)
---

# Qual permissivo urbanístico se aplica ao entorno do PNMSR após a rejeição dos PL-C 03/2026 e 04/2026 pela Câmara (08/12/2026)?

## Achados
- Os PL-C 03/2026 e 04/2026 não criavam leis novas: **alteravam** a LC 39/2006 (Plano Diretor) e a LC 40/2006 (uso e ocupação do solo) — evidência: proposta-plc-03-2026-pdm e proposta-plc-04-2026-luos (fonte externa: mensagens dos projetos, 14/10/2026, em fontes_externas/legislacao/)
- A rejeição pela Câmara ocorreu em 08/12/2026, na Sessão Ordinária nº 42: 9 contrários × 5 favoráveis, votação nominal — evidência: fonte externa proposta-plc-03-2026-pdm e proposta-plc-04-2026-luos (Relatórios de Votação em fontes_externas/legislacao/, primária legislativa); o processo é consistente com a data (14 emendas de 03 a 08/12/2026)
- Rejeitados os projetos, o permissivo do solo segue a LC 40/2006: no entorno direto, ZUE — lote mínimo 1.000 m², coef. 0,6/0,3, ocupação 30%, permeabilidade 70%, altura 8 m — evidência: anexo-i [[p.2]] (acervo, consulta primária municipal) e relatorio-tecnico [[p.159]] (acervo); texto integral: fonte externa lei-complementar-40-2006 (75 p.)
- O zoneamento vetorial vigente (31 zonas) e o proposto (33 feições, 13 classes) foram preservados nos dois cenários — evidência: fontes_externas/geodados/geojson/zoneamento-pmd2006-vigente.geojson e zoneamentos-pl-2026-rejeitado.geojson (primárias oficiais; a proposta convertido do KMZ por 07_fontes_externas.py)
- O PDA 2019 insere o parque na Subzona Prioritária para Conservação da Biodiversidade — evidência: relatorio-tecnico [[p.12]] (acervo); as 9 subzonas estão vetorizadas em fonte externa (zoneamento-ambiental-pda2019, reconstrução a validar contra o anexo oficial)
- A exigência de Plano de Manejo e a Zona de Amortecimento continuam fundadas no SNUC, independentes do resultado municipal — evidência: relatorio-tecnico [[p.16]], [[p.149]] (acervo)

## Relações entre eixos
- Permissivo mantido × proteção da borda — juridico-territorial ↔ ambiental: tensão — a rejeição mantém o permissivo de 2006 que admite usos residenciais/serviços no ZUE (anexo-i [[p.2]]; relatorio-tecnico [[p.159]]) enquanto a pressão de ocupação registrada segue (relatorio-tecnico [[p.161]]-[[p.162]]); sem mudança normativa, o custo recai sobre fiscalização e monitoramento da borda.
- Plano Diretor vigente × PDA 2019 — juridico-territorial ↔ gestao: harmonia — a LC 39/2006 vigente e o PDA 2019 (independente da rejeição) convergem ao classificar o território do parque como prioritário para conservação (relatorio-tecnico [[p.12]]); a revisão rejeitada não afetou essa convergência.
- Participação municipal × participação do manejo — social ↔ juridico-territorial: complementaridade — as atas da consulta pública do PDM (fontes_externas/estudos-pdm-2026/) registram demandas territoriais por bairro (Canguera, Saboó, Carmo) que complementam as oficinas do manejo do parque (relatorio-tecnico [[p.207]]-[[p.230]], seção vinculada); leituras conjuntas evitam decidir o entorno sem ouvir os mesmos atores duas vezes com métodos diferentes.
- Proposta rejeitada × zona de amortecimento — juridico-territorial ↔ gestao: conflito — a proposta rejeitada redesenhava zonas (33 feições, ex.: "ZUE - Chácaras Manancial", ~4.919 ha na proposta, fonte externa zoneamentos-pl-2026) sem conter normas específicas de ZA exigidas pelo SNUC (relatorio-tecnico [[p.225]]); com a rejeição, o conflito volta ao estado anterior: ZA por definir contra permissivo de 2006 que não a contempla.

## Lacunas do acervo
- Anexo 8.3.1-1 do PDA 2019 oficial — validar a reconstrução vetorial das 9 subzonas.
- APM Itupararanga (Lei Estadual 9.866/1997) — verificar se o PNMSR está na área de proteção de mananciais; se estiver, restrição jurídica ausente do acervo e deste caderno.
- Comparativo espacial vigente × proposto no entorno de 500 m (diferença zona a zona) — dados disponíveis, julgamento não produzido.
- Textos das alterações da LC 39/2006 (LC 82/2015, Lei 4.988/2019, Decreto 9.059/2019) — citadas no cabeçalho, não trazidas.

## Qualidade da evidência
- Primária legislativa: textos oficiais da Prefeitura/Câmara (LCs de 2006, PLs de 2026, emendas datadas) — censitário do processo.
- Primária cartográfica oficial: zoneamento vigente (PEC Classe A, hub com registro auditável); a camada da proposta é conversão direta do KMZ oficial (07_fontes_externas.py).
- Reconstrução (confiança média): zoneamento ambiental PDA 2019 — a validar contra o anexo oficial.
- Fato da rejeição: primária legislativa — Relatórios de Votação da Sessão Ordinária nº 42 de 08/12/2026 (9 × 5, nominal), arquivados em fontes_externas/legislacao/ com hash no MANIFESTO.json.

## Conclusão
- O permissivo aplicável ao entorno do PNMSR é o de 2006: LC 40/2006 (ZUE e demais zonas, texto integral agora no repositório) sobre o PDM da LC 39/2006, qualificado pelo PDA 2019. A rejeição de 08/12/2026 (9 × 5, nominal, Sessão nº 42) não afrouxa nem aperta o permissivo — congela-o; o desenho jurídico do entorno fica estável até nova revisão, e o esforço de gestão desloca-se da mudança normativa para a ZA do SNUC (em construção participativa, relatorio-tecnico [[p.225]]) e para a fiscalização da borda. Confiança alta no marco vigente e no fato da rejeição (textos primários e Relatórios de Votação). Próximo passo informado por este julgamento: comparativo espacial vigente × proposto no anel de 500 m, para registrar zona a zona o que a rejeição significou na borda do parque.
