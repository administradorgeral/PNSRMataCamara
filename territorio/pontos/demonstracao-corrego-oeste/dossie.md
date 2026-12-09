# Dossiê do ponto demonstracao-corrego-oeste (-23.53150, -47.11000)

- UTM 23S SIRGAS2000: E 284586 · N 7396057 — gerado em 2026-12-09 por `06_ponto.py`
- Janela dos recortes: 500 m. Recorte mostra 500 m de lado, centrado no ponto.

## Camadas georreferenciadas no ponto

| Camada | No quadro | Cor no centro (RGB) | Confiança |
|---|---|---|---|
| Planialtimétrico + drenagem | sim | `255,255,255` | alta |
| APP | sim | `163,255,114` | alta |
| Altimétrico | sim | `250,250,100` | alta |
| Declividade | sim | `206,237,0` | alta |
| Pedológico | sim | `255,166,127` | alta |
| Parcelas fitossociológicas | sim | — | baixa |
| Uso do solo · interior | sim | `0,96,0` | alta |
| Uso do solo · APP | sim | `38,114,0` | alta |
| Uso do solo · entorno 500 m | sim | `255,255,255` | alta |
| Propriedades vizinhas | sim | `255,255,255` | alta |

## Recortes (evidência visual para leitura da IA)

- `territorio/pontos/demonstracao-corrego-oeste/recortes/Planialtimétrico_+_drenagem.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/APP.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/Altimétrico.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/Declividade.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/Pedológico.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/Uso_do_solo__interior.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/Uso_do_solo__APP.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/Uso_do_solo__entorno_500_m.png`
- `territorio/pontos/demonstracao-corrego-oeste/recortes/Propriedades_vizinhas.png`

## Contexto documental

- **juridico-territorial**: 8 documento(s) — ver `eixos/indice.json`
- **fisico**: 15 documento(s) — ver `eixos/indice.json`
- **ambiental**: 8 documento(s) — ver `eixos/indice.json`
- **social**: 9 documento(s) — ver `eixos/indice.json`
- **gestao**: 7 documento(s) — ver `eixos/indice.json`

## Lacunas conhecidas para este ponto

- Zoneamento do parque: carta sem georreferência confiável — o que se aplica em regime de manejo neste ponto exige leitura da carta (ver sem_georef) ou reexportação do SIG na origem.
- Classes temáticas por cor (uso do solo, pedologia, declividade) exigem paleta curada (`territorio/paletas.yaml`) para nomeação automática; sem ela, a IA lê o recorte visualmente contra a legenda da camada.

## Como julgar

Ler os recortes contra as legendas (`publico/dados/camadas.json` → `legenda`),
cruzar com os documentos dos eixos pertinentes e escrever o julgamento em
`territorio/pontos/demonstracao-corrego-oeste/julgamento.md` segundo `eixos/analises/_MODELO.md`
(achados com evidência, conflitos entre eixos, lacunas, qualidade, conclusão).
