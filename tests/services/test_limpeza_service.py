import os
import time

from src.services.limpeza_service import limpar_arquivos_antigos
from src.utils.caminhos import garantir_pastas


def _envelhecer(caminho, segundos):
    instante = time.time() - segundos
    os.utime(caminho, (instante, instante))


def test_remove_apenas_arquivos_antigos(pasta_static):
    garantir_pastas()
    pasta_csv = pasta_static / "files" / "csv_enviado"
    antigo = pasta_csv / "antigo.csv"
    recente = pasta_csv / "recente.csv"
    gitkeep = pasta_csv / ".gitkeep"
    for arquivo in (antigo, recente, gitkeep):
        arquivo.write_text("x")
    _envelhecer(antigo, 2 * 3600)
    _envelhecer(gitkeep, 2 * 3600)

    pasta_saida_antiga = pasta_static / "files" / "saidas" / "saidas_antiga"
    pasta_saida_antiga.mkdir()
    (pasta_saida_antiga / "mm_1.0mm.txt").write_text("x")
    _envelhecer(pasta_saida_antiga / "mm_1.0mm.txt", 2 * 3600)
    _envelhecer(pasta_saida_antiga, 2 * 3600)

    removidos = limpar_arquivos_antigos(idade_maxima_segundos=3600)

    assert removidos == 2
    assert not antigo.exists()
    assert not pasta_saida_antiga.exists()
    assert recente.exists()
    assert gitkeep.exists()


def test_pasta_com_arquivo_recente_e_mantida(pasta_static):
    garantir_pastas()
    pasta = pasta_static / "files" / "saidas" / "saidas_em_uso"
    pasta.mkdir()
    (pasta / "mm_1.0mm.txt").write_text("x")
    _envelhecer(pasta, 2 * 3600)

    assert limpar_arquivos_antigos(idade_maxima_segundos=3600) == 0
    assert pasta.exists()
