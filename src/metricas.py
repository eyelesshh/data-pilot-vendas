"""Uma função por pergunta de negócio. O painel e o chat usam as mesmas funções."""
import pandas as pd


def filtrar(df, categoria=None, inicio=None, fim=None):
    if categoria:
        opcoes = {c.lower(): c for c in df["category"].unique()}
        if categoria.lower() not in opcoes:
            raise ValueError(f"Categoria desconhecida. Opções: {', '.join(sorted(opcoes.values()))}")
        df = df[df["category"] == opcoes[categoria.lower()]]
    if inicio:
        df = df[df["order_date"] >= pd.to_datetime(inicio, format="%Y-%m-%d")]
    if fim:
        df = df[df["order_date"] <= pd.to_datetime(fim, format="%Y-%m-%d")]
    return df


def concluidos(df, **filtros):
    df = filtrar(df, **filtros)
    return df[df["status"] == "concluído"]


def receita_total(df, **filtros):
    return round(float(concluidos(df, **filtros)["revenue"].sum()), 2)


def total_pedidos(df, **filtros):
    return int(concluidos(df, **filtros)["order_id"].nunique())


def ticket_medio(df, **filtros):
    pedidos = total_pedidos(df, **filtros)
    return round(receita_total(df, **filtros) / pedidos, 2) if pedidos else 0.0


def clientes_unicos(df, **filtros):
    return int(concluidos(df, **filtros)["customer_id"].nunique())


def receita_por_cliente(df, **filtros):
    clientes = clientes_unicos(df, **filtros)
    return round(receita_total(df, **filtros) / clientes, 2) if clientes else 0.0


def taxa_cancelamento(df, **filtros):
    """Única métrica que olha todos os pedidos: cancelados / total, em %."""
    df = filtrar(df, **filtros)
    return round(float((df["status"] == "cancelado").mean() * 100), 2) if len(df) else 0.0


def receita_por_mes(df, **filtros):
    df = concluidos(df, **filtros)
    serie = df.groupby(df["order_date"].dt.strftime("%Y-%m"))["revenue"].sum().round(2)
    return {mes: float(valor) for mes, valor in serie.items()}


def top_cidades(df, **filtros):
    serie = concluidos(df, **filtros).groupby("city")["revenue"].sum()
    return {cidade: round(float(v), 2) for cidade, v in serie.nlargest(5).items()}
