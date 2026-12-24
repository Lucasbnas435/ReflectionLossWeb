import os
import shutil

import pytest

from src.exceptions import ArquivoVnaInvalidoError
from src.models.dados_vna import DadosVna, MetadadosVna

# Caminho para a pasta de fixtures
FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")
SAMPLE_CSV = os.path.join(FIXTURE_DIR, "files", "csv_enviado", "exemplo.csv")


@pytest.fixture
def dados_vna(monkeypatch, tmp_path):
    """DadosVna com uma cópia do CSV de exemplo numa pasta temporária."""
    monkeypatch.setenv("PASTA_DADOS", str(tmp_path))
    shutil.copy(SAMPLE_CSV, tmp_path / "exemplo.csv")
    return DadosVna(identificador_arquivo="exemplo")


def test_propriedades_iniciais(dados_vna):
    assert dados_vna.identificador_arquivo == "exemplo"
    assert os.path.basename(dados_vna.caminho_arquivo_csv) == "exemplo.csv"
    assert os.path.basename(dados_vna.caminho_arquivo_txt) == "exemplo.txt"


def test_processar_devolve_metadados_do_exemplo(dados_vna):
    metadados = dados_vna.processar()
    assert isinstance(metadados, MetadadosVna)
    assert metadados.frequencia_corte == 6.56001
    assert metadados.unidade_frequencia == "GHz"
    assert metadados.comprimento_suporte_amostra == 9.7
    assert metadados.distancia_amostra == 0.0
    assert metadados.espessura_amostra == 2.3
    assert metadados.ifbw == 300.0
    assert metadados.power == 0.0
    assert metadados.frequencia_inicial == 8.2
    assert metadados.frequencia_final == 12.4
    assert metadados.nome_banda == "Banda X"


def test_processar_grava_txt_com_todos_os_pontos(dados_vna):
    dados_vna.processar()
    with open(dados_vna.caminho_arquivo_txt, encoding="utf-8") as f:
        linhas = f.readlines()
    assert len(linhas) == 1601
    assert linhas[0].split("\t")[0] == "8.2000"
    assert linhas[-1].startswith("12.4000")


@pytest.mark.parametrize(
    "inicial, final, unidade, banda",
    [
        (8.2, 12.4, "GHz", "Banda X"),
        (12.4, 18.0, "GHz", "Banda Ku"),
        (18.0, 26.0, "GHz", "Banda K"),
        (18.0, 26.5, "GHz", "Não reconhecida"),
        (26.5, 40.0, "GHz", "Banda Ka"),
        (8200.0, 12400.0, "MHz", "Banda X"),
        (1.0, 2.0, "GHz", "Não reconhecida"),
    ],
)
def test_nome_banda(inicial, final, unidade, banda):
    metadados = MetadadosVna(
        frequencia_corte=6.56,
        unidade_frequencia=unidade,
        comprimento_suporte_amostra=9.7,
        distancia_amostra=0.0,
        espessura_amostra=2.3,
        ifbw=300.0,
        power=0.0,
        frequencia_inicial=inicial,
        frequencia_final=final,
    )
    assert metadados.nome_banda == banda


@pytest.fixture
def dados_vna_com_conteudo(monkeypatch, tmp_path):
    """Cria um DadosVna a partir de um conteúdo de CSV arbitrário."""
    monkeypatch.setenv("PASTA_DADOS", str(tmp_path))

    def criar(conteudo: bytes) -> DadosVna:
        (tmp_path / "teste.csv").write_bytes(conteudo)
        return DadosVna(identificador_arquivo="teste")

    return criar


def _conteudo_exemplo() -> bytes:
    with open(SAMPLE_CSV, "rb") as f:
        return f.read()


@pytest.mark.parametrize(
    "conteudo",
    [
        b"poucas,linhas\n1,2\n",
        b"\xff\xfe\x00" * 10,
        _conteudo_exemplo().replace(b"frequency(GHz)", b"outra coisa   "),
        _conteudo_exemplo().replace(b"6.560010 GHz", b"abcdefgh GHz"),
        _conteudo_exemplo().replace(b"6.560010 GHz", b"6.560010 THz"),
    ],
    ids=[
        "poucas-linhas",
        "nao-utf8",
        "cabecalho",
        "valor-cabecalho",
        "unidade",
    ],
)
def test_arquivo_invalido(dados_vna_com_conteudo, conteudo):
    dados_vna = dados_vna_com_conteudo(conteudo)
    with pytest.raises(ArquivoVnaInvalidoError):
        dados_vna.processar()
    assert not os.path.exists(dados_vna.caminho_arquivo_txt)


def test_linha_de_dados_invalida(dados_vna_com_conteudo):
    conteudo = _conteudo_exemplo().replace(b"8.2052", b"x.2052")
    dados_vna = dados_vna_com_conteudo(conteudo)
    with pytest.raises(ArquivoVnaInvalidoError, match="Linha 18"):
        dados_vna.processar()
    # Nada é gravado quando o arquivo é inválido
    assert not os.path.exists(dados_vna.caminho_arquivo_txt)


def _converter_para_mhz(conteudo: bytes) -> bytes:
    """Mesmo arquivo do VNA, com o corte e as frequências em MHz."""
    linhas = conteudo.decode("utf-8").split("\r\n")
    linhas[7] = linhas[7].replace("6.560010 GHz", "6560.010 MHz")
    for indice in range(15, len(linhas)):
        if linhas[indice].strip():
            colunas = linhas[indice].split(",")
            colunas[0] = f"{float(colunas[0]) * 1000:15.4f}"
            linhas[indice] = ",".join(colunas)
    return "\r\n".join(linhas).encode("utf-8")


def test_banda_detectada_com_frequencias_em_mhz(dados_vna_com_conteudo):
    dados_vna = dados_vna_com_conteudo(
        _converter_para_mhz(_conteudo_exemplo())
    )
    metadados = dados_vna.processar()
    assert metadados.unidade_frequencia == "MHz"
    assert metadados.nome_banda == "Banda X"
