"""Gera data/sales.csv: vendas fictícias de uma loja, com sujeiras propositais."""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PRODUTOS = {
    "Eletrônicos": {"Fone Bluetooth": 189.9, "Teclado sem fio": 149.9, "Caixa de som": 259.9},
    "Casa": {"Luminária": 89.9, "Jogo de panelas": 329.9, "Cafeteira": 219.9},
    "Moda": {"Camiseta": 59.9, "Tênis": 279.9, "Mochila": 159.9},
    "Esportes": {"Bola": 99.9, "Tapete de yoga": 79.9, "Garrafa térmica": 69.9},
    "Livros": {"Romance": 44.9, "Livro técnico": 119.9, "Infantil": 34.9},
}
CIDADES = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Campo Grande",
           "Três Lagoas", "Salvador", "Recife"]
STATUS = {"concluído": ["concluído", "Concluido", "CONCLUÍDO "],
          "cancelado": ["cancelado", "Cancelado", " CANCELADO"],
          "pendente": ["pendente", "Pendente"]}


def gerar(n=1200, seed=42):
    rng = np.random.default_rng(seed)
    dias = pd.date_range("2025-01-01", "2025-12-31")
    # novembro e dezembro vendem mais
    peso_dia = np.where(dias.month >= 11, 1.8, 1.0)
    datas = rng.choice(dias, n, p=peso_dia / peso_dia.sum())
    linhas = []
    for i, dia in enumerate(sorted(datas), start=1):
        dia = pd.Timestamp(dia)
        categoria = str(rng.choice(list(PRODUTOS), p=[0.28, 0.22, 0.22, 0.16, 0.12]))
        produto = str(rng.choice(list(PRODUTOS[categoria])))
        status = str(rng.choice(list(STATUS), p=[0.84, 0.11, 0.05]))
        linhas.append({
            "order_id": f"P{i:05d}",
            "order_date": dia.strftime("%d/%m/%Y" if rng.random() < 0.3 else "%Y-%m-%d"),
            "customer_id": f"C{rng.integers(1, 401):04d}",
            "city": str(rng.choice(CIDADES, p=[0.25, 0.17, 0.14, 0.12, 0.1, 0.08, 0.08, 0.06])),
            "category": categoria,
            "product": produto,
            "quantity": int(rng.choice([1, 2, 3, 4], p=[0.6, 0.25, 0.1, 0.05])),
            "unit_price": PRODUTOS[categoria][produto],
            "status": str(rng.choice(STATUS[status])),
        })
    df = pd.DataFrame(linhas)
    return pd.concat([df, df.sample(25, random_state=seed)]).sample(frac=1, random_state=seed)


if __name__ == "__main__":
    destino = RAIZ / "data" / "sales.csv"
    destino.parent.mkdir(exist_ok=True)
    gerar().to_csv(destino, index=False, encoding="utf-8")
    print("Base criada em", destino)
