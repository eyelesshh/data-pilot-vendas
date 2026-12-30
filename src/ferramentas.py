"""Ferramentas que o modelo pode chamar. Cada uma aponta para uma função de metricas.py."""
import json

from src import metricas

PARAMETROS = {
    "type": "object",
    "properties": {
        "categoria": {"type": "string", "enum": ["Casa", "Eletrônicos", "Esportes", "Livros", "Moda"],
                      "description": "Use só se a pergunta citar uma categoria."},
        "inicio": {"type": "string", "description": "Primeiro dia do período, no formato AAAA-MM-DD."},
        "fim": {"type": "string", "description": "Último dia do período, no formato AAAA-MM-DD."},
    },
    "required": [],
}

CATALOGO = {
    "receita_total": (metricas.receita_total, "Receita total em reais: quanto a loja vendeu ou faturou."),
    "total_pedidos": (metricas.total_pedidos, "Quantidade de pedidos concluídos."),
    "ticket_medio": (metricas.ticket_medio, "Ticket médio: valor médio por pedido, em reais."),
    "clientes_unicos": (metricas.clientes_unicos, "Quantos clientes diferentes compraram."),
    "receita_por_cliente": (metricas.receita_por_cliente,
                            "Receita média por cliente, em reais. Não confunda com ticket médio, que é por pedido."),
    "taxa_cancelamento": (metricas.taxa_cancelamento, "Percentual de pedidos cancelados sobre todos os pedidos."),
    "receita_por_mes": (metricas.receita_por_mes,
                        "Receita de cada mês, em reais. Use para evolução, melhor mês ou pior mês."),
    "top_cidades": (metricas.top_cidades, "As cinco cidades com maior receita, em reais."),
}

FERRAMENTAS = [
    {"type": "function", "function": {"name": nome, "description": descricao, "parameters": PARAMETROS}}
    for nome, (_, descricao) in CATALOGO.items()
]


def executar(df, nome, argumentos):
    """Roda a ferramenta pedida. Erros voltam como texto, para o modelo poder se corrigir."""
    if nome not in CATALOGO:
        return {"erro": f"Ferramenta desconhecida: {nome}"}
    try:
        recebidos = json.loads(argumentos or "{}") or {}
        filtros = {k: v for k, v in recebidos.items() if k in PARAMETROS["properties"] and v}
        return {"resultado": CATALOGO[nome][0](df, **filtros), "filtros": filtros}
    except (ValueError, TypeError, AttributeError) as erro:
        return {"erro": str(erro)}
