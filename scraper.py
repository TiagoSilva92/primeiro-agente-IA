import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

BASE_URL = "https://www.redbullbragantino.com/br-pt"
HEADERS = {"User-Agent": "Mozilla/5.0 Chrome/124.0.0.0", "Accept-Language": "pt-BR"}


def buscar_proximos_jogos():
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page()
        pagina.goto(f"{BASE_URL}/jogos", wait_until="networkidle", timeout=40000)
        pagina.wait_for_timeout(2000)
        try:
            pagina.click("text=Masculino", timeout=5000)
            pagina.wait_for_timeout(2000)
        except Exception:
            pass
        texto = pagina.inner_text("body")
        navegador.close()

    linhas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if linha:
            linhas.append(linha)

    home = requests.get(BASE_URL, headers=HEADERS, timeout=20)
    soup = BeautifulSoup(home.text, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    home_linhas = []
    for linha in soup.get_text("\n").splitlines():
        linha = linha.strip()
        if linha:
            home_linhas.append(linha)

    return {
        "jogos": "\n".join(linhas)[:4000],
        "home": "\n".join(home_linhas[:300])[:2000],
    }


def buscar_jogadores():
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page()
        pagina.goto(f"{BASE_URL}/jogadores", wait_until="networkidle", timeout=40000)
        pagina.wait_for_timeout(2000)
        texto = pagina.inner_text("body")
        navegador.close()

    linhas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if linha:
            linhas.append(linha)

    return {"jogadores": "\n".join(linhas)[:5000]}


def buscar_ingressos():
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page()
        pagina.goto("https://ingressos.redbullbragantino.com.br/", wait_until="networkidle", timeout=40000)
        pagina.wait_for_timeout(2000)
        texto = pagina.inner_text("body")
        navegador.close()

    linhas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if linha:
            linhas.append(linha)

    home = requests.get(BASE_URL, headers=HEADERS, timeout=20)
    soup = BeautifulSoup(home.text, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    home_linhas = []
    for linha in soup.get_text("\n").splitlines():
        linha = linha.strip()
        if linha:
            home_linhas.append(linha)

    return {
        "ingressos": "\n".join(linhas)[:3000],
        "home": "\n".join(home_linhas[:300])[:1500],
        "link": "https://ingressos.redbullbragantino.com.br/",
    }


def buscar_socio():
    with sync_playwright() as p:
        navegador = p.chromium.launch(headless=True)
        pagina = navegador.new_page()
        pagina.goto(f"{BASE_URL}/massa-bruta", wait_until="networkidle", timeout=40000)
        pagina.wait_for_timeout(2000)
        texto = pagina.inner_text("body")
        navegador.close()

    linhas = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if linha:
            linhas.append(linha)

    return {"socio": "\n".join(linhas)[:5000]}
