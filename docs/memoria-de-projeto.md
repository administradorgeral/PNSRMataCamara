# Memória de projeto obrigatória — estudo e especificação

Versão: 1.0 — implementada em `memoria/` com contrato em `AGENTS.md`.

## O problema

Sessões de IA são efêmeras: o contexto morre com a conversa, e uma IA que
retorna ao projeto dias depois (ou um modelo diferente) não sabe o que já
foi feito, por quê, nem onde parou. Sem registro externo e persistente, os
sintomas são sempre os mesmos: trabalho refeito, decisões reabertas, passos
pulados e caminhos que se perdem no meio.

## Requisitos

1. **Obrigatória**: o contrato de leitura/escrita fica no ponto de entrada do
   projeto, não na memória do agente.
2. **Leve**: arquivos-texto pequenos; nada de banco, serviço ou dependência.
3. **Universal**: funciona com qualquer IA/CLI (Vibe, Claude Code, Codex,
   Cursor, um modelo local via terminal) — só precisam ler e escrever texto.
4. **Passo a passo com avanço e retorno**: estado atual + histórico completo
   + decisões fechadas, cada um em arquivo separado.

## Desenho: três arquivos + um contrato

| Arquivo | Papel | Regime |
|---|---|---|
| `AGENTS.md` (raiz) | Contrato: protocolo obrigatório + mapa do repositório + regras | Estável; muda só com o projeto |
| `memoria/estado.json` | **Onde estamos agora**: fase, tarefa, `proxima_acao`, bloqueios | Reescrito a cada passo; sem histórico |
| `memoria/registro.md` | **O que já aconteceu**: log append-only, 1–3 linhas por passo | Só acrescenta; nunca editar o passado |
| `memoria/decisoes.md` | **O que já está decidido** e por quê (D1, D2, …) | Acrescenta; decisão só cai se o pressuposto mudar |

A separação é o ponto técnico central: `estado.json` responde "por onde
continuo?" em ~20 linhas legíveis por máquina; `registro.md` responde "como
chegamos aqui?" sem inflamar o estado; `decisoes.md` impede que uma IA nova
reflita escolhas encerradas (a causa nº 1 de "se perder" ao retornar).

## Protocolo (resumido; texto canônico em AGENTS.md)

```
iniciar  → ler AGENTS.md → ler memoria/estado.json → (se faltar contexto)
           registro.md + decisoes.md + catalogo.json
passo ok → 1 entrada em registro.md
pausar   → reescrever estado.json: tarefa_atual, proxima_acao, bloqueios
voltar   → reconstruir contexto pelo registro.md; respeitar decisoes.md;
           reposicionar estado.json
```

Regra de qualidade: **`estado.json` precisa bastar sozinho** para uma IA nova
retomar o trabalho — se não bastar, está mal escrito.

## Por que arquivos texto (e não MCP/banco)

- **Portabilidade**: qualquer IA lê/escreve Markdown e JSON; nem todo ambiente
  tem servidor MCP de memória, e neste projeto os MCPs disponíveis não
  incluem um.
- **Durabilidade e auditoria**: versionável em git; cada mudança de estado tem
  diff e autoria.
- **Custo zero de infraestrutura**: sem processo, porta, credencial ou schema.
- **Limite conhecido**: escrita concorrente (duas IAs ao mesmo tempo) pode
  pisar no `estado.json` — mitigado por convenção (uma sessão ativa por vez;
  em trabalho paralelo, cada agente registra no `registro.md` e o coordenador
  consolida o estado).

## Descoberta por diferentes CLIs

- **Vibe** e vários agentes leem `AGENTS.md` da raiz automaticamente.
- **Claude Code** lê `CLAUDE.md` — o projeto mantém um ponteiro de 1 linha.
- **Codex/Cursor/outros**: apontar `AGENTS.md` na primeira mensagem do agente
  (o contrato em `AGENTS.md` já determina que qualquer IA o leia ao iniciar).
- Um `README.md` futuro deve repetir o aviso "leia AGENTS.md primeiro".

## Evolução prevista (quando o porte justificar)

- `registro.md` pode migrar para JSONL (`memoria/registro.jsonl`) se passar de
  centenas de entradas — um JSON objeto por linha, filtrável programaticamente.
- Índices semânticos (embeddings) sobre os markdowns, se a consulta ao acervo
  crescer; o catálogo já dá a camada estruturada para isso.
- Hooks pós-comando (executar `03_validar.py` após qualquer `02_converter.py`)
  se o time quiser enforcement automático.
