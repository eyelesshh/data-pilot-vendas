"""Limpa a base bruta e salva a versão usada pelo painel e pelo chat."""
from pathlib import Path

import pandas as pd

DADOS = Path(__file__).resolve().parents[1] / "data"
BRUTO = DADOS / "sales.csv"
LIMPO = DADOS / "sales_clean.csv"


def ler_data(texto):
    formato = "%d/%m/%Y" if "/" in texto else "%Y-%m-%d"
    return pd.to_datetime(texto, format=formato, errors="coerce")


def limpar(df):
    df = df.drop_duplicates().copy()
    df["order_date"] = pd.to_datetime(df["order_date"].astype(str).map(ler_data))
    df["status"] = df["status"].str.strip().str.lower().replace({"concluido": "concluído"})
    df = df.dropna(subset=["order_date", "quantity", "unit_price"])
    df = df.drop_duplicates(subset="order_id")
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    return df.sort_values("order_id").reset_index(drop=True)


def salvar(df, caminho=LIMPO):
    df.to_csv(caminho, sep=";", decimal=",", index=False, encoding="utf-8")


def carregar(caminho=LIMPO):
    return pd.read_csv(caminho, sep=";", decimal=",", parse_dates=["order_date"], encoding="utf-8")


if __name__ == "__main__":
    bruto = pd.read_csv(BRUTO)
    limpo = limpar(bruto)
    salvar(limpo)
    print(f"{len(bruto)} linhas lidas, {len(limpo)} pedidos salvos em {LIMPO.name}")
