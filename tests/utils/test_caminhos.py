from pathlib import Path

from src.utils.caminhos import PASTA_SRC, PASTA_STATIC_PADRAO, pasta_static


def test_padrao_e_src_static(monkeypatch):
    monkeypatch.delenv("STATIC_FOLDER_PATH", raising=False)
    assert pasta_static() == PASTA_STATIC_PADRAO


def test_caminho_relativo_parte_de_src(monkeypatch):
    monkeypatch.setenv("STATIC_FOLDER_PATH", "./static")
    assert pasta_static().resolve() == PASTA_STATIC_PADRAO.resolve()


def test_caminho_absoluto_e_mantido(monkeypatch, tmp_path):
    monkeypatch.setenv("STATIC_FOLDER_PATH", str(tmp_path))
    assert pasta_static() == Path(tmp_path)
    assert PASTA_SRC not in pasta_static().parents
