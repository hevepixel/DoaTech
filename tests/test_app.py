import pytest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app as sistema


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    banco_teste = tmp_path / "teste.db"
    monkeypatch.setattr(sistema, "DB", banco_teste)
    sistema.iniciar_banco()

    sistema.app.config["TESTING"] = True

    with sistema.app.test_client() as cliente:
        yield cliente


def test_pagina_inicial(cliente):
    resposta = cliente.get("/")
    assert resposta.status_code == 200


def test_pagina_estoque(cliente):
    resposta = cliente.get("/estoque")
    assert resposta.status_code == 200


def test_pagina_cadastro(cliente):
    resposta = cliente.get("/cadastro")
    assert resposta.status_code == 200