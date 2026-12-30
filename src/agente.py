"""Conversa com o modelo pelo OpenRouter, sem framework de agentes."""
import json
import os

import requests

from src.ferramentas import FERRAMENTAS, executar

URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_RODADAS = 5


class ErroNoChat(Exception):
    """Falha que pode ser mostrada ao usuário."""


def instrucoes(df):
    inicio, fim = df["order_date"].min(), df["order_date"].max()
    return (
        "Você é o Data Pilot, assistente de vendas de uma loja. Responda em português, em até três frases. "
        "Todo número da resposta precisa vir de uma ferramenta: nunca calcule nem estime. "
        "Se nenhuma ferramenta responder à pergunta, diga isso. "
        "Escreva valores em reais no formato R$ 1.234,56. "
        f"Os dados vão de {inicio:%Y-%m-%d} a {fim:%Y-%m-%d}."
    )


def chamar_modelo(mensagens):
    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise ErroNoChat("Configure a OPENROUTER_API_KEY no arquivo .env para usar o chat.")
    try:
        resposta = requests.post(
            URL,
            headers={"Authorization": f"Bearer {chave}"},
            json={"model": os.getenv("OPENROUTER_MODEL") or "openrouter/free",
                  "messages": mensagens, "tools": FERRAMENTAS},
            timeout=90,
        )
    except requests.RequestException as erro:
        raise ErroNoChat("Não consegui falar com o OpenRouter. Confira a internet e tente de novo.") from erro
    if resposta.status_code == 401:
        raise ErroNoChat("O OpenRouter recusou a chave. Confira o arquivo .env.")
    if resposta.status_code == 429:
        raise ErroNoChat("O limite do modelo gratuito foi atingido. Espere um pouco e tente de novo.")
    try:
        return resposta.json()["choices"][0]["message"]
    except (ValueError, KeyError, IndexError) as erro:
        raise ErroNoChat(f"O modelo falhou (código {resposta.status_code}). Tente de novo.") from erro


def responder(df, historico):
    """Devolve o texto da resposta e a lista de ferramentas usadas."""
    mensagens = [{"role": "system", "content": instrucoes(df)}, *historico]
    usadas = []
    for _ in range(MAX_RODADAS):
        mensagem = chamar_modelo(mensagens)
        chamadas = mensagem.get("tool_calls") or []
        if not chamadas:
            if not mensagem.get("content"):
                raise ErroNoChat("O modelo devolveu uma resposta vazia. Tente de novo.")
            return mensagem["content"], usadas
        mensagens.append({"role": "assistant", "content": mensagem.get("content") or "", "tool_calls": chamadas})
        for chamada in chamadas:
            nome = chamada["function"]["name"]
            saida = executar(df, nome, chamada["function"].get("arguments"))
            usadas.append({"ferramenta": nome, **saida})
            mensagens.append({"role": "tool", "tool_call_id": chamada["id"],
                              "content": json.dumps(saida, ensure_ascii=False)})
    raise ErroNoChat("O modelo não chegou a uma resposta. Reformule a pergunta.")
