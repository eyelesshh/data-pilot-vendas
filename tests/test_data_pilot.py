import json

import pandas as pd
import pytest

from src import agente, metricas
from src.ferramentas import CATALOGO, executar
from src.preparo import carregar, limpar, salvar


@pytest.fixture
def bruto():
    colunas = ["order_id", "order_date", "customer_id", "city", "category", "product",
               "quantity", "unit_price", "status"]
    return pd.DataFrame([
        ["P1", "2025-01-10", "C1", "Recife", "Moda", "Tênis", 2, 100.5, "Concluido"],
        ["P1", "2025-01-10", "C1", "Recife", "Moda", "Tênis", 2, 100.5, "Concluido"],
        ["P2", "05/02/2025", "C1", "Curitiba", "Casa", "Panela", 1, 50.0, " CONCLUÍDO "],
        ["P3", "2025-02-20", "C2", "Recife", "Moda", "Bolsa", 1, 80.0, "Cancelado"],
        ["P4", "2025-03-01", "C3", "Recife", "Moda", "Bolsa", 1, 49.0, "concluído"],
    ], columns=colunas)


@pytest.fixture
def df(bruto):
    return limpar(bruto)


def test_limpeza(df):
    assert len(df) == 4
    assert set(df["status"]) == {"concluído", "cancelado"}
    assert df.loc[df["order_id"] == "P2", "order_date"].iloc[0] == pd.Timestamp("2025-02-05")


def test_salvar_e_ler_mantem_os_numeros(df, tmp_path):
    salvar(df, tmp_path / "limpo.csv")
    assert "100,5" in (tmp_path / "limpo.csv").read_text(encoding="utf-8")
    assert metricas.receita_total(carregar(tmp_path / "limpo.csv")) == metricas.receita_total(df)


def test_metricas(df):
    assert metricas.receita_total(df) == 300.0
    assert metricas.total_pedidos(df) == 3
    assert metricas.ticket_medio(df) == 100.0
    assert metricas.clientes_unicos(df) == 2
    assert metricas.receita_por_cliente(df) == 150.0
    assert metricas.taxa_cancelamento(df) == 25.0
    assert metricas.receita_por_mes(df) == {"2025-01": 201.0, "2025-02": 50.0, "2025-03": 49.0}
    assert metricas.top_cidades(df) == {"Recife": 250.0, "Curitiba": 50.0}


def test_filtros(df):
    assert metricas.receita_total(df, categoria="moda") == 250.0
    assert metricas.receita_total(df, inicio="2025-02-01", fim="2025-02-28") == 50.0
    assert metricas.ticket_medio(df, inicio="2030-01-01") == 0.0


@pytest.mark.parametrize("nome", CATALOGO)
def test_ferramenta_devolve_o_mesmo_numero_do_painel(df, nome):
    assert executar(df, nome, '{"categoria": "Moda"}')["resultado"] == getattr(metricas, nome)(df, categoria="Moda")


def test_ferramenta_com_erro(df):
    assert "erro" in executar(df, "apagar_tudo", "{}")
    assert "erro" in executar(df, "receita_total", '{"categoria": "Carros"}')
    assert "erro" in executar(df, "receita_total", '{"inicio": "janeiro"}')
    assert "erro" in executar(df, "receita_total", "isto não é json")


def test_agente_executa_a_ferramenta_pedida(df, monkeypatch):
    """Usa respostas simuladas: testa o ciclo do código, não a escolha do modelo real."""
    recebidas = []
    pedido = {"id": "1", "function": {"name": "receita_total", "arguments": '{"categoria": "Moda"}'}}
    roteiro = iter([{"content": None, "tool_calls": [pedido]}, {"content": "Moda vendeu R$ 250,00."}])

    def modelo_simulado(mensagens):
        recebidas.append(list(mensagens))
        return next(roteiro)

    monkeypatch.setattr(agente, "chamar_modelo", modelo_simulado)
    texto, usadas = agente.responder(df, [{"role": "user", "content": "Quanto Moda vendeu?"}])
    assert texto == "Moda vendeu R$ 250,00."
    assert usadas[0]["ferramenta"] == "receita_total"
    assert json.loads(recebidas[1][-1]["content"])["resultado"] == 250.0


def test_sem_chave_avisa(df, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(agente.ErroNoChat, match="OPENROUTER_API_KEY"):
        agente.responder(df, [{"role": "user", "content": "oi"}])
