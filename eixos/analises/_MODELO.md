# Modelo de julgamento por eixo — copie para `eixos/analises/<eixo>/<escopo>.md`

```markdown
---
eixo: <id-do-eixo>
escopo: <pergunta ou tema do julgamento>
documentos: [<slugs consultados>]
normas: [<ids de eixos/normas.yaml consultados, opcional>]
elaborado_em: <AAAA-MM-DD>
elaborado_por: <agente/ferramenta>
---

# <Pergunta do julgamento>

## Achados
- <fato> — evidência: <slug> [[p.N]] (primária | interpretação)

## Relações entre eixos
Vocabulário fechado — exatamente um termo por relação (comparabilidade):
- **harmonia** — os eixos convergem e se reforçam sobre o mesmo fato.
- **complementaridade** — um eixo acrescenta fato ou critério que o outro não cobre.
- **tensão** — os eixos coexistem sem contradição formal, mas a convivência cobra custo de gestão.
- **conflito** — os eixos divergem sobre o mesmo fato e a divergência exige decisão.

Formato de cada item:
- <fato> — <eixo A> ↔ <eixo B>: <termo> — A diz X (<slug> [[p.N]]); B diz Y
  (<slug> [[p.N]]); o que a relação exige da gestão.
(escreva "- nenhuma identificada" se for o caso)

## Lacunas do acervo
- <o que a pergunta exige e nenhum documento responde>
- <norma relevante que o acervo NÃO cita — use eixos/normas.yaml como lista do que JÁ está coberto>

## Qualidade da evidência
- <amostral ou censitário; primário ou secundário; data dos dados>

## Conclusão
- <resposta à pergunta, com o grau de confiança e o que a limita>
```

Regras: toda afirmação factual cita `[[p.N]]`; lacunas são explícitas (eixo
sem documento é lacuna, não erro); nada de conteúdo sem fonte — o julgamento
sintetiza, nunca inventa; nas relações entre eixos, use o vocabulário fechado
(harmonia, complementaridade, tensão, conflito) — palavra livre torna a
relação incomparável com as demais análises.
