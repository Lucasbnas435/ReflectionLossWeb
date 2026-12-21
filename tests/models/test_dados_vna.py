import os

import pytest

from src.exceptions import ArquivoVnaInvalidoError

from src.models.dados_vna import DadosVna

# Caminho para a pasta de fixtures
FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")
SAMPLE_CSV = os.path.join(FIXTURE_DIR, "files", "csv_enviado", "exemplo.csv")
OUTPUT_TXT = os.path.join(FIXTURE_DIR, "files", "txt_gerado", "mm_exemplo.txt")


@pytest.fixture
def dados_vna(monkeypatch):
    """
    Fixture que cria um objeto DadosVna apontando para o CSV de teste.
    Monkeypatch é usado para sobrescrever os caminhos para evitar dependência da variável de ambiente.
    """
    monkeypatch.setenv("STATIC_FOLDER_PATH", FIXTURE_DIR)
    identificador = "exemplo"
    return DadosVna(identificador_arquivo=identificador)


def test_propriedades_iniciais(dados_vna):
    # Antes de ler o CSV, apenas identificador e caminhos devem estar definidos
    assert dados_vna.identificador_arquivo == "exemplo"
    assert os.path.basename(dados_vna.caminho_arquivo_csv) == "exemplo.csv"
    assert os.path.basename(dados_vna.caminho_arquivo_txt) == "mm_exemplo.txt"


def test_ler_csv(dados_vna):
    # Lê o CSV e verifica se os atributos são populados corretamente
    dados_vna.ler_csv()

    assert isinstance(dados_vna.frequencia_corte, float)
    assert isinstance(dados_vna.unidade_frequencia, str)
    assert isinstance(dados_vna.comprimento_suporte_amostra, float)
    assert isinstance(dados_vna.distancia_amostra, float)
    assert isinstance(dados_vna.espessura_amostra, float)
    assert isinstance(dados_vna.ifbw, float)
    assert isinstance(dados_vna.power, float)
    assert dados_vna.nome_banda in [
        "Banda X",
        "Banda Ku",
        "Banda K",
        "Banda Ka",
        "Não reconhecida",
    ]


def test_gerar_arquivo_txt(dados_vna):
    # Força a sobrescrição do caminho do TXT para não sobrescrever arquivos reais
    dados_vna._DadosVna__caminho_arquivo_txt = OUTPUT_TXT
    dados_vna._DadosVna__caminho_arquivo_csv = SAMPLE_CSV

    # Gera o arquivo TXT
    dados_vna.gerar_arquivo_txt()

    # Verifica se o arquivo TXT foi criado
    assert os.path.exists(OUTPUT_TXT)

    # Verifica se o conteúdo tem linhas
    with open(OUTPUT_TXT, "r", encoding="utf-8") as f:
        linhas = f.readlines()
    assert len(linhas) > 0
    assert "\t" in linhas[0]

    # Limpa arquivo de saída após o teste
    os.remove(OUTPUT_TXT)


def test_ler_csv_valores_do_exemplo(dados_vna):
    dados_vna.ler_csv()
    assert dados_vna.frequencia_corte == 6.56001
    assert dados_vna.unidade_frequencia == "GHz"
    assert dados_vna.comprimento_suporte_amostra == 9.7
    assert dados_vna.espessura_amostra == 2.3
    assert dados_vna.ifbw == 300.0
    assert dados_vna.nome_banda == "Banda X"


def test_gerar_arquivo_txt_tem_todos_os_pontos(dados_vna):
    dados_vna._DadosVna__caminho_arquivo_txt = OUTPUT_TXT
    dados_vna.gerar_arquivo_txt()
    with open(OUTPUT_TXT, "r", encoding="utf-8") as f:
        linhas = f.readlines()
    os.remove(OUTPUT_TXT)
    assert len(linhas) == 1601
    assert linhas[-1].startswith("12.4000")


@pytest.fixture
def dados_vna_com_conteudo(monkeypatch, tmp_path):
    """Cria um DadosVna a partir de um conteúdo de CSV arbitrário."""
    monkeypatch.setenv("STATIC_FOLDER_PATH", str(tmp_path))
    (tmp_path / "files" / "csv_enviado").mkdir(parents=True)
    (tmp_path / "files" / "txt_gerado").mkdir(parents=True)

    def criar(conteudo: bytes) -> DadosVna:
        (tmp_path / "files" / "csv_enviado" / "teste.csv").write_bytes(conteudo)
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
    ids=["poucas-linhas", "nao-utf8", "cabecalho", "valor-cabecalho", "unidade"],
)
def test_ler_csv_invalido(dados_vna_com_conteudo, conteudo):
    with pytest.raises(ArquivoVnaInvalidoError):
        dados_vna_com_conteudo(conteudo).ler_csv()


def test_gerar_txt_com_linha_invalida(dados_vna_com_conteudo):
    conteudo = _conteudo_exemplo().replace(b"8.2052", b"x.2052")
    dados_vna = dados_vna_com_conteudo(conteudo)
    with pytest.raises(ArquivoVnaInvalidoError, match="Linha 18"):
        dados_vna.gerar_arquivo_txt()
