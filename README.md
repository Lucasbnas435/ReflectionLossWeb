# Graphical Interface for Simulating the Reflection Loss of Electromagnetic Radiation Absorbing Materials in the X-Band

**English** | [Português](README.pt-BR.md)

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.1-lightgrey)
![Tests](https://img.shields.io/badge/tests-pytest-green)

A web application that turns the measurement file exported by a **Vector Network
Analyzer (VNA)** into permittivity/permeability graphs and **Reflection Loss
(RL)** simulations for radar absorbing materials (RAM), with downloadable data.

- **Live application:** https://lucasbnas435.pythonanywhere.com/
- **Author:** Lucas Barbosa Nascimento
- **Advisor:** Profa. Dra. Divani Barbosa Gavinier (FATEC Taubaté)
- **Co-advisor:** Prof. Dr. Maurício Ribeiro Baldan (INPE)
- **Context:** Undergraduate research (Iniciação Científica, PIBIC/CNPq) at the
  Instituto Nacional de Pesquisas Espaciais (INPE), also presented in December
  2025 as the Graduation Thesis (Trabalho de Graduação) of the Systems Analysis
  and Development technology degree at FATEC Taubaté, and published
  as a peer-reviewed paper in the journal R4EM (UFERSA), 2025 –
  [doi:10.21708/issn27635325.v7n1.a14204.2025](https://doi.org/10.21708/issn27635325.v7n1.a14204.2025).
  See [Documentation](#documentation).

---

## Table of contents

1. [Overview](#overview)
2. [Features](#features)
3. [Scientific background](#scientific-background)
4. [Input file format](#input-file-format)
5. [Using the application](#using-the-application)
6. [Downloaded files](#downloaded-files)
7. [Getting started](#getting-started)
8. [Configuration](#configuration)
9. [Deployment](#deployment)
10. [Tests](#tests)
11. [Project structure](#project-structure)
12. [Architecture](#architecture)
13. [System requirements](#system-requirements)
14. [Limitations](#limitations)
15. [Documentation](#documentation)
16. [Acknowledgments](#acknowledgments)
17. [License](#license)

---

## Overview

Radar absorbing materials are characterized in the laboratory by measuring
their complex relative **permittivity** (ε = ε' , ε'') and **permeability**
(μ = μ' , μ'') with a VNA, using the transmission/reflection method in a
waveguide. From these properties, the **Reflection Loss** of a metal-backed
layer of the material can be simulated for any thickness, which tells how much
of the incident wave the material absorbs at each frequency.

Doing this by hand (spreadsheets, scripts) is slow and error-prone. This
application lets a researcher upload the `.csv` file produced by the VNA
software and, in a few clicks:

- check the measurement metadata;
- visualize ε and μ versus frequency;
- simulate RL for the measured thickness, for a range of thicknesses or for a
  thickness chosen interactively;
- download every plotted curve as a text file.

## Features

| Feature | Description |
| --- | --- |
| File upload | Accepts the VNA `.csv` file, validates its structure and shows a clear message when the file is not in the expected format. |
| Sample information | Cutoff frequency, sample holder length (offset), distance to sample, sample thickness, IFBW, power and the detected frequency band (X, Ku, K or Ka). |
| μ and ε graph | ε', ε'', μ' and μ'' versus frequency, side by side. |
| RL – fixed thickness | RL curve for the thickness recorded in the VNA file. |
| RL – variable thickness | One RL curve per thickness, from a start to an end thickness (both included) with a given step, highlighting the thickness with the lowest RL. |
| RL – dynamic thickness | RL curve for a thickness selected with a slider within a chosen range. |
| Data download | `.txt` files (TAB-separated) for every graph; the variable-thickness graph is downloaded as a `.zip` with one file per thickness plus a combined file. |
| Example file | A real VNA file can be downloaded from the upload page. |

## Scientific background

### Measurement

The material properties are measured with a VNA connected to a rectangular
waveguide (in the published work, a Keysight N5232A PNA-L with a WR-90
waveguide, owned by the MAPA group – Materiais Avançados e Pesquisas
Aeroespaciais – at INPE). The sample is placed in the sample holder (offset)
and a metal plate behind it reflects the whole incident wave (TE10 mode). The
VNA measures the scattering parameter S11 (reflected/incident
wave ratio at port 1). From it, the VNA software computes the complex relative
permittivity and permeability for each frequency. In the X-band (8.2 – 12.4
GHz) with 1601 points, the resolution is 2.625 MHz between points.

### Reflection Loss model

Reflection Loss is based on transmission-line theory for a **single absorbing
layer of thickness _d_ backed by a metal plate** (equations as published in
the paper):

```
RL (dB) = 20 · log10 | (Z − Z0) / (Z + Z0) |                    (1)

Z = Z0 · √(μr / εr) · tanh[ j · (2π f d / c) · √(μr · εr) ]     (2)

μr = μr' − j μr''                                               (3)
εr = εr' − j εr''                                               (4)
```

| Symbol | Meaning |
| --- | --- |
| `Z` | input impedance of the metal-backed layer |
| `Z0` | characteristic impedance of the measurement cable, 50 Ω (VNA specification) |
| `εr`, `μr` | complex relative permittivity and permeability measured by the VNA |
| `f` | frequency of the incident wave (Hz), converted from the unit in the VNA file |
| `d` | layer thickness (m), entered in mm |
| `c` | speed of light in vacuum, 2.998 × 10⁸ m/s |

How to read the results:

- RL values are **negative** (in dB);
- the **more negative** the RL, the **less** is reflected and the **more** the
  material absorbs;
- the minimum (valley) of a curve indicates the frequency of maximum
  absorption. As a reference, RL = −10 dB means about 90% of the incident
  power is absorbed, and RL = −20 dB about 99%.

Because frequency and thickness appear multiplied inside the hyperbolic
tangent, **changing the thickness shifts the absorption peak**: thicker layers
move the valley to lower frequencies. This is why the application lets the
researcher sweep thicknesses to find the optimal one before manufacturing
samples (quarter-wave cancellation also occurs at odd multiples, n = 1, 3, 5,
… of the optimal thickness).

### Implementation note: sign convention

The VNA exports ε'' and μ'' as positive numbers. The code
(`src/models/grafico_reflection_loss.py`) builds `εr = ε' + jε''` and
`μr = μ' + jμ''` and computes `RL = −20 · log10 |(Z − Z0)/(Z + Z0)|`. Using the
complex conjugates of εr and μr turns `|(Z − Z0)/(Z + Z0)|` into exactly the
inverse of the value obtained with equations (3) and (4), so the result is
**identical** to equation (1). This equivalence is documented in the code and
protected by a regression test.

### Validation

As described in the paper, the results of this tool were compared with the
commercial 3D electromagnetic solver **FEKO (Altair)** for a carbonyl iron
sample (70 wt% in a silicone matrix) on a metal plate, at 2.00 mm (measured
thickness) and 2.77 mm (thickness optimized with the tool), showing excellent
agreement. For that sample, the paper reports:

- variable thickness (1 to 5 mm, step 0.5 mm): best curve at **3 mm**, with
  minimum RL of about **−14 dB at 9.7 GHz**;
- dynamic thickness (2.5 to 3.5 mm): minimum RL of **−15.4 dB at 9.57 GHz**
  for **2.77 mm**.

### Frequency bands

The band shown on the information page is detected from the first and last
measured frequencies (in GHz):

| Band | Range |
| --- | --- |
| X | 8 – 12.4 GHz |
| Ku | 12.4 – 18 GHz |
| K | 18 – 26 GHz |
| Ka | 26 – 40 GHz |

Any other range is shown as "Não reconhecida" (not recognized).

## Input file format

The application reads the `.csv` file **exactly as exported by the VNA
software** (Transmission Line and Free Space Method, Agilent/Keysight). The
layout is fixed:

- 15 header lines;
- 1601 measurement points (lines 16 to 1616);
- a final blank line;
- 5 columns per point: `frequency, e', e'', u', u''`.

Example (`src/static/files/exemplos/exemplo.csv`):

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

When a file does not follow this layout (wrong number of lines, different
column header, unreadable header values, unsupported frequency unit or a data
row without 5 numbers), the upload is rejected with a message that points to
the problem (for example, "Linha 18 do arquivo não contém os 5 valores
numéricos esperados.") and the file is discarded. Supported frequency units
are Hz, kHz, MHz and GHz.

## Using the application

1. **Home** – shows the expected file format and a link to start.
2. **Upload** (`/enviar-arquivo`) – select the VNA `.csv` file and send it. An
   example file can be downloaded on this page.
3. **Information** (`/informacoes`) – check the sample metadata and choose a
   graph:
   - **Step 2 – μ and ε:** permittivity and permeability versus frequency.
   - **Step 3 – RL, fixed thickness:** uses the thickness from the file.
   - **Step 4 – RL, variable thickness:** enter the start thickness, end
     thickness and step (mm). Curves are plotted from start to end, both
     included; if the end is not a multiple of the step, it is added as the
     last curve (e.g. 1 to 2.5 mm with step 1 → 1.0, 2.0 and 2.5 mm). The page
     shows the thickness whose curve reaches the lowest RL.
   - **Step 5 – RL, dynamic:** enter a minimum and maximum thickness, then move
     the slider (0.001 mm resolution); the graph is redrawn for each position.
4. On any graph page, **"Baixar dados do gráfico"** downloads the plotted data.

Input rules (invalid values return to the information page with a message):

- thicknesses must be greater than 0 and at most 100 mm;
- the start/minimum thickness must be smaller than the end/maximum thickness;
- the step must be greater than 0;
- the variable-thickness graph is limited to 50 curves;
- decimal commas are accepted (`1,5` = `1.5`).

Uploaded and generated files are kept for 24 hours by default. After that, the
user is asked to upload the file again.

## Downloaded files

All files are UTF-8 text with TAB-separated columns.

**μ and ε** – `mu_epsilon_<id>.txt` (values exactly as measured by the VNA):

```text
F(GHz)	e'	e''	mu'	mu''
8.2000	3.8805	0.1022	1.0293	0.0095
8.2026	3.8779	0.1004	1.0388	0.0136
```

**RL, fixed or dynamic thickness** – `<thickness>_mm.txt`:

```text
Frequência(GHz)	RL(dB)
8.200000	-0.138910
8.202600	-0.175641
```

**RL, variable thickness** – `<id>.zip` containing one `mm_<thickness>mm.txt`
file per thickness (same format as above) and `todos.txt` with all curves:

```text
Freq(GHz)	1.0mm	2.0mm	3.0mm
8.200000	-0.033141	-0.101860	-0.283081
8.202600	-0.046006	-0.131774	-0.340373
```

## Getting started

### Prerequisites

- Python 3.10 or newer (tested with Python 3.13)
- pip

### Installation

```bash
git clone <repository-url>
cd ReflectionLossWeb
python -m venv venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1
# Linux / macOS
source venv/bin/activate
```

Install the dependencies and create the configuration file:

```bash
pip install -r requirements.txt
cp .env.example .env      # Windows: copy .env.example .env
```

Edit `.env` and set `SECRET_KEY` to a long random value, for example the output
of `python -c "import secrets; print(secrets.token_hex(32))"`.

### Running

```bash
flask --app src.app run
```

Open http://127.0.0.1:5000. For auto-reload and the debugger during
development:

```bash
flask --app src.app run --debug
```

Run the commands from the repository root, since the code imports the `src`
package.

## Configuration

Settings are read from environment variables or from a `.env` file in the
repository root.

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `SECRET_KEY` | Yes, in production | random temporary key | Signs the session cookie. Without it a temporary key is generated and sessions are lost whenever the server restarts. |
| `STATIC_FOLDER_PATH` | No | `src/static` | Alternative static folder (CSS, images and generated files). Relative paths are resolved from `src/`. |
| `IDADE_MAXIMA_ARQUIVOS_HORAS` | No | `24` | Hours after which uploaded and generated files are deleted. |
| `LOG_LEVEL` | No | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, …). |

The dependency versions are pinned in `requirements.txt`, and
`requirements-dev.txt` adds the test dependencies.

## Deployment

The application runs on any WSGI server. On **PythonAnywhere**:

1. Clone the repository and create a virtualenv with `requirements.txt`.
2. In the *Web* tab, set the source code directory to the repository root and
   the virtualenv path.
3. In the WSGI configuration file, add the repository root to `sys.path` and
   expose the application:

   ```python
   import sys
   sys.path.insert(0, "/home/<user>/ReflectionLossWeb")

   from src.app import app as application
   ```

4. Create the `.env` file (at least `SECRET_KEY`) in the repository root.
5. Optionally map the URL `/static/` to `<repository>/src/static` in the
   *Static files* section, so that static files are served directly.

With other servers, for example Gunicorn: `gunicorn "src.app:app"`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The suite (pytest, configured in `pytest.ini`) runs in a temporary static folder
and covers:

- **Models:** VNA file parsing and validation, txt generation, every graph
  class, RL calculation and frequency-unit conversion.
- **RL regression:** RL values and minima for the example file at 1.0, 2.3
  and 4.0 mm, which must not change with refactorings
  (`tests/models/test_regressao_rl.py`).
- **Routes:** upload (valid, invalid, CSRF), redirects without an uploaded
  file or after the data expired, every graph and download, zip contents,
  input validation and HTTP errors.
- **Services and utilities:** old-file cleanup, input validation, thickness
  sequence and path resolution.

## Project structure

```text
ReflectionLossWeb/
├── docs/                         # thesis, presentation and paper (PDF)
├── src/
│   ├── app.py                    # create_app() and the WSGI "app" instance
│   ├── exceptions.py             # ArquivoVnaInvalidoError, ParametroInvalidoError
│   ├── controllers/
│   │   ├── paginas.py            # / and /informacoes
│   │   ├── arquivo.py            # upload and example-file download
│   │   ├── graficos.py           # all graph and data-download routes
│   │   ├── sessao.py             # session access and "file required" guard
│   │   └── erros.py              # error handlers
│   ├── forms/upload_file_form.py # Flask-WTF upload form
│   ├── interfaces/grafico.py     # Grafico base class
│   ├── models/
│   │   ├── dados_vna.py          # reads and validates the VNA file
│   │   ├── grafico_mu_epsilon.py
│   │   ├── grafico_reflection_loss.py   # RL calculation and shared plotting
│   │   ├── grafico_espessura_fixa.py
│   │   ├── grafico_espessura_variavel.py
│   │   └── grafico_espessura_dinamica.py
│   ├── services/
│   │   ├── zip_service.py        # zips the variable-thickness export
│   │   └── limpeza_service.py    # deletes old uploaded/generated files
│   ├── utils/
│   │   ├── caminhos.py           # single source of file paths
│   │   ├── espessuras.py         # thickness sequence (end included)
│   │   ├── validacao.py          # user input validation
│   │   ├── unidades.py           # frequency unit factors
│   │   └── gerar_identificador.py
│   ├── templates/                # Jinja2 pages
│   └── static/
│       ├── css/, images/         # styles and logos
│       ├── files/exemplos/       # example VNA file
│       └── files/…, images/graficos_gerados/   # generated at runtime
├── tests/                        # pytest suite (models, controllers, services, utils)
├── .env.example
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

## Architecture

### Request flow

```text
upload (.csv) ──► DadosVna: validate + read header + write .txt (5 columns)
                     │
                     ▼
            session: file id + metadata
                     │
     ┌───────────────┼──────────────────┬────────────────────┐
     ▼               ▼                  ▼                    ▼
GraficoMuEpsilon  GraficoEspessura   GraficoEspessura    GraficoEspessura
                  Fixa               Variavel            Dinamica
     │               │                  │                    │
     └──── PNG in static/images/graficos_gerados + .txt / .zip downloads
```

### Routes

| Method | URL | Description |
| --- | --- | --- |
| GET | `/` | Home page |
| GET, POST | `/enviar-arquivo` | Upload form |
| GET | `/arquivo/baixar-arquivo-exemplo` | Example VNA file |
| GET | `/informacoes` | Sample information and graph options |
| GET | `/grafico/mu-epsilon` | μ and ε graph |
| GET | `/grafico/mu-epsilon/baixar-dados` | μ and ε data |
| GET | `/grafico/rl-espessura-fixa` | RL, fixed thickness |
| GET | `/grafico/rl-espessura-fixa/baixar-dados` | RL data, fixed thickness |
| GET | `/grafico/rl-espessura-variavel?inicio=&fim=&passo=` | RL, variable thickness |
| GET | `/grafico/rl-espessura-variavel/baixar-dados?inicio=&fim=&passo=` | Zip with the curves |
| GET | `/grafico/rl-espessura-dinamica?inicio_slider=&fim_slider=&espessura_amostra=` | RL, dynamic thickness |
| GET | `/grafico/rl-espessura-dinamica/baixar-dados?espessura_amostra=` | RL data, dynamic thickness |

### Evolution since the thesis

The component diagram in the thesis (Figure 6) shows the original structure,
with one controller per route. The code has since been refactored, keeping the
same MVC layers and URLs:

| In the thesis | Now |
| --- | --- |
| 12 controllers (`home`, `informacoes`, `enviar_arquivo`, `baixar_arquivo_exemplo`, `plotar_*`, `baixar_*`) | 3 blueprints: `paginas`, `arquivo` and `graficos`, plus `sessao` and `erros` |
| Models `dados_vna`, `grafico_*`, `grafico_reflection_loss` | Same models, with a shared base class and vectorized RL calculation |
| Views `base`, `home`, `tela_*`, `grafico_*` | Same templates |
| Graphs returned to the page (sequence diagram) | Graphs saved as PNG and referenced by the page |

### Design notes

- **Application factory:** `create_app()` configures logging, the secret key,
  CSRF protection (Flask-WTF), the folders and the blueprints; `src.app:app`
  is the instance used by the WSGI server.
- **Models:** `Grafico` provides the constructor, the txt reader (NumPy), and
  figure saving. Graph-specific parameters are passed to the constructor, so
  every graph exposes `plotar_grafico()` and `baixar_dados_grafico()` with the
  same signature. `GraficoReflectionLoss` holds the vectorized RL calculation
  and the shared plotting/export code.
- **Plotting:** Matplotlib's object-oriented `Figure` API (no `pyplot`), which
  is thread-safe and does not leak figures. Image URLs carry a timestamp to
  avoid stale browser caches.
- **Session:** a signed cookie stores only the file identifier and the
  metadata shown on the information page; file paths are derived from the
  identifier, and graph parameters travel in the query string.
- **Errors:** invalid VNA files render an explanatory error page (HTTP 400);
  invalid parameters redirect to the information page with a message; HTTP
  errors keep their status code (404, 405…); unexpected errors are logged with
  their traceback.
- **Storage:** files are named after a UUID per upload and deleted after
  `IDADE_MAXIMA_ARQUIVOS_HORAS` (checked on each upload).

## System requirements

The thesis lists the functional and non-functional requirements that guided
the development. All functional requirements are implemented:

1. Upload of a `.csv` file with the VNA data (permittivity and permeability).
2. Upload page with an image of the VNA setup and a file selection button.
3. RL calculation from the frequency and the real and imaginary parts of ε
   and μ.
4. Extraction and display of the VNA file header.
5. Graph of the magnetic permeability versus frequency.
6. Graph of the electric permittivity versus frequency.
7. RL graph for the thickness recorded in the file.
8. Single graph with several RL curves for thicknesses chosen by the user.
9. Interactive graph with a slider to choose the thickness.
10. User-defined minimum and maximum slider values.
11. Header button to the upload page on every page.
12. Header button to the home page on every page.
13. Information page with buttons to choose the graph type.
14. Button to return to the information page on every graph page.

Non-functional requirements and how this code meets them:

| # | Requirement | Status |
| --- | --- | --- |
| 1 | Available Monday to Friday, 06:00–22:00 | Operational (hosting) |
| 2 | Accept only `.csv` files | Upload form only accepts `.csv`, and the content is validated |
| 3 | Store uploads under names generated by the system | UUID per upload |
| 4 | Plotting must not use more than 1 GB of RAM | Limit of 50 curves per graph; figures are released after saving |
| 5 | Delete the stored `.csv` and `.txt` files daily at 23:50 | Files older than `IDADE_MAXIMA_ARQUIVOS_HORAS` (24 h) are deleted on each upload; a scheduled task on the host can also be used |
| 6 | Developed in Python 3.10 | Compatible with Python 3.10+ (tested with 3.13) |
| 7 | Hosted on PythonAnywhere | See [Deployment](#deployment) |
| 8 | Stored files must not exceed 512 MB | Old files are cleaned up automatically |
| 9 | Use the Flask microframework | Flask 3.1 |

## Limitations

- Only the file layout exported by the VNA software is supported (1601 points,
  fixed header); edited or differently formatted files are rejected.
- The RL model covers a **single layer** on a metal plate; multilayer
  absorbers are not simulated.
- Generated files are temporary (24 hours by default) and are not tied to
  user accounts.
- The interface is in Portuguese.

## Documentation

The `docs/` folder contains the academic documents that describe the project
in detail (in Portuguese):

- [**Graduation thesis (TG)**](docs/TG%20Lucas%20Nascimento.pdf) – *Desenvolvimento
  de Interface Gráfica para Simulação de Perda por Reflexão de Materiais
  Absorvedores de Radiação Eletromagnética*, FATEC Taubaté, Systems Analysis
  and Development, December 9, 2025 (33 pages). Covers the motivation, the VNA
  measurement, the RL equations, the MVC architecture, the requirements, UML
  diagrams (use case, sequence and components) and every screen of the
  application.
- [**TG presentation**](docs/Apresentacao%20TG2%20-%20Lucas%20Nascimento.pdf) –
  slides of the thesis defense (43 slides).
- [**Scientific paper**](docs/Artigo%20UFERSA.pdf) – published in R4EM
  (UFERSA), 2025 (12 pages). Describes the tool, a carbonyl iron case study and
  the validation against FEKO.

### How to cite

> Gavinier, D. B.; Nascimento, L. B.; Alves, G. R. L.; Lopes, B. H. K.;
> Matsushima, J. T.; Baldan, M. R. Interface gráfica para simulação da perda
> por reflexão de materiais absorvedores de radiação eletromagnética.
> *R4EM – Revista Eletrônica de Engenharia Elétrica e Engenharia Mecânica*
> (UFERSA), v. 7, n. 1, p. 25–36, 2025.
> DOI: [10.21708/issn27635325.v7n1.a14204.2025](https://doi.org/10.21708/issn27635325.v7n1.a14204.2025)

## Acknowledgments

- **PIBIC/CNPq**, process nº 101700/2024-5, at the **Instituto Nacional de
  Pesquisas Espaciais (INPE)**.
- **FATEC Taubaté / Centro Paula Souza**, where this work was the Graduation
  Thesis.
- **Altair**, for the use of FEKO® in the validation of the results.
- The co-authors of the paper listed in [How to cite](#how-to-cite).

## License

No open-source license has been chosen yet; all rights reserved by the author.
Contact the author before reusing this code.
