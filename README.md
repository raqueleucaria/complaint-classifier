# complaint-classifier

Classificador de reclamações a partir das avaliações de clientes do
[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `src/complaint_classifier/` | código do pacote (download, exploração, classificador) |
| `notebooks/` | exploração em scripts `.py` com células `# %%` (abrem como notebook no VS Code/PyCharm) |
| `eval/` | avaliação da qualidade do classificador (métricas, conjuntos rotulados) |
| `tests/` | testes automatizados (`pytest`) |
| `docs/` | decisões e achados do projeto |
| `data/raw/` | dataset original baixado do Kaggle — **não versionado** |
| `data/labels/` | rótulos manuais — versionado |
| `data/cache/` | cache de respostas dos modelos — versionado |

Convenção: código e nomes de arquivos em inglês; documentos em português.

## Configuração

Requer [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

### Credenciais do Kaggle

Gere um token em *Kaggle → Settings → API → Create New Token*. O Kaggle agora entrega
um token no formato `KGAT_...` (não mais o `kaggle.json`). Use **uma** das opções:

- salve o token em `~/.kaggle/access_token` (ou `access_token.txt`) —
  no Windows: `C:\Users\<usuário>\.kaggle\access_token.txt`;
- ou defina a variável de ambiente `KAGGLE_API_TOKEN` com o token
  (ou com o caminho de um arquivo que o contenha).

O formato antigo continua aceito: `~/.kaggle/kaggle.json` ou as variáveis
`KAGGLE_USERNAME` e `KAGGLE_KEY`. O script mostra de onde a credencial foi lida, nunca o valor.

Nunca versione o token (`access_token*`, `kaggle.json` e `.env` estão no `.gitignore`).

## Uso

```bash
# baixa o dataset para data/raw/
uv run python -m complaint_classifier.download

# exploração: comentários por nota, nota 1-3 com comentário, review_id duplicado
uv run python notebooks/01_exploration.py

# testes e lint
uv run pytest
uv run ruff check .
```

## Licença do dataset

O dataset é disponibilizado pela Olist sob a licença
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)
(atribuição, uso não comercial, compartilhamento pela mesma licença).
Os arquivos originais não são redistribuídos neste repositório; rótulos e
dados derivados versionados aqui seguem a mesma licença.
