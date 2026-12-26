import io
import shutil

import pytest

from src.app import create_app
from src.models.dados_vna import DadosVna
from src.utils.caminhos import PASTA_STATIC_PADRAO

# Arquivo real do VNA distribuído com o site (também usado pelos testes)
CSV_EXEMPLO = str(PASTA_STATIC_PADRAO / "files" / "exemplos" / "exemplo.csv")


@pytest.fixture
def conteudo_csv_exemplo() -> bytes:
    with open(CSV_EXEMPLO, "rb") as arquivo:
        return arquivo.read()


@pytest.fixture
def pasta_static(monkeypatch, tmp_path):
    """Pastas static e de dados temporárias, para não gravar no projeto."""
    monkeypatch.setenv("STATIC_FOLDER_PATH", str(tmp_path))
    monkeypatch.setenv("PASTA_DADOS", str(tmp_path / "dados"))
    (tmp_path / "files" / "exemplos").mkdir(parents=True)
    shutil.copy(CSV_EXEMPLO, tmp_path / "files" / "exemplos" / "exemplo.csv")
    return tmp_path


@pytest.fixture
def app(pasta_static):
    return create_app(
        {"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "teste"}
    )


@pytest.fixture
def client(app):
    """Cliente na versão em português (os testes verificam textos em PT)."""
    cliente = app.test_client()
    cliente.set_cookie("idioma", "pt")
    return cliente


@pytest.fixture
def client_en(app):
    """Cliente sem preferência de idioma: o site abre em inglês."""
    return app.test_client()


def enviar_csv(client, conteudo: bytes, nome: str = "amostra.csv"):
    return client.post(
        "/enviar-arquivo",
        data={"file": (io.BytesIO(conteudo), nome)},
        content_type="multipart/form-data",
    )


@pytest.fixture
def client_com_arquivo(client, conteudo_csv_exemplo):
    resposta = enviar_csv(client, conteudo_csv_exemplo)
    assert resposta.status_code == 302
    return client


@pytest.fixture
def txt_exemplo(monkeypatch, tmp_path) -> str:
    """Arquivo .txt de dados gerado a partir do CSV de exemplo."""
    monkeypatch.setenv("PASTA_DADOS", str(tmp_path))
    shutil.copy(CSV_EXEMPLO, tmp_path / "exemplo.csv")
    dados_vna = DadosVna("exemplo")
    dados_vna.processar()
    return dados_vna.caminho_arquivo_txt
