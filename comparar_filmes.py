"""Compara coleta sequencial e concorrente no catálogo de prática da EBAC.

Para rodar: python -m pip install lxml; python comparar_filmes.py
Execute em uma pasta de teste: o script gera movies.csv nela.
"""
import csv
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen

from lxml import html

CATALOGO = "https://havokkmorands.github.io/movie-catalog/"
CAMPOS = ("titulo", "lancamento", "nota", "sinopse")
SELETORES = ("title", "release", "rating", "synopsis")


def ler_pagina(url):
    with urlopen(url, timeout=20) as resposta:
        return html.fromstring(resposta.read().decode("utf-8"))


def listar_filmes():
    pagina = ler_pagina(CATALOGO)
    links = []
    for item in pagina.xpath('//*[@data-testid="movies-list"]//a[@data-testid="movie-link"][@href]'):
        url = urljoin(CATALOGO, item.get("href"))
        destino = urlsplit(url)
        if (destino.scheme == "https"
                and destino.netloc == urlsplit(CATALOGO).netloc
                and destino.path.startswith("/movie-catalog/")):
            links.append(url)
    links = list(dict.fromkeys(links))
    if not links:
        raise RuntimeError("Nenhum filme foi encontrado no catálogo.")
    return links


def coletar_filme(url):
    secoes = ler_pagina(url).xpath('//*[@data-testid="movie-detail"]')
    if not secoes:
        raise ValueError(f"Página sem dados do filme: {url}")
    dados = []
    for seletor in SELETORES:
        elementos = secoes[0].xpath('.//*[@data-testid=$campo]', campo=f"movie-{seletor}")
        valor = " ".join(elementos[0].text_content().split()) if elementos else ""
        if not valor:
            raise ValueError(f"Campo {seletor} vazio em {url}")
        dados.append(valor)
    for i, prefixo in enumerate(("Lançamento:", "Nota:", "Sinopse:"), start=1):
        dados[i] = dados[i].removeprefix(prefixo).strip()
    return dados


def comparar():
    links = listar_filmes()
    inicio = perf_counter()
    sequencial = [coletar_filme(url) for url in links]
    t_seq = perf_counter() - inicio

    limite = min(10, len(links))
    inicio = perf_counter()
    with ThreadPoolExecutor(max_workers=limite) as equipe:
        concorrente = list(equipe.map(coletar_filme, links))
    t_conc = perf_counter() - inicio

    if sequencial != concorrente:
        raise RuntimeError("Os resultados das duas coletas não são iguais.")
    with open("movies.csv", "w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(CAMPOS)
        escritor.writerows(concorrente)

    print(f"Mesmos {len(links)} filmes nas duas coletas.")
    print(f"Sequencial: {t_seq:.2f} s")
    print(f"Concorrente ({limite} threads): {t_conc:.2f} s")
    print("Resultado: movies.csv")


if __name__ == "__main__":
    comparar()
