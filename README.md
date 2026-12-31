# Graphical Interface for Simulating the Reflection Loss of Electromagnetic Radiation Absorbing Materials in the X-Band

**English** | [Português](README.pt-BR.md)

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Flask](https://img.shields.io/badge/flask-3.1-lightgrey)
![Tests](https://img.shields.io/badge/tests-pytest-green)
![License](https://img.shields.io/badge/license-MIT-yellow)

A web application that turns the measurement file exported by a **Vector Network
Analyzer (VNA)** into permittivity/permeability graphs and **Reflection Loss
(RL)** simulations for radar absorbing materials (RAM), with downloadable data.

- **Live application:** https://lucasbnas.pythonanywhere.com/
- **DOI:** [10.21708/issn27635325.v7n1.a14204.2025](https://doi.org/10.21708/issn27635325.v7n1.a14204.2025) – if this
  application was useful for your research, please cite our work (see
  [How to cite](#how-to-cite)).
- **Funding:** PIBIC/CNPq, process nº 101700/2024-5.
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

<p align="center">
  <img src="docs/images/en/rl-variable-page.png" alt="Reflection Loss simulated for thicknesses from 1 to 5 mm with the example file; the side panel highlights 4 mm as the thickness with the lowest RL" width="800">
</p>

---

## Table of contents

1. [Overview](#overview)
2. [Features](#features)
3. [Scientific background](#scientific-background)
4. [Input file format](#input-file-format)
5. [Using the application](#using-the-application)
6. [Trying it out with the example file](#trying-it-out-with-the-example-file)
7. [Downloaded files](#downloaded-files)
8. [Getting started](#getting-started)
9. [Configuration](#configuration)
10. [Deployment](#deployment)
11. [Tests](#tests)
12. [Project structure](#project-structure)
13. [Architecture](#architecture)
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
| File upload | Accepts the VNA `.csv` file (up to 2 MB), validates its structure and shows a clear message when the file is not in the expected format. |
| Sample information | Cutoff frequency, sample holder length (offset), distance to sample, sample thickness, IFBW, power and the detected frequency band (X, Ku, K or Ka). |
| μ and ε graph | ε', ε'', μ' and μ'' versus frequency, side by side. |
| RL – fixed thickness | RL curve for the thickness recorded in the VNA file. |
| RL – variable thickness | One RL curve per thickness, from a start to an end thickness (both included) with a given step, highlighting the thickness with the lowest RL. |
| RL – dynamic thickness | RL curve for a thickness selected with a slider within a chosen range; the graph is updated without reloading the page. |
| Data download | `.txt` files laid out as aligned tables (TAB-separated) for every graph; the variable-thickness graph is downloaded as a `.zip` with one file per thickness plus a combined file. |
| Example file | A real VNA file can be downloaded from the upload page. |
| Languages | The site opens in English; the **EN \| PT** button in the header switches to Portuguese, and the choice is saved in the browser. Pages, messages and the texts inside the graphs follow the chosen language. |
| About page | Presents the project, how RL is calculated, the academic context and the authors. |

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
(`src/models/reflection_loss_graph.py`) builds `εr = ε' + jε''` and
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

Any other range is shown as "Not recognized" ("Não reconhecida" in Portuguese).

## Input file format

The application reads the `.csv` file **exactly as exported by the VNA
software** (Transmission Line and Free Space Method, Agilent/Keysight). The
layout is fixed:

- 15 header lines;
- 1601 measurement points (lines 16 to 1616);
- a final blank line;
- 5 columns per point: `frequency, e', e'', u', u''`.

Example (`src/static/files/examples/example.csv`):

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
are Hz, kHz, MHz and GHz. Files with another extension or larger than 2 MB
(a VNA file has about 80 KB) are also refused with a message.

## Using the application

1. **Home** – shows the expected file format, a link to download the example
   file and the **Start analysis** button. The
   **About** link in the header presents the project and its authors, and the
   **EN | PT** button switches the language (the current page and its
   parameters are kept).
2. **Upload** (`/upload`) – select the VNA `.csv` file and send it. An
   example file can be downloaded on this page.
3. **Information** (`/information`) – check the sample metadata, then pick any
   of the four graphs, each in its own card (plot only the ones you need, in
   any order; every graph page has a "Back to menu" button):
   - **Permeability and permittivity:** permittivity and permeability versus frequency.
   - **RL with fixed thickness:** uses the thickness from the file. If
     that thickness is out of range (0 or above 100 mm), the page says so and
     suggests the variable and dynamic thickness graphs instead.
   - **RL with variable thickness:** enter the start thickness, end
     thickness and step (mm). Curves are plotted from start to end, both
     included; if the end is not a multiple of the step, it is added as the
     last curve (e.g. 1 to 2.5 mm with step 1 → 1.0, 2.0 and 2.5 mm). The page
     shows the thickness whose curve reaches the lowest RL.
   - **Dynamic RL:** enter a minimum and maximum thickness, then move
     the slider (0.001 mm resolution). When the slider is released, only the
     graph image is updated, without reloading the page; the minimum and
     maximum can also be changed on the same page. The page address keeps the
     chosen thickness, so it can be reloaded or shared.
4. On any graph page, **"Download graph data"** downloads the plotted data and
   **"Download image"** saves the graph as a 2000×1000 PNG (for reports and
   papers), named like the data file (e.g. `sample_rl_2.3_mm.png`).

Input rules (invalid values return to the information page with a message):

- thicknesses must be greater than 0 and at most 100 mm;
- the start/minimum thickness must be smaller than the end/maximum thickness;
- the step must be greater than 0;
- the variable-thickness graph is limited to 50 curves;
- decimal commas are accepted (`1,5` = `1.5`).

The data of each upload is kept for 24 hours by default. After that, the user
is asked to upload the file again.

### Screenshots

Taken with the example file (see the next section).

| Home | Upload |
| --- | --- |
| ![Home page with the Start analysis button and the expected file format](docs/images/en/home.png) | ![Upload page with the measurement setup drawing and the file picker](docs/images/en/upload.png) |
| **Information** | **Dynamic RL** |
| ![Information page with the sample metadata and one card per graph](docs/images/en/information.png) | ![Dynamic RL page with the thickness slider set to 4 mm](docs/images/en/rl-dynamic-page.png) |

## Trying it out with the example file

A real VNA measurement file is included so that anyone can try the application
without having their own measurement:

- **On the website:** on the home page, use the "Download an example file"
  link (the upload page also has one), or
  download it directly from
  https://lucasbnas.pythonanywhere.com/example-file.
- **In the repository:**
  [`src/static/files/examples/example.csv`](src/static/files/examples/example.csv)
  (the same file is used by the automated tests).

It was exported by an Agilent N5230C VNA with the *Transmission Line and Free
Space Method* software (waveguide, Reflection/Transmission Mu and Epsilon
model), covering the X-band from 8.2 to 12.4 GHz with 1601 points, for a
2.3 mm sample.

Upload it and compare with the expected results:

| Step | Input | Expected result |
| --- | --- | --- |
| Information | – | Cutoff frequency 6.56001 GHz, sample holder length 9.7 mm, distance to sample 0.0 mm, thickness 2.3 mm, IFBW 300.0 Hz, power 0.0 dBm, band "X band" ("Banda X" in Portuguese) |
| μ and ε | – | ε' around 3.9 and ε'' around 0.1; μ' around 1.0 and μ'' close to 0 |
| RL – fixed thickness | 2.3 mm (from the file) | Minimum RL of about −0.79 dB at 10.83 GHz |
| RL – variable thickness | 1 to 5 mm, step 1 mm (suggested values) | 5 curves; lowest RL with **4 mm** (about −1.75 dB at 10.83 GHz) |
| RL – dynamic thickness | minimum 1 mm, maximum 5 mm | The valley deepens up to about 3.5 mm and becomes shallower after that |

Graphs exported with the **Download image** button for this file:

![ε', ε'', μ' and μ'' of the example sample versus frequency](docs/images/en/mu-epsilon-graph.png)

![Reflection Loss of the example sample for thicknesses from 1 to 5 mm](docs/images/en/rl-1-5mm-graph.png)

This sample has low losses (small ε'' and μ''), so its RL stays above −2 dB
in this thickness range: it is useful to check that the tool works, but it is
not an example of a good absorber. For a high-performance material, see the
carbonyl iron case study in the paper, which reaches about −15 dB (see
[Validation](#validation)).

## Downloaded files

All files are UTF-8 text laid out as a table: the columns are separated by
TAB and padded with spaces, so the header lines up with the values in any text
editor, while spreadsheets, Origin and NumPy still read one value per column.

Downloaded files are named after the uploaded file (for example, `sample.csv`
→ `sample_rl_2.3_mm.txt`). When the uploaded name is empty, `sample` is used.

**μ and ε** – `<file>_mu_epsilon.txt` (values exactly as measured by the VNA):

```text
 Frequency(GHz)              e'             e''             mu'            mu''
         8.2000          3.8805          0.1022          1.0293          0.0095
         8.2026          3.8779          0.1004          1.0388          0.0136
```

**RL, fixed or dynamic thickness** – `<file>_rl_<thickness>_mm.txt`:

```text
 Frequency(GHz)          RL(dB)
       8.200000       -0.138910
       8.202600       -0.175641
```

**RL, variable thickness** – `<file>_rl_<start>-<end>_mm.zip` containing one `<thickness>_mm.txt`
file per thickness (same format as above) and `all_curves.txt` with all curves:

```text
 Frequency(GHz)           1.0mm           2.0mm           3.0mm
       8.200000       -0.033141       -0.101860       -0.283081
       8.202600       -0.046006       -0.131774       -0.340373
```

## Getting started

### Prerequisites

- Python 3.10 or newer (tested with Python 3.13)
- pip

### Installation

```bash
git clone https://github.com/Lucasbnas435/ReflectionLossWeb.git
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

### Running with Docker

The repository includes a `Dockerfile` and a `docker-compose.yml`, so the
application can run without installing Python. Requires
[Docker](https://docs.docker.com/get-docker/) with Docker Compose.

```bash
git clone https://github.com/Lucasbnas435/ReflectionLossWeb.git
cd ReflectionLossWeb
cp .env.example .env      # Windows: copy .env.example .env
# edit .env and set SECRET_KEY
docker compose up -d --build
```

Open http://127.0.0.1:8000. Useful commands:

```bash
docker compose logs -f      # follow the logs
docker compose down         # stop and remove the container
PORT=8080 docker compose up -d   # publish on another host port
```

Without Compose:

```bash
docker build -t reflection-loss-web .
docker run -d -p 8000:8000 -e SECRET_KEY=<your-key> reflection-loss-web
```

About the image:

- based on `python:3.13-slim`, served by **Gunicorn** (2 workers × 4 threads
  by default, started with `--preload` so every worker shares the same
  configuration);
- runs as a non-root user, with write access only to the data folder
  (`instance/data`);
- has a health check on `/`;
- Compose refuses to start without `SECRET_KEY`;
- the data of each upload lives inside the container and is removed after 24
  hours, so no volume is needed.

## Configuration

Settings are read from environment variables or from a `.env` file in the
repository root.

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `SECRET_KEY` | Yes, in production | random temporary key | Signs the session cookie. Without it a temporary key is generated and sessions are lost whenever the server restarts. |
| `DATA_FOLDER_PATH` | No | `instance/data` | Folder for the uploaded data (outside `static/`, so it is not reachable by URL). Relative paths are resolved from the repository root. |
| `FILE_MAX_AGE_HOURS` | No | `24` | Hours after which the uploaded data is deleted. |
| `SESSION_COOKIE_SECURE` | No | off | Set to `1` in production with HTTPS so the session cookie is only sent over HTTPS. |
| `STATIC_FOLDER_PATH` | No | `src/static` | Alternative static folder (CSS, JavaScript, images and the example file). Relative paths are resolved from `src/`. |
| `LOG_LEVEL` | No | `INFO` | Logging level (`DEBUG`, `INFO`, `WARNING`, …). |
| `FLASK_DEBUG` | No | off | Set to `1` to enable debug mode when running `python -m src.app` (with `flask run`, use `--debug`). |
| `PORT` | No | `8000` | Docker only: port published by Compose on the host (inside the container, Gunicorn port). |
| `GUNICORN_WORKERS` | No | `2` | Docker only: number of Gunicorn worker processes. |
| `GUNICORN_THREADS` | No | `4` | Docker only: threads per Gunicorn worker. |

The dependency versions are pinned in `requirements.txt`, and
`requirements-dev.txt` adds the test, lint and type-checking tools (pytest,
Ruff and mypy).

## Deployment

The application runs on any WSGI server.

### PythonAnywhere

On PythonAnywhere the code lives in a clone of this repository, and
publishing a new version is a single command: there is no need to upload files
one by one. In the commands below, replace `<user>` with your PythonAnywhere
username.

#### First-time setup

In a **Bash** console (*Consoles* tab):

1. Clone the repository. If a hand-assembled `ReflectionLossWeb` folder
   already exists, rename it first to keep a copy until the new version is
   live:

   ```bash
   mv ~/ReflectionLossWeb ~/ReflectionLossWeb_old   # only if the folder exists
   git clone https://github.com/Lucasbnas435/ReflectionLossWeb.git ~/ReflectionLossWeb
   ```

2. Create the virtualenv and install the dependencies:

   ```bash
   mkvirtualenv --python=python3.10 reflectionloss
   pip install -r ~/ReflectionLossWeb/requirements.txt
   ```

3. Create the `.env`. Reusing the one from the old folder keeps the same
   `SECRET_KEY` (open sessions stay valid); remove the `STATIC_FOLDER_PATH`
   line, if present, since it would point to the old folder:

   ```bash
   cp ~/ReflectionLossWeb_old/.env ~/ReflectionLossWeb/.env
   sed -i '/^STATIC_FOLDER_PATH/d' ~/ReflectionLossWeb/.env
   echo "SESSION_COOKIE_SECURE=1" >> ~/ReflectionLossWeb/.env
   ```

   Without an old `.env`, generate a new key:

   ```bash
   python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" > ~/ReflectionLossWeb/.env
   echo "SESSION_COOKIE_SECURE=1" >> ~/ReflectionLossWeb/.env
   ```

In the **Web** tab:

4. Under *Code*, set *Source code* and *Working directory* to
   `/home/<user>/ReflectionLossWeb`.
5. Under *Virtualenv*, enter `/home/<user>/.virtualenvs/reflectionloss` and
   check that the *Python version* matches the virtualenv (3.10).
6. Open the *WSGI configuration file* (link under *Code*) and replace its
   whole content with:

   ```python
   import sys

   project_folder = "/home/<user>/ReflectionLossWeb"
   if project_folder not in sys.path:
       sys.path.insert(0, project_folder)

   from src.app import app as application  # noqa: E402
   ```

7. Under *Static files*, the URL `/static/` must point to
   `/home/<user>/ReflectionLossWeb/src/static` (edit the old entry if it
   points to the hand-assembled folder).
8. Click **Reload** and test the site. Once everything works, the old folder
   can be deleted: `rm -rf ~/ReflectionLossWeb_old`.

The data folder (`instance/data`) is created automatically.

#### Publishing a new version

Once the changes are on the `main` branch on GitHub, run in a PythonAnywhere
Bash console:

```bash
~/ReflectionLossWeb/scripts/deploy_pythonanywhere.sh
```

The script (`scripts/deploy_pythonanywhere.sh`):

1. pulls `main` from GitHub (`git pull --ff-only`);
2. installs the dependencies if `requirements.txt` changed;
3. checks that the application loads without errors;
4. reloads the site by touching the WSGI file.

If the application does not load, the script stops with an error message
and does not reload the site, which keeps running the version that was
already live. If the virtualenv or the WSGI file have other names, set them in
the `VIRTUALENV` and `WSGI_FILE` variables (e.g.
`VIRTUALENV=~/.virtualenvs/other ~/ReflectionLossWeb/scripts/deploy_pythonanywhere.sh`).

Do not edit project files directly on PythonAnywhere: changes should go
through GitHub, otherwise `git pull` refuses to update. To discard edits made
there, use `git -C ~/ReflectionLossWeb checkout -- .`.

### Other servers

PythonAnywhere does not run containers, so the deployment above stays the
recommended one there. On hosts that run containers (a VPS, a lab server,
Render, Fly.io, Railway, …), use the Docker image described in
[Running with Docker](#running-with-docker). On other Linux servers without
Docker, run `pip install gunicorn` and `gunicorn "src.app:app" --preload`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The suite (pytest, configured in `pytest.ini`) runs in temporary folders and
covers:

- **Models:** VNA file parsing and validation, txt generation, every graph
  class, RL calculation and frequency-unit conversion.
- **RL regression:** RL values and minima for the example file at 1.0, 2.3
  and 4.0 mm, which must not change with refactorings
  (`tests/models/test_rl_regression.py`).
- **Routes:** upload (valid, invalid, CSRF), redirects without an uploaded
  file or after the data expired, every graph and download, zip contents,
  input validation and HTTP errors.
- **Services and utilities:** old-file cleanup, input validation, thickness
  sequence and path resolution.
- **Security:** upload size limit, security headers and session cookie.

**Browser tests (optional).** `tests/e2e` uses Playwright to upload the example
file, move the slider (checking that the page is not reloaded) and check that
every graph page loads and fits the screen at 1366×768 and 390×844. They are
skipped by default:

```bash
pip install playwright
playwright install chromium
pytest -m e2e      # E2E_BROWSER_CHANNEL=msedge uses an installed Edge
```

**Lint, formatting and type checking** use [Ruff](https://docs.astral.sh/ruff/)
and [mypy](https://mypy.readthedocs.io/) in strict mode, both configured in
`pyproject.toml`:

```bash
ruff check src tests
ruff format src tests
mypy
```

**Continuous integration.** `.github/workflows/ci.yml` runs Ruff, mypy and pytest on
Python 3.10 and 3.13, the browser tests, and builds and starts the Docker image
on every push to `main` and every pull request.

**Translations.** Texts are written in English in the code and templates
(marked with `_()`), and the Portuguese translations are in
`src/translations/pt/LC_MESSAGES/messages.po`; the compiled `messages.mo` is
versioned, so deployment needs no extra step. After adding or changing texts:

```bash
pybabel extract -F babel.cfg -k lazy_gettext -k _ --no-location --sort-output -o src/translations/messages.pot .
pybabel update -i src/translations/messages.pot -d src/translations -l pt --no-fuzzy-matching
pybabel compile -d src/translations
```

Translate the new entries in the `.po` file (for example with
[Poedit](https://poedit.net/)) between `update` and `compile`. A test fails if
any text lacks a Portuguese translation or if the `.mo` is out of date.

## Project structure

```text
ReflectionLossWeb/
├── docs/                         # thesis, presentation and paper (PDF)
│   └── images/en, images/pt      # README screenshots and example graphs
├── src/
│   ├── app.py                    # create_app() and the WSGI "app" instance
│   ├── exceptions.py             # InvalidVnaFileError, InvalidParameterError
│   ├── i18n.py                   # languages (EN default, PT), cookie and switcher
│   ├── controllers/
│   │   ├── pages.py              # /, /about and /information
│   │   ├── upload.py             # upload and example-file download
│   │   ├── graphs.py             # all graph and data-download routes
│   │   ├── session_data.py       # session access and "file required" guard
│   │   └── errors.py             # error handlers
│   ├── forms/upload_file_form.py # Flask-WTF upload form
│   ├── models/
│   │   ├── vna_data.py           # reads and validates the VNA file
│   │   ├── graph.py              # Graph base class (PNG and downloads in memory)
│   │   ├── mu_epsilon_graph.py
│   │   ├── reflection_loss_graph.py   # RL calculation and shared plotting
│   │   ├── fixed_thickness_graph.py
│   │   ├── variable_thickness_graph.py
│   │   └── dynamic_thickness_graph.py
│   ├── services/
│   │   ├── zip_service.py        # builds the variable-thickness zip in memory
│   │   └── cleanup_service.py    # deletes old uploaded data
│   ├── utils/
│   │   ├── paths.py              # single source of file paths
│   │   ├── thicknesses.py        # thickness sequence (end included)
│   │   ├── validation.py         # user input validation
│   │   ├── units.py              # frequency unit factors
│   │   └── identifiers.py        # upload ids (UUID)
│   ├── templates/                # Jinja2 pages (graph pages extend base_graph.html)
│   ├── translations/             # Portuguese catalog (messages.po and compiled .mo)
│   └── static/                   # public files only
│       ├── css/, images/         # styles, logos and favicon
│       ├── fonts/                # Inter typeface (woff2) and its license
│       ├── js/dynamic_graph.js   # updates the dynamic graph without reloading
│       └── files/examples/       # example VNA file
├── instance/data/                # uploaded data (created at runtime, not versioned)
├── scripts/deploy_pythonanywhere.sh   # publishes the latest main on PythonAnywhere
├── tests/                        # pytest suite (models, controllers, services, utils, e2e)
├── .github/workflows/ci.yml      # continuous integration
├── .dockerignore
├── .env.example
├── Dockerfile                    # production image (Gunicorn)
├── docker-compose.yml
├── LICENSE                       # MIT License
├── babel.cfg                     # where pybabel looks for texts to translate
├── stubs/                        # type hints for Flask-Babel (used by mypy)
├── pyproject.toml                # Ruff and mypy configuration
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

## Architecture

### Request flow

```text
upload (.csv) ──► VnaData: validate + read header + write .txt (5 columns)
                     │
                     ▼
            session: file id + metadata
                     │
     ┌───────────────┼──────────────────┬────────────────────┐
     ▼               ▼                  ▼                    ▼
MuEpsilonGraph   FixedThickness     VariableThickness   DynamicThickness
                 Graph              Graph               Graph
     │               │                  │                    │
     └──── PNG images and .txt / .zip downloads generated in memory
```

### Routes

| Method | URL | Description |
| --- | --- | --- |
| GET | `/` | Home page |
| GET, POST | `/upload` | Upload form |
| GET | `/example-file` | Example VNA file |
| GET | `/favicon.ico` | Site icon |
| GET | `/about` | About the project and its authors |
| GET | `/information` | Sample information and graph options |
| GET | `/graph/mu-epsilon` | μ and ε graph |
| GET | `/graph/mu-epsilon/image` | μ and ε graph image (PNG) |
| GET | `/graph/mu-epsilon/download` | μ and ε data |
| GET | `/graph/rl-fixed-thickness` | RL, fixed thickness |
| GET | `/graph/rl-fixed-thickness/image` | Graph image (PNG), fixed thickness |
| GET | `/graph/rl-fixed-thickness/download` | RL data, fixed thickness |
| GET | `/graph/rl-variable-thickness?start=&end=&step=` | RL, variable thickness |
| GET | `/graph/rl-variable-thickness/image?start=&end=&step=` | Graph image (PNG), variable thickness |
| GET | `/graph/rl-variable-thickness/download?start=&end=&step=` | Zip with the curves |
| GET | `/graph/rl-dynamic-thickness?slider_min=&slider_max=&thickness=` | RL, dynamic thickness |
| GET | `/graph/rl-dynamic-thickness/image?slider_min=&slider_max=&thickness=` | Graph image (PNG), also used to update the graph without reloading |
| GET | `/graph/rl-dynamic-thickness/download?thickness=` | RL data, dynamic thickness |

### Evolution since the thesis

The component diagram in the thesis (Figure 6) shows the original structure,
with one controller per route. The code has since been refactored, keeping the
same MVC layers; names and URLs were later translated to English:

| In the thesis | Now |
| --- | --- |
| 12 controllers (`home`, `informacoes`, `enviar_arquivo`, `baixar_arquivo_exemplo`, `plotar_*`, `baixar_*`) | 3 blueprints: `pages`, `upload` and `graphs`, plus `session_data` and `errors` |
| Models `dados_vna`, `grafico_*`, `grafico_reflection_loss` | Same models (now `vna_data` and `*_graph`), with a shared base class and vectorized RL calculation |
| Views `base`, `home`, `tela_*`, `grafico_*` | Same templates, with English names (`upload`, `information`, `error`, `*_graph`) |
| Graphs returned to the page (sequence diagram) | Graphs generated in memory and served by an image route for each graph |

### Design notes

- **Languages:** Flask-Babel. The language comes from `?lang=` (used by the
  header button, which also saves it in the `lang` cookie), then from that
  cookie, and defaults to English. Graph images are rendered in the request's
  language; the slider script receives its texts translated through `data-`
  attributes. Downloaded files use the same English column headers and
  file names in both languages, and numbers use a dot. The band is stored as a code (`X`, `Ku`…) and named
  when displayed, so switching languages after an upload also works.

- **Application factory:** `create_app()` configures logging, the secret key,
  CSRF protection (Flask-WTF), the folders and the blueprints; `src.app:app`
  is the instance used by the WSGI server.
- **VNA file:** `VnaData.process()` reads the CSV once, validates its fixed
  layout, writes the data `.txt` and returns the measurement metadata as a
  typed `VnaMetadata` dataclass (the band is computed from it).
- **Models:** `Graph` (`src/models/graph.py`) provides the constructor and
  the txt reader (NumPy). Graph-specific parameters are passed to the
  constructor, so every graph exposes `generate_png()` and `generate_download()`
  with the same signature. `ReflectionLossGraph` holds the vectorized RL
  calculation and the shared plotting/export code.
- **Plotting:** Matplotlib's object-oriented `Figure` API (no `pyplot`), which
  is thread-safe and does not leak figures. Images and downloads are generated
  in memory; images are served with `Cache-Control: no-store`, since the same
  URL shows a different graph for each uploaded file. Every image route
  accepts `?scale=1` or `1.5`, and the pages list both versions in `srcset`,
  so high-density screens (e.g. Windows at 150%) get a sharp 1500×750 image
  while regular screens keep the 1000×500 version; the browser requests only
  one of them. A 2x version was left out because it nearly doubles the
  rendering time on the page. The "Download image" button adds
  `?download=1`, which renders a 2x PNG (2000×1000) only when clicked and
  sends it as a file. Curves are drawn with thin
  lines (1 pt), since each one has 1601 noisy measured points.
- **Pages:** the four graph pages extend `base_graph.html`: graph and
  controls panel side by side on wide screens, panel fixed at the bottom on
  narrow screens.
- **Dynamic graph:** `src/static/js/dynamic_graph.js` requests only the new
  PNG from `/graph/rl-dynamic-thickness/image` (rendered in memory, not
  saved to disk) and swaps the image, updating the download link and the page
  address. Without JavaScript, the form still works by reloading the page.
- **Session:** a signed cookie stores only the file identifier and the
  metadata shown on the information page; file paths are derived from the
  identifier, and graph parameters travel in the query string.
- **Errors:** invalid VNA files render an explanatory error page (HTTP 400);
  invalid parameters redirect to the information page with a message; HTTP
  errors keep their status code (404, 405…); unexpected errors are logged with
  their traceback.
- **Storage:** only the data `.txt` of each upload is kept on disk, in
  `instance/data` (outside `static/`), named after a UUID; the uploaded CSV
  is deleted right after conversion, and the data is deleted after
  `FILE_MAX_AGE_HOURS` (checked on each upload).
- **Security:** CSRF protection, 2 MB upload limit, session cookie with
  `HttpOnly`, `SameSite=Lax` and optional `Secure`, and a same-origin
  Content-Security-Policy plus `X-Content-Type-Options`, `X-Frame-Options` and
  `Referrer-Policy` headers.

## Limitations

- Only the file layout exported by the VNA software is supported (1601 points,
  fixed header); edited or differently formatted files are rejected.
- The RL model covers a **single layer** on a metal plate; multilayer
  absorbers are not simulated.
- Uploaded data is temporary (24 hours by default) and is not tied to user
  accounts.
- The interface is available in English and Portuguese; downloaded files use
  English column headers in both languages.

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

This project is released under the [MIT License](LICENSE). You may use, modify
and redistribute the code, as long as the copyright notice is kept. If the
application helps your research, please also cite the paper (see
[How to cite](#how-to-cite)).

The site uses the [Inter](https://github.com/rsms/inter) typeface, served from
`src/static/fonts/` under the SIL Open Font License 1.1
([`OFL.txt`](src/static/fonts/OFL.txt)).
