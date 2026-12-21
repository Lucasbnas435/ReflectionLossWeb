"""
Teste de regressão do cálculo da Perda por Reflexão (RL) com o arquivo de
exemplo do VNA (amostra de 2,3 mm, Banda X).

Os valores de referência foram obtidos com a versão do cálculo validada no
projeto de iniciação científica e não devem mudar com refatorações.
"""

import os
import shutil

import pytest

from src.models.dados_vna import DadosVna
from src.models.grafico_espessura_fixa import GraficoEspessuraFixa

FIXTURE_CSV = os.path.join(
    os.path.dirname(__file__), "..", "fixtures", "files", "csv_enviado",
    "exemplo.csv",
)

# espessura (mm) -> {frequência (GHz): RL (dB)}
VALORES_REFERENCIA = {
    1.0: {8.2: -0.03314, 10.3: -0.05183, 10.8276: -0.19287, 12.4: -0.0307},
    2.3: {8.2: -0.13891, 10.3: -0.27313, 10.8276: -0.78909, 12.4: -0.38404},
    4.0: {8.2: -0.69506, 10.3: -1.0082, 10.8276: -1.74965, 12.4: -0.78441},
}

# espessura (mm) -> (frequência do mínimo em GHz, RL mínima em dB)
MINIMOS_REFERENCIA = {
    1.0: (10.8276, -0.19287),
    2.3: (10.8276, -0.78909),
    4.0: (10.8276, -1.74965),
}


@pytest.fixture
def caminho_txt(monkeypatch, tmp_path):
    monkeypatch.setenv("STATIC_FOLDER_PATH", str(tmp_path))
    (tmp_path / "files" / "csv_enviado").mkdir(parents=True)
    (tmp_path / "files" / "txt_gerado").mkdir(parents=True)
    shutil.copy(FIXTURE_CSV, tmp_path / "files" / "csv_enviado" / "ref.csv")

    dados_vna = DadosVna(identificador_arquivo="ref")
    dados_vna.ler_csv()
    dados_vna.gerar_arquivo_txt()
    return dados_vna.caminho_arquivo_txt


def _calcular(caminho_txt, espessura):
    grafico = GraficoEspessuraFixa(
        nome_arquivo_csv="exemplo.csv",
        caminho_arquivo_txt=caminho_txt,
        unidade_frequencia="GHz",
        identificador_arquivo="ref",
        espessura_amostra=espessura,
    )
    return grafico._calcular_rl(
        conteudo_arquivo_txt=grafico._ler_dados_arquivo_txt(),
        espessura_amostra=espessura,
    )


@pytest.mark.parametrize("espessura", sorted(VALORES_REFERENCIA))
def test_rl_em_frequencias_de_referencia(caminho_txt, espessura):
    frequencias, rl = _calcular(caminho_txt, espessura)
    assert len(frequencias) == 1601

    for frequencia, rl_esperada in VALORES_REFERENCIA[espessura].items():
        indice = min(
            range(len(frequencias)),
            key=lambda i: abs(frequencias[i] - frequencia),
        )
        assert frequencias[indice] == pytest.approx(frequencia)
        assert rl[indice] == pytest.approx(rl_esperada, abs=1e-5)


@pytest.mark.parametrize("espessura", sorted(MINIMOS_REFERENCIA))
def test_minimo_de_rl(caminho_txt, espessura):
    frequencias, rl = _calcular(caminho_txt, espessura)
    indice_minimo = min(range(len(rl)), key=lambda i: rl[i])

    frequencia_esperada, rl_esperada = MINIMOS_REFERENCIA[espessura]
    assert frequencias[indice_minimo] == pytest.approx(frequencia_esperada)
    assert rl[indice_minimo] == pytest.approx(rl_esperada, abs=1e-5)
