import os
import importlib
from fastapi.testclient import TestClient


def test_salvar_e_endpoints(tmp_path, monkeypatch):
    # Use um DB temporário isolado para o teste
    db_path = tmp_path / "test_market.db"
    monkeypatch.setenv("DB_NAME", str(db_path))

    # Importa/Recarrega o módulo para que ele use a nova variável de ambiente
    import main as m
    importlib.reload(m)

    # Inicializa DB e insere um registro de teste
    m.init_db()
    m.salvar_dados("TEST", 1.23, 4.56)

    # Testa o endpoint /dados
    client = TestClient(m.app)
    res = client.get("/dados?limit=10")
    assert res.status_code == 200
    data = res.json()
    assert "historico" in data
    assert any(item["ticker"] == "TEST" for item in data["historico"])

    # Testa endpoints de controle do loop
    res = client.get("/controle/parar")
    assert res.status_code == 200
    assert m.loop_ativo is False

    res = client.get("/controle/iniciar")
    assert res.status_code == 200
    assert m.loop_ativo is True
