# Desenvolvimento de Interface Gráfica para Simulação de Perda por Reflexão de Materiais Absorvedores de Radiação Eletromagnética na Banda X

Iniciação Científica no Instituto Nacional de Pesquisas Espaciais (INPE), também
apresentada como Trabalho de Graduação na FATEC.

**Autor:** Lucas Barbosa Nascimento
**Aplicação publicada:** https://lucasbnas435.pythonanywhere.com/

## Sobre

Aplicação web que recebe o arquivo `.csv` exportado pelo VNA (Vector Network
Analyzer) com a permissividade elétrica (ε) e a permeabilidade magnética (μ)
de uma amostra, medidas pelo método de transmissão/reflexão, e gera:

- os gráficos de ε', ε'', μ' e μ'' em função da frequência;
- a Perda por Reflexão (RL) para a espessura da amostra informada no arquivo;
- a RL para uma faixa de espessuras, indicando a espessura de menor RL;
- a RL para uma espessura escolhida em um slider (gráfico dinâmico).

Todos os gráficos permitem baixar os dados em `.txt` (separados por TAB).

A RL é calculada pelo modelo de camada única sobre placa metálica:

```
Zin = Z0 · √(μ/ε) · tanh(j · 2πfd/c · √(μ·ε))
RL  = −20 · log10 |(Zin − Z0) / (Zin + Z0)|   [dB],  com ε = ε' + jε'' e μ = μ' + jμ''
```

Com essa convenção de sinais, a RL resulta em valores negativos, e o mínimo da
curva indica a maior absorção (veja o comentário em
`src/models/grafico_reflection_loss.py`).

O texto completo do trabalho, a apresentação e o artigo estão na pasta `docs/`.

## Formato do arquivo de entrada

O arquivo deve ser o `.csv` exportado pelo software do VNA, sem alterações:
15 linhas de cabeçalho seguidas de 1601 pontos de medição (1616 linhas ao
todo), com as colunas `frequency, e', e'', u', u''`. Há um exemplo em
`src/static/files/exemplos/exemplo.csv`, que também pode ser baixado pela
aplicação.

## Como executar

Requer Python 3.10 ou superior (testado com 3.13).

```bash
python -m venv venv
# Windows: venv\Scripts\activate    Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # e preencha SECRET_KEY
flask --app src.app run
```

Acesse http://127.0.0.1:5000. Para o modo de depuração, use
`flask --app src.app run --debug`.

### Variáveis de ambiente

| Variável | Obrigatória | Descrição |
| --- | --- | --- |
| `SECRET_KEY` | Sim, em produção | Chave usada para assinar a sessão. Sem ela, uma chave temporária é gerada e as sessões se perdem ao reiniciar. |
| `STATIC_FOLDER_PATH` | Não | Pasta `static` alternativa (padrão: `src/static`). Caminhos relativos partem de `src/`. |
| `IDADE_MAXIMA_ARQUIVOS_HORAS` | Não | Horas até os arquivos enviados e gerados serem apagados (padrão: 24). |
| `LOG_LEVEL` | Não | Nível de log (padrão: `INFO`). |

### Implantação (PythonAnywhere)

No arquivo WSGI, importe a aplicação com `from src.app import app as application`.

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

## Estrutura

```
src/
  app.py            # create_app() e instância usada pelo servidor WSGI
  controllers/      # rotas: paginas, arquivo (upload) e graficos; sessão e erros
  models/           # leitura do arquivo do VNA e geração dos gráficos
  interfaces/       # classe base Grafico
  services/         # compactação (zip) e limpeza de arquivos antigos
  utils/            # caminhos, validação de parâmetros, unidades
  templates/, static/
tests/              # testes de modelos, rotas, serviços e utilitários
docs/               # TG, apresentação e artigo
```

## Agradecimentos

PIBIC/CNPq, Processo Nº 101700/2024-5 — Instituto Nacional de Pesquisas Espaciais.
