# D25 — Licenciamento 2025–2026, Morro do Saboó e imagens ao nível do solo

Recorte de 2026-12-13 a partir dos três documentos Word recebidos como índices de descoberta ([catálogo](../territorio/fontes-d25.json)), confrontados com legislação primária e medições em SIRGAS 2000 / UTM 23S (EPSG:31983).

## Conferência e retificações aplicadas aos textos de partida

| Tema | Ponto no texto de partida | Verificação em fonte primária / EPSG:31983 |
|---|---|---|
| Anéis de 3 km e 5 km e divisas | Estimativas por fórmula de Steiner e receio de invasão intermunicipal em 3 km | No CNUC 5060.35.3845 (120,05 ha; perímetro 8.601,06 m), a divisa municipal mais próxima fica a **3.704,49 m**. O anel de 3 km (**4.721,43 ha**) tem **0,00 ha** fora de São Roque; só em 5 km (10.961,02 ha) saem **424,49 ha**. O obstáculo jurídico aos 3 km uniformes é a sobreposição com zonas urbanas consolidadas da LC 40/2006 (ZDB, ZDM, ZCU, ZC, ZDA). |
| Fauna citada contra os 500 m | Citação conjunta de *Leopardus pardalis*, *L. wiedii*, *Alouatta guariba clamitans* e pingo-de-ouro como registro do parque | O relatório técnico registrou *Brachycephalus ephippium* em campo (`[[p.127]]`), citou *L. pardalis*, *L. wiedii* e *Puma yagouaroundi* de estudo de 2015 (*Santos et al.*, 2020) com ressalva explícita de que **não foram registrados na campanha do plano** (`[[p.142]]`), e não menciona *Alouatta guariba clamitans*. |
| UGRHI de São Roque no texto do Saboó | Afirmação de que 100% do município de São Roque está na UGRHI 10 | O ponto de referência do Saboó (`-23.474722, -47.162500`) e o parque estão na UGRHI 10, mas duas bases estaduais divergem sobre a borda leste municipal atribuída à UGRHI 06 (195,65 ha vs 3.439,48 ha, conforme D24). |
| Conectividade Saboó, serras e Mata da Câmara | Defesa genérica de corredor integrado sem teste geométrico | Entre o cume de referência e o parque há **7.334,01 m**, com **0,00 ha** de contato contínuo de 0 m no raio de 1 km do cume. Porém, a rede regional opera por **trampolins ecológicos** e matriz paisagística (`[[p.102]]`, `[[p.139]]`, `[[p.157]]`): no Inventário Florestal 2020, o maciço ligado ao parque chega a **33,3 m** do maciço do Saboó em linha direta e a **16,8 m** de gargalo máximo em 4 saltos (e a **37,1 m** do Alto da Serra; na base municipal PDA, **15,6 m** para o Saboó, **15,5 m** para o Alto da Serra e **8,4 m** para São João Novo). Todos integram a ZPPB (`LC 103/2020, art. 12, I`). |
| Uso de Google Street View e alternativas abertas | Uso operacional em múltiplos endereços | Os termos da Google Maps Platform (§ 3.2.3) vedam scraping, cache permanente (salvo `pano_id`), impressão e treino/validação de IA; o portal não armazena nem republica capturas do GSV. Sondagem ao vivo na API Panoramax em 13/12/2026 retornou **0 imagens** em São Roque, exigindo coleta própria aberta (LDA, art. 48) sob CC BY-SA 4.0 e anonimização irreversível (LGPD, art. 12). |

## Reprodução

1. Conferir catálogo e assinaturas: `./.venv/Scripts/python.exe ferramentas/fontes_za.py --catalogo d25`.
2. Reproduzir [d25.json](../publico/dados/entorno/d25.json), [rede-serras.json](../publico/dados/entorno/rede-serras.json) e [saboo.svg](../publico/dados/entorno/saboo.svg) (em `ferramentas/entorno_d25.py` / pacote Node de geoprocessamento).
3. Validar eixos, citações e pacote D16: `04_eixos.py`, `08_citacoes.py` e `09_qa.py`.
