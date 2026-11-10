# PRD — Complaint classifier for Olist reviews

## Problem
Olist customer reviews contain free-text complaints, but the 1–5 score alone does not say
*what* went wrong — and a low score is not always a complaint (`bom`, `ok`, `recomendo`
are among the most repeated texts in score 1–3 reviews). We need each written review
classified into one complaint type.

## User
TODO: ask — who consumes the labels and what decision they make with them.

## Scope
- Input: one review with a written comment (`review_comment_message`, Portuguese). Score range in scope: TODO: ask.
- Output: exactly **one** class from the taxonomy below + boolean `support_issue`.
- Train/test split per `split_reviews` (dedupe by `review_id`, hash of normalized text, sealed 30% test).

## Out of scope
- Multi-label classification (one class per review; ties resolved by rule 3).
- Separating *not delivered* from *late*: same class now, split later using delivery dates.
- TODO: ask — anything else explicitly excluded.

## Success metrics
- Precision and recall **per class** (and for `support_issue`) on the sealed test set. Targets: TODO: ask.
- Cost per 1,000 reviews classified. Target: TODO: ask.

## Taxonomy (single label)

| Class | Definition | Example (from the 50-text train sample) |
|---|---|---|
| `not_delivered_or_late` | Order not received, or received after the promised date. | "não chegou ainda" |
| `incomplete_order` | Part of the order is missing (fewer units or items than bought). | "Pedi duas cadeiras e foi entregue apenas uma!!!!" |
| `wrong_item` | Received a different product, model, color or voltage than ordered. | "O produto que veio nao foi o q comprei" |
| `not_as_described` | Product differs from the listing, description, photo or information given. | "A composição do produto não corresponde ao anunciado." |
| `quality_or_damage` | Defect, damage, poor quality or disappointment *without* reference to the listing. | "o produto é bonito, mas muito frági,l chegou bem amassado." |
| `other_complaint` | A complaint that fits none of the above (e.g. shipping cost). | "só acho que o frete é muito caro, eu evitaria comprar novamente" |
| `not_a_complaint` | No complaint: praise, neutral or informational text. | "Produto bem embalado e entregue tudo certo" |

**Flag `support_issue` (boolean, independent of the class):** true when the customer
mentions lack of response or a pending refund. Example: "O PRODUTO VEIO COM DEFEITO E NÃO
ME DEVOLVEM O DINHEIRO. [...] ATÉ AGORA NÃO FUI ATENDIDO." → `quality_or_damage`, `support_issue=true`.

## Labeling rules
1. `not_as_described` only when the text mentions the listing, description, photo or information given; disappointment without that mention is `quality_or_damage`.
2. `wrong_item` when the product, model, color or voltage differs from what was ordered.
3. Tie-break by priority: `not_delivered_or_late` > `incomplete_order` > `wrong_item` > `not_as_described` > `quality_or_damage`.
4. Not received and late share one class; they will be separated later using delivery dates.
5. Shipping-cost complaints go to `other_complaint` (see `decisions.md`).
