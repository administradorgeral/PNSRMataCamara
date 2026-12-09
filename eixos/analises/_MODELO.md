# Modelo de julgamento por eixo — copie para `eixos/analises/<eixo>/<escopo>.md`

```markdown
---
eixo: <id-do-eixo>
escopo: <pergunta ou tema do julgamento>
documentos: [<slugs consultados>]
elaborado_em: <AAAA-MM-DD>
elaborado_por: <agente/ferramenta>
---

# <Pergunta do julgamento>

## Achados
- <fato> — evidência: <slug> [[p.N]] (primária | interpretação)

## Conflitos entre eixos
- <fato> — <eixo A> diz X (<slug> [[p.N]]); <eixo B> diz Y (<slug> [[p.N]]).
  (escreva "nenhum identificado" se for o caso)

## Lacunas do acervo
- <o que a pergunta exige e nenhum documento responde>

## Qualidade da evidência
- <amostral ou censitário; primário ou secundário; data dos dados>

## Conclusão
- <resposta à pergunta, com o grau de confiança e o que a limita>
```

Regras: toda afirmação factual cita `[[p.N]]`; lacunas são explícitas (eixo
sem documento é lacuna, não erro); nada de conteúdo sem fonte — o julgamento
sintetiza, nunca inventa.
