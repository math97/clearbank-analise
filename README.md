# ClearBank — Análise Financeira

Desafio de pós-graduação: notebook Python que lê, valida e analisa transações financeiras de um CSV, gerando relatório no terminal, exportando `relatorio.json` e um gráfico `grafico.png`.

## Estrutura

```
├── desafio-final.ipynb   # Notebook principal (sem pandas)
├── transacoes.csv        # Dados de entrada (22 registros: 16 válidos, 6 inválidos)
├── relatorio.json        # Saída gerada pelo notebook
├── grafico.png           # Gráfico de barras gerado pelo notebook
├── analise_pandas.py     # Versão alternativa com pandas
└── README.md
```

## Requisitos

- Python 3.10+
- `matplotlib` (notebook principal — gráfico)
- `pandas` (somente para `analise_pandas.py`)

```bash
pip install matplotlib pandas
```

---

## Como executar localmente

### Notebook principal

```bash
jupyter notebook desafio-final.ipynb
```

Depois execute as células na ordem, ou use **Kernel → Restart & Run All**.

### Versão pandas (terminal)

```bash
python analise_pandas.py
```

---

## Como executar no Google Colab — célula a célula

### 1. Fazer upload dos arquivos

No painel esquerdo do Colab, clique no ícone de pasta → **Upload** e envie:

- `desafio-final.ipynb`
- `transacoes.csv`

Ou abra o notebook direto pelo menu **Arquivo → Abrir notebook → Upload**.

---

### 2. Instalar dependências

Execute esta célula antes de qualquer outra:

```python
!pip install matplotlib --quiet
```

> `csv`, `json`, `datetime` e `collections` são módulos nativos do Python — não precisam de instalação.

---

### 3. Célula 1 — Imports e constantes

```python
import csv
import json
from datetime import datetime
from collections import defaultdict

LIMITE_SUSPEITO = 10000.00
ARQUIVO_CSV = 'transacoes.csv'
ARQUIVO_JSON = 'relatorio.json'
```

Define as bibliotecas usadas e as constantes globais do projeto.

---

### 4. Célula 2 — `ler_transacoes`

```python
def ler_transacoes(caminho: str) -> list[dict]: ...
```

Abre o CSV com `csv.DictReader` e retorna uma lista de dicionários (um por linha).  
Trata `FileNotFoundError` caso o arquivo não exista — nesse caso retorna lista vazia e a execução para sem gerar arquivos de saída.

---

### 5. Célula 3 — `validar_transacao`

```python
def validar_transacao(linha: dict) -> dict | None: ...
```

Valida cada linha individualmente. Descarta e retorna `None` se:

| Campo | Regra |
|---|---|
| `id` | vazio ou não numérico |
| `cliente_id` | vazio |
| `tipo` | diferente de `credito` ou `debito` |
| `data` | formato inválido (esperado `AAAA-MM-DD`) |
| `valor` | não numérico ou menor/igual a zero |

---

### 6. Célula 4 — `gerar_relatorio`

```python
def gerar_relatorio(transacoes: list[dict]) -> dict: ...
```

Agrupa as transações válidas por mês (`AAAA-MM`) e calcula:

- Quantidade, total crédito, total débito, saldo, média, maior e menor valor
- Lista de transações suspeitas (valor ≥ `LIMITE_SUSPEITO`)
- Usa `strftime('%Y-%m')` para extrair o mês de cada `datetime`

---

### 7. Célula 5 — `exibir_relatorio`

```python
def exibir_relatorio(relatorio, total_lidas, total_validas, transacoes): ...
```

Imprime o relatório formatado no terminal, incluindo:

- Totais de linhas lidas, válidas e inválidas
- Período analisado
- Data da transação mais antiga e mais recente, e quantos dias as separam
- Métricas por mês
- Transações suspeitas por mês (ou mensagem de ausência)

---

### 8. Célula 6 — `salvar_json`

```python
def salvar_json(relatorio, caminho, total_lidas, total_validas): ...
```

Exporta `relatorio.json` com a estrutura:

```json
{
  "gerado_em": "AAAA-MM-DD",
  "total_transacoes_validas": 16,
  "total_transacoes_invalidas": 6,
  "resumo_mensal": { ... },
  "transacoes_suspeitas": [ ... ]
}
```

Usa um encoder customizado para converter objetos `datetime` em string `AAAA-MM-DD`.

---

### 9. Célula 7 — `gerar_grafico`

```python
def gerar_grafico(relatorio: dict, caminho: str) -> None: ...
```

Gera `grafico.png` com um gráfico de barras agrupadas por mês mostrando:

- **Verde** — Total crédito
- **Vermelho** — Total débito
- **Azul** — Saldo (crédito − débito)

Inclui título, rótulos nos eixos, legenda e valores anotados no topo de cada barra.

> No Colab, o `matplotlib.use('Agg')` já está configurado na célula para renderizar sem display.

---

### 10. Célula 8 — Execução principal

```python
linhas_brutas = ler_transacoes(ARQUIVO_CSV)

if linhas_brutas:
    transacoes_validas = [...]
    relatorio = gerar_relatorio(transacoes_validas)
    exibir_relatorio(relatorio, ...)
    salvar_json(relatorio, ...)
    # gerar_grafico(relatorio, 'grafico.png')
```

Orquestra todas as funções na ordem correta. Se o arquivo CSV não for encontrado, apenas a mensagem de erro é exibida e nenhum arquivo de saída é gerado.

> Para gerar o `grafico.png`, descomente a última linha (`# gerar_grafico(...)`) e execute a célula novamente.

**Após rodar esta célula, o arquivo `relatorio.json` aparece no painel de arquivos do Colab.** Se o gráfico também foi gerado, `grafico.png` aparecerá junto. Para baixar, clique com o botão direito no arquivo → **Download**.

---

## Funções implementadas

| Função | Responsabilidade |
|---|---|
| `ler_transacoes()` | Lê o CSV e retorna linhas brutas |
| `validar_transacao()` | Valida e limpa uma linha individualmente |
| `gerar_relatorio()` | Agrupa por mês e calcula métricas |
| `exibir_relatorio()` | Imprime relatório formatado no terminal |
| `salvar_json()` | Exporta `relatorio.json` estruturado |
| `gerar_grafico()` | Gera `grafico.png` com matplotlib |

## Regras atendidas

- Módulo `csv` nativo (sem pandas no notebook principal)
- `LIMITE_SUSPEITO = 10000.00` — transações acima desse valor são sinalizadas
- `try/except` em 3 pontos distintos: abertura do CSV, conversão de `data`, conversão de `valor`
- O programa nunca encerra abruptamente por dado inválido
- Saídas nomeadas exatamente `relatorio.json` e `grafico.png`
