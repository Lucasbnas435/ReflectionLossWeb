# Desenvolvimento de Interface Gráfica para Simulação de Perda por Reflexão de Materiais Absorvedores de Radiação Eletromagnética na Banda X

[English](README.md) | **Português**

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.1-lightgrey)
![Testes](https://img.shields.io/badge/testes-pytest-green)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-yellow)

Aplicação web que transforma o arquivo de medição exportado por um **Vector
Network Analyzer (VNA)** em gráficos de permissividade/permeabilidade e em
simulações de **Perda por Reflexão (RL – Reflection Loss)** para materiais
absorvedores de radiação eletromagnética (MARE/RAM), com download dos dados.

- **Aplicação publicada:** https://lucasbnas.pythonanywhere.com/
- **DOI:** [10.21708/issn27635325.v7n1.a14204.2025](https://doi.org/10.21708/issn27635325.v7n1.a14204.2025) – se esta
  aplicação foi útil para sua pesquisa, cite nosso trabalho (veja
  [Como citar](#como-citar)).
- **Financiamento:** PIBIC/CNPq, processo nº 101700/2024-5.
- **Autor:** Lucas Barbosa Nascimento
- **Orientadora:** Profa. Dra. Divani Barbosa Gavinier (FATEC Taubaté)
- **Coorientador:** Prof. Dr. Maurício Ribeiro Baldan (INPE)
- **Contexto:** Iniciação Científica (PIBIC/CNPq) no Instituto Nacional de
  Pesquisas Espaciais (INPE), também apresentada em dezembro de 2025 como
  Trabalho de Graduação do curso de Tecnologia em Análise e Desenvolvimento de
  Sistemas da FATEC Taubaté e publicada como artigo revisado por pares na revista R4EM
  (UFERSA), 2025 –
  [doi:10.21708/issn27635325.v7n1.a14204.2025](https://doi.org/10.21708/issn27635325.v7n1.a14204.2025).
  Veja a seção [Documentação](#documentação).

<p align="center">
  <img src="docs/images/pt/rl-variable-page.png" alt="Perda por Reflexão simulada para espessuras de 1 a 5 mm com o arquivo de exemplo; o painel lateral destaca 4 mm como a espessura de menor RL" width="800">
</p>

---

## Sumário

1. [Visão geral](#visão-geral)
2. [Funcionalidades](#funcionalidades)
3. [Fundamentação científica](#fundamentação-científica)
4. [Formato do arquivo de entrada](#formato-do-arquivo-de-entrada)
5. [Como usar a aplicação](#como-usar-a-aplicação)
6. [Teste com o arquivo de exemplo](#teste-com-o-arquivo-de-exemplo)
7. [Arquivos para download](#arquivos-para-download)
8. [Primeiros passos](#primeiros-passos)
9. [Configuração](#configuração)
10. [Implantação](#implantação)
11. [Testes](#testes)
12. [Estrutura do projeto](#estrutura-do-projeto)
13. [Arquitetura](#arquitetura)
14. [Limitações](#limitações)
15. [Documentação](#documentação)
16. [Agradecimentos](#agradecimentos)
17. [Licença](#licença)

---

## Visão geral

Materiais absorvedores de radiação são caracterizados em laboratório medindo
sua **permissividade** relativa complexa (ε = ε' , ε'') e sua **permeabilidade**
relativa complexa (μ = μ' , μ'') com um VNA, pelo método de
transmissão/reflexão em guia de onda. A partir dessas propriedades é possível
simular a **Perda por Reflexão** de uma camada do material sobre uma placa
metálica para qualquer espessura, o que indica quanto da onda incidente o
material absorve em cada frequência.

Fazer isso manualmente (planilhas, scripts) é lento e sujeito a erros. Esta
aplicação permite que o pesquisador envie o `.csv` gerado pelo software do VNA
e, em poucos cliques:

- confira os metadados da medição;
- visualize ε e μ em função da frequência;
- simule a RL para a espessura medida, para uma faixa de espessuras ou para
  uma espessura escolhida de forma interativa;
- baixe cada curva plotada em arquivo de texto.

## Funcionalidades

| Funcionalidade | Descrição |
| --- | --- |
| Envio de arquivo | Aceita o `.csv` do VNA (até 2 MB), valida sua estrutura e mostra uma mensagem clara quando o arquivo não está no formato esperado. |
| Informações da amostra | Frequência de corte, comprimento do suporte da amostra (offset), distância da amostra, espessura da amostra, IFBW, potência e a banda de frequência detectada (X, Ku, K ou Ka). |
| Gráfico de μ e ε | ε', ε'', μ' e μ'' em função da frequência, lado a lado. |
| RL – espessura fixa | Curva de RL para a espessura registrada no arquivo do VNA. |
| RL – espessura variável | Uma curva de RL por espessura, da espessura inicial à final (ambas incluídas) com uma variação definida, destacando a espessura de menor RL. |
| RL – espessura dinâmica | Curva de RL para uma espessura escolhida em um slider, dentro de uma faixa definida; o gráfico é atualizado sem recarregar a página. |
| Download dos dados | Arquivos `.txt` em forma de tabela alinhada (separados por TAB) para todos os gráficos; o gráfico de espessura variável é baixado como `.zip`, com um arquivo por espessura e um arquivo com todas as curvas. |
| Arquivo de exemplo | Um arquivo real do VNA pode ser baixado na página de envio. |
| Idiomas | O site abre em inglês; o botão **EN \| PT** no cabeçalho troca para o português, e a escolha fica salva no navegador. Páginas, mensagens e os textos dentro dos gráficos seguem o idioma escolhido. |
| Página Sobre | Apresenta o projeto, como a RL é calculada, o contexto acadêmico e os autores. |

## Fundamentação científica

### Medição

As propriedades do material são medidas com um VNA acoplado a um guia de onda
retangular (no trabalho publicado, um Keysight N5232A PNA-L com guia de onda
WR-90, pertencente ao grupo MAPA – Materiais Avançados e Pesquisas
Aeroespaciais – do INPE). A amostra é colocada no porta-amostra (offset) e uma
placa metálica atrás dela reflete toda a onda incidente (modo TE10). O VNA
mede o parâmetro de espalhamento S11 (razão entre a onda
refletida e a incidente na porta 1). A partir dele, o software do VNA calcula a
permissividade e a permeabilidade relativas complexas para cada frequência. Na
Banda X (8,2 – 12,4 GHz) com 1601 pontos, a resolução é de 2,625 MHz entre os
pontos.

### Modelo de Perda por Reflexão

A Perda por Reflexão se baseia na teoria de linhas de transmissão para **uma
única camada absorvedora de espessura _d_ sobre uma placa metálica**
(equações como publicadas no artigo):

```
RL (dB) = 20 · log10 | (Z − Z0) / (Z + Z0) |                    (1)

Z = Z0 · √(μr / εr) · tanh[ j · (2π f d / c) · √(μr · εr) ]     (2)

μr = μr' − j μr''                                               (3)
εr = εr' − j εr''                                               (4)
```

| Símbolo | Significado |
| --- | --- |
| `Z` | impedância de entrada da camada sobre a placa metálica |
| `Z0` | impedância característica do cabo de medição, 50 Ω (especificação do VNA) |
| `εr`, `μr` | permissividade e permeabilidade relativas complexas medidas pelo VNA |
| `f` | frequência da onda incidente (Hz), convertida a partir da unidade do arquivo do VNA |
| `d` | espessura da camada (m), informada em mm |
| `c` | velocidade da luz no vácuo, 2,998 × 10⁸ m/s |

Como interpretar os resultados:

- os valores de RL são **negativos** (em dB);
- quanto **mais negativa** a RL, **menos** é refletido e **mais** o material
  absorve;
- o mínimo (vale) de uma curva indica a frequência de máxima absorção. Como
  referência, RL = −10 dB significa que cerca de 90% da potência incidente é
  absorvida, e RL = −20 dB, cerca de 99%.

Como a frequência e a espessura aparecem multiplicadas dentro da tangente
hiperbólica, **alterar a espessura desloca o pico de absorção**: camadas mais
espessas levam o vale para frequências mais baixas. Por isso a aplicação
permite variar a espessura para encontrar a ideal antes de fabricar as
amostras (o cancelamento por um quarto de onda também ocorre em múltiplos
ímpares, n = 1, 3, 5, …, da espessura ideal).

### Nota de implementação: convenção de sinais

O VNA exporta ε'' e μ'' como números positivos. O código
(`src/models/reflection_loss_graph.py`) monta `εr = ε' + jε''` e
`μr = μ' + jμ''` e calcula `RL = −20 · log10 |(Z − Z0)/(Z + Z0)|`. Usar os
complexos conjugados de εr e μr torna `|(Z − Z0)/(Z + Z0)|` exatamente o
inverso do valor obtido com as equações (3) e (4), então o resultado é
**idêntico** ao da equação (1). Essa equivalência está documentada no código e
protegida por um teste de regressão.

### Validação

Conforme descrito no artigo, os resultados desta ferramenta foram comparados
com o software comercial de simulação eletromagnética 3D **FEKO (Altair)**
para uma amostra de ferrocarbonila (70% em massa em matriz de silicone) sobre
placa metálica, com 2,00 mm (espessura medida) e 2,77 mm (espessura otimizada
com a ferramenta), com excelente concordância. Para essa amostra, o artigo
relata:

- espessura variável (1 a 5 mm, passo de 0,5 mm): melhor curva em **3 mm**,
  com RL mínima de cerca de **−14 dB em 9,7 GHz**;
- espessura dinâmica (2,5 a 3,5 mm): RL mínima de **−15,4 dB em 9,57 GHz**
  para **2,77 mm**.

### Bandas de frequência

A banda exibida na tela de informações é detectada a partir da primeira e da
última frequência medidas (em GHz):

| Banda | Faixa |
| --- | --- |
| X | 8 – 12,4 GHz |
| Ku | 12,4 – 18 GHz |
| K | 18 – 26 GHz |
| Ka | 26 – 40 GHz |

Qualquer outra faixa é exibida como "Não reconhecida" ("Not recognized" em inglês).

## Formato do arquivo de entrada

A aplicação lê o `.csv` **exatamente como exportado pelo software do VNA**
(Transmission Line and Free Space Method, Agilent/Keysight). A estrutura é
fixa:

- 15 linhas de cabeçalho;
- 1601 pontos de medição (linhas 16 a 1616);
- uma linha em branco no final;
- 5 colunas por ponto: `frequency, e', e'', u', u''`.

Exemplo (`src/static/files/examples/example.csv`):

```text
Transmission Line And Free Space Method 15.1.16021801
Agilent Technologies,N5230C,MY49000690,A.09.42.22

Ch 1
Ports:, 1 & 2
Measurement Model:, Reflection/Transmission Mu and Epsilon
Sample Holder Type:, Waveguide
Cutoff Frequency:, 6.560010 GHz
Sample Holder Length:, 9.700000 mm
Distance to Sample:, 0.000000 mm
Sample Thickness:, 2.300000 mm
IFBW:, 300.000000 Hz
Power:, 0.000000 dBm
Date:,"Friday, January 01, 1988 03:02:12"
frequency(GHz),e',e'',u',u''
         8.2000,   3.8805,   0.1022,   1.0293,   0.0095
         8.2026,   3.8779,   0.1004,   1.0388,   0.0136
...
```

Quando o arquivo não segue essa estrutura (número de linhas diferente,
cabeçalho de colunas diferente, valores do cabeçalho ilegíveis, unidade de
frequência não suportada ou linha de dados sem 5 números), o envio é recusado
com uma mensagem que aponta o problema (por exemplo, "Linha 18 do arquivo não
contém os 5 valores numéricos esperados.") e o arquivo é descartado. As
unidades de frequência suportadas são Hz, kHz, MHz e GHz. Arquivos com outra
extensão ou maiores que 2 MB (um arquivo do VNA tem cerca de 80 KB) também são
recusados com uma mensagem.

## Como usar a aplicação

1. **Início** – mostra o formato esperado do arquivo, um link para baixar o
   arquivo de exemplo e o botão **Iniciar análise**. O
   link **Sobre** no cabeçalho apresenta o projeto e seus autores, e o botão
   **EN | PT** troca o idioma (a página atual e seus parâmetros são mantidos).
2. **Envio** (`/upload`) – selecione o `.csv` do VNA e envie. Um
   arquivo de exemplo pode ser baixado nesta página.
3. **Informações** (`/information`) – confira os metadados da amostra e escolha
   qualquer um dos quatro gráficos, cada um em seu próprio cartão (gere apenas
   os que precisar, na ordem que preferir; toda página de gráfico tem o botão
   "Retornar ao menu"):
   - **Permeabilidade e permissividade:** permissividade e permeabilidade em função da
     frequência.
   - **RL com espessura fixa:** usa a espessura informada no arquivo.
     Se essa espessura estiver fora do intervalo aceito (0 ou acima de
     100 mm), a página avisa e sugere os gráficos de espessura variável e
     dinâmica.
   - **RL com espessura variável:** informe a espessura inicial, a final
     e a variação (mm). As curvas vão da inicial à final, ambas incluídas; se a
     final não for múltipla da variação, ela é acrescentada como última curva
     (ex.: de 1 a 2,5 mm com variação 1 → 1,0, 2,0 e 2,5 mm). A página mostra a
     espessura cuja curva atinge a menor RL.
   - **RL dinâmica:** informe a espessura mínima e a máxima e mova o
     slider (resolução de 0,001 mm). Ao soltar o slider, apenas a imagem do
     gráfico é atualizada, sem recarregar a página; a mínima e a máxima também
     podem ser alteradas na mesma página. O endereço da página guarda a
     espessura escolhida, para que ela possa ser recarregada ou compartilhada.
4. Em qualquer página de gráfico, **"Baixar dados do gráfico"** baixa os dados
   plotados e **"Baixar imagem"** salva o gráfico em PNG de 2000×1000 (para
   relatórios e artigos), com o mesmo nome do arquivo de dados (ex.:
   `sample_rl_2.3_mm.png`).

Regras de entrada (valores inválidos voltam para a tela de informações com uma
mensagem):

- as espessuras devem ser maiores que 0 e no máximo 100 mm;
- a espessura inicial/mínima deve ser menor que a final/máxima;
- a variação deve ser maior que 0;
- o gráfico de espessura variável é limitado a 50 curvas;
- vírgula decimal é aceita (`1,5` = `1.5`).

Os dados de cada envio são mantidos por 24 horas por padrão. Depois disso, o
usuário é orientado a enviar o arquivo novamente.

### Capturas de tela

Feitas com o arquivo de exemplo (veja a próxima seção).

| Início | Envio |
| --- | --- |
| ![Página inicial com o botão Iniciar análise e o formato esperado do arquivo](docs/images/pt/home.png) | ![Página de envio com o desenho da medição e o seletor de arquivo](docs/images/pt/upload.png) |
| **Informações** | **RL dinâmica** |
| ![Página de informações com os metadados da amostra e um cartão por gráfico](docs/images/pt/information.png) | ![Página de RL dinâmica com o controle de espessura em 4 mm](docs/images/pt/rl-dynamic-page.png) |

## Teste com o arquivo de exemplo

Um arquivo real de medição do VNA acompanha a aplicação, para que qualquer
pessoa possa testá-la sem ter uma medição própria:

- **No site:** na página inicial, use o link "Baixar um arquivo de exemplo" (a
  página de envio também tem um) ou baixe
  diretamente em
  https://lucasbnas.pythonanywhere.com/example-file.
- **No repositório:**
  [`src/static/files/examples/example.csv`](src/static/files/examples/example.csv)
  (o mesmo arquivo é usado pelos testes automatizados).

Ele foi exportado por um VNA Agilent N5230C com o software *Transmission Line
and Free Space Method* (guia de onda, modelo Reflection/Transmission Mu and
Epsilon), na Banda X de 8,2 a 12,4 GHz com 1601 pontos, para uma amostra de
2,3 mm.

Envie o arquivo e compare com os resultados esperados:

| Etapa | Entrada | Resultado esperado |
| --- | --- | --- |
| Informações | – | Frequência de corte 6.56001 GHz, comprimento do suporte 9.7 mm, distância da amostra 0.0 mm, espessura 2.3 mm, IFBW 300.0 Hz, potência 0.0 dBm, banda "Banda X" ("X band" em inglês) |
| μ e ε | – | ε' em torno de 3,9 e ε'' em torno de 0,1; μ' em torno de 1,0 e μ'' próximo de 0 |
| RL – espessura fixa | 2,3 mm (do arquivo) | RL mínima de cerca de −0,79 dB em 10,83 GHz |
| RL – espessura variável | 1 a 5 mm, variação de 1 mm (valores sugeridos) | 5 curvas; menor RL com **4 mm** (cerca de −1,75 dB em 10,83 GHz) |
| RL – espessura dinâmica | mínima 1 mm, máxima 5 mm | O vale se aprofunda até cerca de 3,5 mm e fica mais raso depois disso |

Gráficos exportados com o botão **Baixar imagem** para este arquivo:

![ε', ε'', μ' e μ'' da amostra de exemplo em função da frequência](docs/images/pt/mu-epsilon-graph.png)

![Perda por Reflexão da amostra de exemplo para espessuras de 1 a 5 mm](docs/images/pt/rl-1-5mm-graph.png)

Esta amostra tem baixas perdas (ε'' e μ'' pequenos), por isso sua RL fica
acima de −2 dB nessa faixa de espessuras: ela serve para verificar que a
ferramenta funciona, mas não é um exemplo de bom absorvedor. Para um material
de alto desempenho, veja o estudo de caso com ferrocarbonila do artigo, que
chega a cerca de −15 dB (veja [Validação](#validação)).

## Arquivos para download

Todos os arquivos são texto UTF-8 em forma de tabela: as colunas são separadas
por TAB e completadas com espaços, então o cabeçalho fica alinhado com os
valores em qualquer editor de texto, e planilhas, Origin e NumPy continuam lendo
um valor por coluna.

Os arquivos baixados recebem o nome do arquivo enviado (por exemplo,
`amostra.csv` → `amostra_rl_2.3_mm.txt`). Quando o nome enviado é vazio, usa-se
`sample`.

**μ e ε** – `<arquivo>_mu_epsilon.txt` (valores exatamente como medidos pelo VNA):

```text
 Frequency(GHz)              e'             e''             mu'            mu''
         8.2000          3.8805          0.1022          1.0293          0.0095
         8.2026          3.8779          0.1004          1.0388          0.0136
```

**RL, espessura fixa ou dinâmica** – `<arquivo>_rl_<espessura>_mm.txt`:

```text
 Frequency(GHz)          RL(dB)
       8.200000       -0.138910
       8.202600       -0.175641
```

**RL, espessura variável** – `<arquivo>_rl_<inicial>-<final>_mm.zip` com um arquivo `<espessura>_mm.txt`
por espessura (mesmo formato acima) e o `all_curves.txt` com todas as curvas:

```text
 Frequency(GHz)           1.0mm           2.0mm           3.0mm
       8.200000       -0.033141       -0.101860       -0.283081
       8.202600       -0.046006       -0.131774       -0.340373
```

## Primeiros passos

### Pré-requisitos

- Python 3.10 ou superior (testado com Python 3.13)
- pip

### Instalação

```bash
git clone https://github.com/Lucasbnas435/ReflectionLossWeb.git
cd ReflectionLossWeb
python -m venv venv
```

Ative o ambiente virtual:

```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# Linux / macOS
source venv/bin/activate
```

Instale as dependências e crie o arquivo de configuração:

```bash
pip install -r requirements.txt
cp .env.example .env      # Windows: copy .env.example .env
```

Edite o `.env` e defina `SECRET_KEY` com um valor aleatório longo, por exemplo
a saída de `python -c "import secrets; print(secrets.token_hex(32))"`.

### Execução

```bash
flask --app src.app run
```

Acesse http://127.0.0.1:5000. Para recarregamento automático e depurador
durante o desenvolvimento:

```bash
flask --app src.app run --debug
```

Execute os comandos a partir da raiz do repositório, pois o código importa o
pacote `src`.

### Execução com Docker

O repositório inclui um `Dockerfile` e um `docker-compose.yml`, de modo que a
aplicação pode rodar sem instalar o Python. Requer o
[Docker](https://docs.docker.com/get-docker/) com o Docker Compose.

```bash
git clone https://github.com/Lucasbnas435/ReflectionLossWeb.git
cd ReflectionLossWeb
cp .env.example .env      # Windows: copy .env.example .env
# edite o .env e defina SECRET_KEY
docker compose up -d --build
```

Acesse http://127.0.0.1:8000. Comandos úteis:

```bash
docker compose logs -f      # acompanhar os logs
docker compose down         # parar e remover o container
PORT=8080 docker compose up -d   # publicar em outra porta do host
```

Sem o Compose:

```bash
docker build -t reflection-loss-web .
docker run -d -p 8000:8000 -e SECRET_KEY=<sua-chave> reflection-loss-web
```

Sobre a imagem:

- baseada em `python:3.13-slim`, servida pelo **Gunicorn** (2 workers × 4
  threads por padrão, iniciado com `--preload` para que todos os workers
  compartilhem a mesma configuração);
- roda com um usuário sem privilégios, com permissão de escrita apenas na
  pasta de dados (`instance/data`);
- tem verificação de saúde (health check) em `/`;
- o Compose não inicia sem a `SECRET_KEY`;
- os dados de cada envio ficam dentro do container e são apagados após 24
  horas, então não é necessário volume.

## Configuração

As configurações são lidas de variáveis de ambiente ou de um arquivo `.env` na
raiz do repositório.

| Variável | Obrigatória | Padrão | Descrição |
| --- | --- | --- | --- |
| `SECRET_KEY` | Sim, em produção | chave temporária aleatória | Assina o cookie de sessão. Sem ela, uma chave temporária é gerada e as sessões se perdem sempre que o servidor reinicia. |
| `DATA_FOLDER_PATH` | Não | `instance/data` | Pasta dos dados enviados (fora de `static/`, para não ficarem acessíveis por URL). Caminhos relativos partem da raiz do repositório. |
| `FILE_MAX_AGE_HOURS` | Não | `24` | Horas após as quais os dados enviados são apagados. |
| `SESSION_COOKIE_SECURE` | Não | desligado | Defina `1` em produção com HTTPS para o cookie de sessão só trafegar por HTTPS. |
| `STATIC_FOLDER_PATH` | Não | `src/static` | Pasta static alternativa (CSS, JavaScript, imagens e o arquivo de exemplo). Caminhos relativos partem de `src/`. |
| `LOG_LEVEL` | Não | `INFO` | Nível de log (`DEBUG`, `INFO`, `WARNING`, …). |
| `FLASK_DEBUG` | Não | desligado | Defina `1` para o modo de depuração ao executar `python -m src.app` (com `flask run`, use `--debug`). |
| `PORT` | Não | `8000` | Apenas Docker: porta publicada pelo Compose no host (dentro do container, porta do Gunicorn). |
| `GUNICORN_WORKERS` | Não | `2` | Apenas Docker: número de processos (workers) do Gunicorn. |
| `GUNICORN_THREADS` | Não | `4` | Apenas Docker: threads por worker do Gunicorn. |

As versões das dependências estão fixadas em `requirements.txt`, e o
`requirements-dev.txt` acrescenta as ferramentas de teste, lint e
verificação de tipos (pytest, Ruff e mypy).

## Implantação

A aplicação roda em qualquer servidor WSGI.

### PythonAnywhere

No PythonAnywhere, o código fica num clone deste repositório, e publicar uma
nova versão é rodar um único comando: não é preciso enviar arquivos um a um.
Nos comandos abaixo, troque `<usuario>` pelo seu usuário do PythonAnywhere.

#### Primeira configuração

Num console **Bash** (aba *Consoles*):

1. Clone o repositório. Se já existir uma pasta `ReflectionLossWeb` montada à
   mão, renomeie-a antes, para manter uma cópia até a nova versão estar no ar:

   ```bash
   mv ~/ReflectionLossWeb ~/ReflectionLossWeb_old   # só se a pasta já existir
   git clone https://github.com/Lucasbnas435/ReflectionLossWeb.git ~/ReflectionLossWeb
   ```

2. Crie o virtualenv e instale as dependências:

   ```bash
   mkvirtualenv --python=python3.10 reflectionloss
   pip install -r ~/ReflectionLossWeb/requirements.txt
   ```

3. Crie o `.env`. Reaproveitar o da pasta antiga mantém a mesma `SECRET_KEY`
   (as sessões abertas continuam válidas); a linha `STATIC_FOLDER_PATH`, se
   existir, deve ser removida, pois apontaria para a pasta antiga:

   ```bash
   cp ~/ReflectionLossWeb_old/.env ~/ReflectionLossWeb/.env
   sed -i '/^STATIC_FOLDER_PATH/d' ~/ReflectionLossWeb/.env
   echo "SESSION_COOKIE_SECURE=1" >> ~/ReflectionLossWeb/.env
   ```

   Sem um `.env` antigo, gere uma chave nova:

   ```bash
   python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > ~/ReflectionLossWeb/.env
   echo "SESSION_COOKIE_SECURE=1" >> ~/ReflectionLossWeb/.env
   ```

Na aba **Web**:

4. Em *Code*, defina *Source code* e *Working directory* como
   `/home/<usuario>/ReflectionLossWeb`.
5. Em *Virtualenv*, informe `/home/<usuario>/.virtualenvs/reflectionloss` e
   confira se a *Python version* é a mesma do virtualenv (3.10).
6. Abra o *WSGI configuration file* (link em *Code*) e substitua todo o
   conteúdo por:

   ```python
   import sys

   project_folder = "/home/<usuario>/ReflectionLossWeb"
   if project_folder not in sys.path:
       sys.path.insert(0, project_folder)

   from src.app import app as application  # noqa: E402
   ```

7. Em *Static files*, a URL `/static/` deve apontar para
   `/home/<usuario>/ReflectionLossWeb/src/static` (edite a entrada antiga, se
   ela apontar para a pasta montada à mão).
8. Clique em **Reload** e teste o site. Depois de confirmar que está tudo
   certo, a pasta antiga pode ser apagada: `rm -rf ~/ReflectionLossWeb_old`.

A pasta de dados (`instance/data`) é criada automaticamente.

#### Publicar uma nova versão

Depois que as mudanças estiverem no branch `main` do GitHub, rode num console
Bash do PythonAnywhere:

```bash
~/ReflectionLossWeb/scripts/deploy_pythonanywhere.sh
```

O script (`scripts/deploy_pythonanywhere.sh`):

1. baixa o `main` do GitHub (`git pull --ff-only`);
2. instala as dependências, se o `requirements.txt` mudou;
3. confere se a aplicação carrega sem erro;
4. recarrega o site, tocando o arquivo WSGI.

Se a aplicação não carregar, o script para com uma mensagem de erro e não
recarrega o site, que continua com a versão que já estava no ar. Se o
virtualenv ou o arquivo WSGI tiverem outro nome, informe-os nas variáveis
`VIRTUALENV` e `WSGI_FILE` (ex.:
`VIRTUALENV=~/.virtualenvs/outro ~/ReflectionLossWeb/scripts/deploy_pythonanywhere.sh`).

Não edite arquivos do projeto diretamente no PythonAnywhere: as mudanças
devem passar pelo GitHub, senão o `git pull` recusa a atualização. Para
descartar edições feitas lá, use `git -C ~/ReflectionLossWeb checkout -- .`.

### Outros servidores

O PythonAnywhere não executa containers, então a implantação acima continua
sendo a recomendada nele. Em hospedagens que executam containers (uma VPS, um
servidor do laboratório, Render, Fly.io, Railway, …), use a imagem Docker
descrita em [Execução com Docker](#execução-com-docker). Em outros servidores
Linux sem Docker, execute `pip install gunicorn` e
`gunicorn "src.app:app" --preload`.

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

A suíte (pytest, configurado em `pytest.ini`) roda em pastas temporárias e
cobre:

- **Modelos:** leitura e validação do arquivo do VNA, geração do txt, todas as
  classes de gráfico, cálculo da RL e conversão de unidade de frequência.
- **Regressão da RL:** valores e mínimos de RL do arquivo de exemplo para 1,0,
  2,3 e 4,0 mm, que não podem mudar com refatorações
  (`tests/models/test_rl_regression.py`).
- **Rotas:** envio (válido, inválido, CSRF), redirecionamentos sem arquivo
  enviado ou após os dados expirarem, todos os gráficos e downloads, conteúdo
  do zip, validação de entrada e erros HTTP.
- **Serviços e utilitários:** limpeza de arquivos antigos, validação de
  entrada, sequência de espessuras e resolução de caminhos.
- **Segurança:** limite de tamanho do envio, cabeçalhos de segurança e cookie
  de sessão.

**Testes no navegador (opcionais).** `tests/e2e` usa o Playwright para enviar o
arquivo de exemplo, mover o slider (verificando que a página não recarrega) e
conferir que todas as páginas de gráfico carregam e cabem na tela em 1366×768 e
390×844. Eles não rodam por padrão:

```bash
pip install playwright
playwright install chromium
pytest -m e2e      # E2E_BROWSER_CHANNEL=msedge usa um Edge já instalado
```

**Lint, formatação e verificação de tipos** usam o
[Ruff](https://docs.astral.sh/ruff/) e o [mypy](https://mypy.readthedocs.io/)
em modo estrito, ambos configurados no `pyproject.toml`:

```bash
ruff check src tests
ruff format src tests
mypy
```

**Integração contínua.** `.github/workflows/ci.yml` roda o Ruff, o mypy e o pytest no
Python 3.10 e 3.13, os testes no navegador, e constrói e inicia a imagem Docker
a cada push na `main` e em todo pull request.

**Traduções.** Os textos são escritos em inglês no código e nos templates
(marcados com `_()`), e as traduções para o português ficam em
`src/translations/pt/LC_MESSAGES/messages.po`; o `messages.mo` compilado é
versionado, então a implantação não precisa de passo extra. Depois de
acrescentar ou alterar textos:

```bash
pybabel extract -F babel.cfg -k lazy_gettext -k _ --no-location --sort-output -o src/translations/messages.pot .
pybabel update -i src/translations/messages.pot -d src/translations -l pt --no-fuzzy-matching
pybabel compile -d src/translations
```

Traduza as entradas novas do `.po` (por exemplo, com o
[Poedit](https://poedit.net/)) entre o `update` e o `compile`. Um teste falha
se algum texto ficar sem tradução para o português ou se o `.mo` estiver
desatualizado.

## Estrutura do projeto

```text
ReflectionLossWeb/
├── docs/                         # TG, apresentação e artigo (PDF)
│   └── images/en, images/pt      # capturas de tela e gráficos do README
├── src/
│   ├── app.py                    # create_app() e a instância "app" do WSGI
│   ├── exceptions.py             # InvalidVnaFileError, InvalidParameterError
│   ├── i18n.py                   # idiomas (EN padrão, PT), cookie e botão
│   ├── controllers/
│   │   ├── pages.py              # /, /about e /information
│   │   ├── upload.py             # envio e download do arquivo de exemplo
│   │   ├── graphs.py             # todas as rotas de gráficos e downloads
│   │   ├── session_data.py       # acesso à sessão e exigência de arquivo enviado
│   │   └── errors.py             # tratamento de erros
│   ├── forms/upload_file_form.py # formulário de envio (Flask-WTF)
│   ├── models/
│   │   ├── vna_data.py           # leitura e validação do arquivo do VNA
│   │   ├── graph.py              # classe base Graph (PNG e downloads em memória)
│   │   ├── mu_epsilon_graph.py
│   │   ├── reflection_loss_graph.py   # cálculo da RL e plotagem comum
│   │   ├── fixed_thickness_graph.py
│   │   ├── variable_thickness_graph.py
│   │   └── dynamic_thickness_graph.py
│   ├── services/
│   │   ├── zip_service.py        # monta em memória o zip da espessura variável
│   │   └── cleanup_service.py    # apaga os dados enviados antigos
│   ├── utils/
│   │   ├── paths.py              # fonte única dos caminhos de arquivos
│   │   ├── thicknesses.py        # sequência de espessuras (final incluída)
│   │   ├── validation.py         # validação dos dados informados
│   │   ├── units.py              # fatores das unidades de frequência
│   │   └── identifiers.py        # identificadores dos envios (UUID)
│   ├── templates/                # páginas Jinja2 (as de gráfico estendem base_graph.html)
│   ├── translations/             # catálogo em português (messages.po e .mo compilado)
│   └── static/                   # apenas arquivos públicos
│       ├── css/, images/         # estilos, logotipos e favicon
│       ├── fonts/                # fonte Inter (woff2) e sua licença
│       ├── js/dynamic_graph.js   # atualiza o gráfico dinâmico sem recarregar
│       └── files/examples/       # arquivo de exemplo do VNA
├── instance/data/                # dados enviados (criada em execução, fora do Git)
├── scripts/deploy_pythonanywhere.sh   # publica no PythonAnywhere a versão mais recente do main
├── tests/                        # suíte pytest (models, controllers, services, utils, e2e)
├── .github/workflows/ci.yml      # integração contínua
├── .dockerignore
├── .env.example
├── Dockerfile                    # imagem de produção (Gunicorn)
├── docker-compose.yml
├── LICENSE                       # Licença MIT
├── babel.cfg                     # onde o pybabel procura os textos a traduzir
├── stubs/                        # tipos do Flask-Babel (usados pelo mypy)
├── pyproject.toml                # configuração do Ruff e do mypy
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

## Arquitetura

### Fluxo das requisições

```text
envio (.csv) ──► VnaData: valida + lê cabeçalho + grava .txt (5 colunas)
                     │
                     ▼
            sessão: id do arquivo + metadados
                     │
     ┌───────────────┼──────────────────┬────────────────────┐
     ▼               ▼                  ▼                    ▼
MuEpsilonGraph   FixedThickness     VariableThickness   DynamicThickness
                 Graph              Graph               Graph
     │               │                  │                    │
     └──── imagens PNG e downloads .txt / .zip gerados em memória
```

### Rotas

| Método | URL | Descrição |
| --- | --- | --- |
| GET | `/` | Página inicial |
| GET, POST | `/upload` | Formulário de envio |
| GET | `/example-file` | Arquivo de exemplo do VNA |
| GET | `/favicon.ico` | Ícone do site |
| GET | `/about` | Sobre o projeto e seus autores |
| GET | `/information` | Informações da amostra e opções de gráfico |
| GET | `/graph/mu-epsilon` | Gráfico de μ e ε |
| GET | `/graph/mu-epsilon/image` | Imagem (PNG) do gráfico de μ e ε |
| GET | `/graph/mu-epsilon/download` | Dados de μ e ε |
| GET | `/graph/rl-fixed-thickness` | RL, espessura fixa |
| GET | `/graph/rl-fixed-thickness/image` | Imagem (PNG) do gráfico, espessura fixa |
| GET | `/graph/rl-fixed-thickness/download` | Dados da RL, espessura fixa |
| GET | `/graph/rl-variable-thickness?start=&end=&step=` | RL, espessura variável |
| GET | `/graph/rl-variable-thickness/image?start=&end=&step=` | Imagem (PNG) do gráfico, espessura variável |
| GET | `/graph/rl-variable-thickness/download?start=&end=&step=` | Zip com as curvas |
| GET | `/graph/rl-dynamic-thickness?slider_min=&slider_max=&thickness=` | RL, espessura dinâmica |
| GET | `/graph/rl-dynamic-thickness/image?slider_min=&slider_max=&thickness=` | Imagem (PNG) do gráfico, também usada para atualizá-lo sem recarregar |
| GET | `/graph/rl-dynamic-thickness/download?thickness=` | Dados da RL, espessura dinâmica |

### Evolução desde o TG

O diagrama de componentes do TG (Figura 6) mostra a estrutura original, com um
controller por rota. Desde então o código foi refatorado, mantendo as mesmas
camadas MVC; depois, os nomes e as URLs foram traduzidos para o inglês:

| No TG | Atualmente |
| --- | --- |
| 12 controllers (`home`, `informacoes`, `enviar_arquivo`, `baixar_arquivo_exemplo`, `plotar_*`, `baixar_*`) | 3 blueprints: `pages`, `upload` e `graphs`, além de `session_data` e `errors` |
| Models `dados_vna`, `grafico_*`, `grafico_reflection_loss` | Os mesmos models (agora `vna_data` e `*_graph`), com classe base comum e cálculo da RL vetorizado |
| Views `base`, `home`, `tela_*`, `grafico_*` | Os mesmos templates, com nomes em inglês (`upload`, `information`, `error`, `*_graph`) |
| Gráficos devolvidos para a página (diagrama de sequência) | Gráficos gerados em memória e servidos por uma rota de imagem para cada gráfico |

### Decisões de projeto

- **Idiomas:** Flask-Babel. O idioma vem do `?lang=` (usado pelo botão do
  cabeçalho, que também o grava no cookie `lang`), depois desse cookie, e o
  padrão é o inglês. As imagens dos gráficos são geradas no idioma da
  requisição; o script do slider recebe seus textos traduzidos por atributos
  `data-`. Os arquivos baixados usam os mesmos cabeçalhos e nomes em
  inglês nos dois idiomas, e os números usam ponto. A banda é guardada como código (`X`, `Ku`…) e
  nomeada na exibição, então trocar de idioma depois do envio também funciona.

- **Application factory:** `create_app()` configura o logging, a chave
  secreta, a proteção CSRF (Flask-WTF), as pastas e os blueprints;
  `src.app:app` é a instância usada pelo servidor WSGI.
- **Arquivo do VNA:** `VnaData.process()` lê o CSV uma única vez, valida
  a estrutura fixa, grava o `.txt` de dados e devolve os metadados da medição
  num dataclass tipado `VnaMetadata` (a banda é calculada a partir dele).
- **Modelos:** `Graph` (`src/models/graph.py`) fornece o construtor e a
  leitura do txt (NumPy). Os parâmetros específicos de cada gráfico são
  passados no construtor, então todos os gráficos expõem `generate_png()` e
  `generate_download()` com a mesma assinatura. `ReflectionLossGraph` concentra
  o cálculo vetorizado da RL e o código comum de plotagem e exportação.
- **Plotagem:** API orientada a objetos do Matplotlib (`Figure`, sem
  `pyplot`), segura com várias threads e sem vazamento de figuras. Imagens e
  downloads são gerados em memória; as imagens são servidas com
  `Cache-Control: no-store`, já que a mesma URL mostra um gráfico diferente
  para cada arquivo enviado. Toda rota de imagem aceita `?scale=1` ou `1.5`,
  e as páginas listam as duas versões no `srcset`: telas de alta densidade
  (ex.: Windows em 150%) recebem uma imagem nítida de 1500×750, e telas comuns
  continuam com a de 1000×500; o navegador pede só uma delas. A versão 2x
  ficou de fora da página porque quase dobra o tempo de geração no servidor. O
  botão "Baixar imagem" acrescenta `?download=1`, que gera um PNG 2x
  (2000×1000) só quando clicado e o envia como arquivo. As curvas usam linhas
  finas (1 pt), já
  que cada uma tem 1601 pontos medidos com ruído.
- **Páginas:** as quatro páginas de gráfico estendem `base_graph.html`:
  gráfico e painel de controles lado a lado em telas largas, painel fixo
  embaixo em telas estreitas.
- **Gráfico dinâmico:** `src/static/js/dynamic_graph.js` pede apenas o novo
  PNG a `/graph/rl-dynamic-thickness/image` (gerado em memória, sem gravar
  em disco) e troca a imagem, atualizando o link de download e o endereço da
  página. Sem JavaScript, o formulário continua funcionando com recarregamento.
- **Sessão:** um cookie assinado guarda apenas o identificador do arquivo e os
  metadados exibidos na tela de informações; os caminhos são derivados do
  identificador, e os parâmetros dos gráficos vão na query string.
- **Erros:** arquivos inválidos do VNA exibem uma página de erro explicativa
  (HTTP 400); parâmetros inválidos voltam para a tela de informações com uma
  mensagem; erros HTTP mantêm o código (404, 405…); erros inesperados são
  registrados no log com o traceback.
- **Armazenamento:** só o `.txt` de dados de cada envio fica em disco, em
  `instance/data` (fora de `static/`), com o nome de um UUID; o CSV enviado é
  apagado logo após a conversão, e os dados são apagados após
  `FILE_MAX_AGE_HOURS` (verificado a cada envio).
- **Segurança:** proteção CSRF, limite de 2 MB no envio, cookie de sessão com
  `HttpOnly`, `SameSite=Lax` e `Secure` opcional, e cabeçalhos
  Content-Security-Policy (só a própria origem), `X-Content-Type-Options`,
  `X-Frame-Options` e `Referrer-Policy`.

## Limitações

- Só é suportada a estrutura de arquivo exportada pelo software do VNA (1601
  pontos, cabeçalho fixo); arquivos editados ou em outro formato são recusados.
- O modelo de RL cobre **uma única camada** sobre placa metálica; absorvedores
  multicamadas não são simulados.
- Os dados enviados são temporários (24 horas por padrão) e não estão
  vinculados a contas de usuário.
- A interface está disponível em inglês e português; os arquivos baixados
  usam cabeçalhos em inglês nos dois idiomas.

## Documentação

A pasta `docs/` contém os documentos acadêmicos que descrevem o projeto em
detalhes (em português):

- [**Trabalho de Graduação (TG)**](docs/TG%20Lucas%20Nascimento.pdf) –
  *Desenvolvimento de Interface Gráfica para Simulação de Perda por Reflexão de
  Materiais Absorvedores de Radiação Eletromagnética*, FATEC Taubaté, Tecnologia
  em Análise e Desenvolvimento de Sistemas, 9 de dezembro de 2025 (33 páginas).
  Aborda a motivação, a medição no VNA, as equações da RL, a arquitetura MVC,
  os requisitos, os diagramas UML (caso de uso, sequência e componentes) e
  todas as telas da aplicação.
- [**Apresentação do TG**](docs/Apresentacao%20TG2%20-%20Lucas%20Nascimento.pdf) –
  slides da defesa do TG (43 slides).
- [**Artigo científico**](docs/Artigo%20UFERSA.pdf) – publicado na R4EM
  (UFERSA), 2025 (12 páginas). Descreve a ferramenta, um estudo de caso com
  ferrocarbonila e a validação com o FEKO.

### Como citar

> Gavinier, D. B.; Nascimento, L. B.; Alves, G. R. L.; Lopes, B. H. K.;
> Matsushima, J. T.; Baldan, M. R. Interface gráfica para simulação da perda
> por reflexão de materiais absorvedores de radiação eletromagnética.
> *R4EM – Revista Eletrônica de Engenharia Elétrica e Engenharia Mecânica*
> (UFERSA), v. 7, n. 1, p. 25–36, 2025.
> DOI: [10.21708/issn27635325.v7n1.a14204.2025](https://doi.org/10.21708/issn27635325.v7n1.a14204.2025)

## Agradecimentos

- **PIBIC/CNPq**, processo nº 101700/2024-5, no **Instituto Nacional de
  Pesquisas Espaciais (INPE)**.
- **FATEC Taubaté / Centro Paula Souza**, onde este trabalho foi o Trabalho de
  Graduação.
- **Altair**, pelo uso do FEKO® na validação dos resultados.
- Os coautores do artigo listados em [Como citar](#como-citar).

## Licença

Este projeto é distribuído sob a [Licença MIT](LICENSE). O código pode ser
usado, modificado e redistribuído, desde que o aviso de copyright seja mantido.
Se a aplicação ajudar na sua pesquisa, cite também o artigo (veja
[Como citar](#como-citar)).

O site usa a fonte [Inter](https://github.com/rsms/inter), servida a partir de
`src/static/fonts/` sob a SIL Open Font License 1.1
([`OFL.txt`](src/static/fonts/OFL.txt)).
