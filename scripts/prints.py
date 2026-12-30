"""Abre o app e salva os prints em docs/. O print da conversa exige OPENROUTER_API_KEY."""
import os
import subprocess
import sys
import time
from pathlib import Path

import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[1]
URL = "http://localhost:8599"
PERGUNTA = "Qual foi a receita total e quais cidades mais venderam?"


def main():
    load_dotenv(RAIZ / ".env")
    (RAIZ / "docs").mkdir(exist_ok=True)
    app = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless=true",
                            "--server.port=8599", "--browser.gatherUsageStats=false"], cwd=RAIZ)
    try:
        for _ in range(60):
            try:
                if requests.get(URL + "/_stcore/health", timeout=2).ok:
                    break
            except requests.RequestException:
                time.sleep(1)
        with sync_playwright() as p:
            navegador = p.chromium.launch(channel=os.getenv("NAVEGADOR") or None)
            pagina = navegador.new_page(viewport={"width": 1280, "height": 1150}, locale="pt-BR")
            pagina.goto(URL)
            pagina.locator(".js-plotly-plot").nth(1).wait_for(timeout=60000)
            pagina.wait_for_timeout(2000)
            pagina.screenshot(path=RAIZ / "docs" / "painel.png")
            print("docs/painel.png salvo")
            if os.getenv("OPENROUTER_API_KEY"):
                pagina.get_by_text("Conversa", exact=True).click()
                campo = pagina.get_by_test_id("stChatInputTextArea")
                campo.fill(PERGUNTA)
                campo.press("Enter")
                # só salva se o modelo respondeu usando uma ferramenta
                pagina.get_by_text("Cálculos usados").wait_for(timeout=240000)
                pagina.wait_for_timeout(2000)
                pagina.screenshot(path=RAIZ / "docs" / "conversa.png")
                print("docs/conversa.png salvo")
            else:
                print("Sem OPENROUTER_API_KEY: print da conversa não foi gerado")
            navegador.close()
    finally:
        app.terminate()


if __name__ == "__main__":
    main()
