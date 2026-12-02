---
name: mapa-de-fluxo
description: Desenha qualquer fluxo como um mapa visual interativo no estilo n8n (um arquivo HTML que abre no navegador), com gatilho, decisões sim/não, ações, respostas e erros em blocos ligados por setas. Use quando pedirem "mapa do fluxo", "fluxograma", "desenha o passo a passo", "mostra visual como n8n", ao documentar um webhook, robô, automação ou integração, e também para fluxos que não são código (encadeamento de uma aula, argumento de um texto, rotina de estudo, processo da empresa).
---

# Mapa de fluxo

Esta skill transforma um fluxo (código, automação ou raciocínio) num mapa visual parecido com o editor do n8n, só que gerado a partir da verdade: o código do repositório ou o material do projeto. O resultado é um único arquivo HTML, sem dependências externas, que abre em qualquer navegador.

A ideia vem da técnica mostrada por Leonardo Karpinski (@leokarpa): a lógica mora no código (que roda num servidor como Supabase, Vercel ou Cloudflare Workers) e o Claude desenha o mapa para quem quer ver o fluxo, sem precisar de uma ferramenta visual separada.

## Quando usar

Use para mostrar como algo funciona de ponta a ponta. Em código, isso inclui webhooks, robôs, filas, funções de borda, integrações e jobs agendados. Fora do código, serve para a cadeia de uma aula (pergunta, tese, passos, conclusão), o argumento de um artigo, o roteiro de um plano de estudos ou um processo da empresa.

Não use para alterar a lógica. O mapa descreve o que existe; se o mapa revelar um defeito, aponte o defeito à parte e só mude o código se pedirem.

## Passo a passo

1. Levante o fluxo a partir da fonte. Em código, leia os arquivos de verdade (handler, funções chamadas, tabelas gravadas, respostas HTTP) e anote arquivo e linha de cada passo. Fora do código, use o material do projeto (manuscrito, slides, instruções). Não invente passos; o que não estiver confirmado vira um nó do tipo `nota` dizendo "a confirmar".
2. Monte os dados do fluxo em JSON seguindo o formato abaixo. Cada decisão tem duas saídas rotuladas ("sim" e "não", ou os valores reais). Cada desfecho termina num nó `resposta`, `erro` ou `fim`.
3. Copie `modelo/mapa.html` desta skill para o destino e troque apenas o bloco `<script type="application/json" id="fluxo">` pelos seus dados. Destino padrão: `docs/fluxos/<nome-do-fluxo>.html` no repositório (crie a pasta se não existir). Num projeto sem repositório, entregue o HTML como arquivo ou artefato.
4. Valide com `python3 <pasta-da-skill>/scripts/checar_fluxo.py docs/fluxos/<nome>.html`. O script confere ids únicos, setas apontando para nós existentes, decisões com pelo menos duas saídas e caminhos sem becos. Corrija até passar.
5. Entregue dizendo onde está o arquivo, quantos passos tem e quais pontos ficaram "a confirmar".

## Formato dos dados

```json
{
  "titulo": "Webhook do Guru",
  "destaque": "passo a passo",
  "subtitulo": "Do POST do Guru até a última integração. Cada checagem é um nó: sim segue em frente, não sai por baixo.",
  "grupos": [
    {"id": "entrada", "nome": "Validação da entrada"},
    {"id": "fila", "nome": "Fila de integrações"}
  ],
  "nos": [
    {"id": "inicio", "tipo": "gatilho", "titulo": "Guru envia a venda", "detalhe": "POST /webhook/guru", "ref": "supabase/functions/guru/index.ts:12", "grupo": "entrada"},
    {"id": "token", "tipo": "decisao", "titulo": "Token confere?", "grupo": "entrada"},
    {"id": "r401", "tipo": "erro", "titulo": "Responde 401"},
    {"id": "grava", "tipo": "acao", "titulo": "Grava na fila", "grupo": "fila"},
    {"id": "ok", "tipo": "resposta", "titulo": "Responde 200"}
  ],
  "ligacoes": [
    {"de": "inicio", "para": "token"},
    {"de": "token", "para": "grava", "rotulo": "sim"},
    {"de": "token", "para": "r401", "rotulo": "não"},
    {"de": "grava", "para": "ok"}
  ]
}
```

Tipos de nó aceitos e a cor de cada um no mapa:

| tipo | uso |
|---|---|
| `gatilho` | o que dispara o fluxo (webhook, horário, clique, pergunta inicial da aula) |
| `decisao` | checagem com saídas rotuladas |
| `acao` | passo que faz algo (grava, chama API, explica um ponto) |
| `dado` | leitura ou escrita em tabela, planilha ou arquivo |
| `resposta` | desfecho bem-sucedido (HTTP 200, mensagem enviada, conclusão) |
| `erro` | desfecho de falha (4xx, 5xx, rejeição, objeção não respondida) |
| `fim` | encerramento neutro |
| `nota` | observação ou ponto a confirmar, sem ligação obrigatória |

Campos opcionais por nó: `detalhe` (texto curto que aparece ao expandir), `ref` (arquivo:linha ou referência do material) e `grupo` (moldura com nome).

## Regras

- Um nó por checagem ou ação real; nomes curtos no formato pergunta ("Token confere?") ou verbo ("Grava na fila").
- Toda informação sensível fica fora do mapa: nada de tokens, chaves, senhas, CPF, telefone ou e-mail de cliente. Use nomes de variáveis, não valores.
- O HTML não pode depender de internet (sem CDN); o modelo já é autocontido.
- Textos em português do Brasil.
