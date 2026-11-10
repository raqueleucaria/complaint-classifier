# Exploração inicial

Script: `notebooks/01_exploration.py` · Fonte: `data/raw/olist_order_reviews_dataset.csv`
(download de 2026-11-09, `olistbr/brazilian-ecommerce`).

Critério de "tem comentário": `review_comment_message` não nulo e não vazio após remover espaços.

## Visão geral

- Total de avaliações (linhas): **99.224**
- Com comentário escrito: **40.950** (41,3%)

## Comentários por nota

| Nota | Total | Com comentário | % com comentário |
|---|---:|---:|---:|
| 1 | 11.424 | 8.744 | 76,5% |
| 2 | 3.151 | 2.145 | 68,1% |
| 3 | 8.179 | 3.556 | 43,5% |
| 4 | 19.142 | 5.970 | 31,2% |
| 5 | 57.328 | 20.535 | 35,8% |

Notas baixas são muito mais comentadas: 3 em cada 4 avaliações nota 1 têm texto.

## Nota 1 a 3 com comentário

**14.445** avaliações — é o universo mais provável de reclamações e o ponto de partida
natural para rotulagem.

## `review_id` duplicado

- **789** `review_id` aparecem mais de uma vez, somando **1.603** linhas.
- Em todos os 789 casos o texto do comentário é o mesmo e os `order_id` são diferentes.
- O par (`review_id`, `order_id`) é único.

Interpretação: a mesma avaliação foi associada a mais de um pedido do mesmo cliente,
e não são registros corrompidos.

**Implicação:** para o classificador, a unidade deve ser o `review_id` (deduplicar
antes de rotular e de separar treino/teste). Caso contrário, o mesmo texto pode cair
nos dois conjuntos e inflar as métricas.

## Textos idênticos com `review_id` diferentes (nota 1 a 3 com comentário)

Medição feita após deduplicar por `review_id`, com texto normalizado apenas por
minúsculas e espaços aparados nas pontas.

- 14.445 linhas → **14.286** `review_id` únicos → 13.603 textos distintos
- **186** textos aparecem em mais de um `review_id`
- **869** avaliações (**6,08%**) compartilham o texto com outra avaliação
  (683, ou 4,78%, se contarmos só as cópias excedentes)

Top 10 textos mais repetidos (número de `review_id`):

| Avaliações | Texto |
|---:|---|
| 78 | `bom` |
| 61 | `não recebi o produto` |
| 28 | `ainda não recebi o produto` |
| 24 | `não recebi` |
| 22 | `ok` |
| 22 | `nao recebi o produto` |
| 20 | `muito bom` |
| 17 | `boa` |
| 17 | `recomendo` |
| 16 | `ainda não recebi` |

**Decisão:** como passa de 1%, o split usa o texto normalizado como chave do hash, para
que textos idênticos fiquem sempre do mesmo lado. A normalização (`normalize_text`)
também remove acentos e colapsa espaços internos, unindo variantes como
`não recebi o produto` / `nao recebi o produto`; a pontuação é mantida. Avaliações sem
comentário usam o `review_id` como chave.

**Observação: nota baixa nem sempre significa reclamação.** Textos como `bom`,
`muito bom`, `boa`, `recomendo` e `ok` aparecem entre os mais frequentes em notas 1 a 3.
A nota é um sinal ruidoso: o rótulo de reclamação deve vir do texto (rotulagem manual
ou regras), e não ser derivado diretamente da nota.
