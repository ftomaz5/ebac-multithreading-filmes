# Catálogo de filmes com multithreading

**Aluno:** Flávio Tomaz  
**Curso:** Desenvolvedor Full Stack Python — EBAC

Comparei duas formas de coletar dados do catálogo fictício indicado no curso: uma thread e até dez threads. As duas execuções retornaram os mesmos 30 filmes.

| Execução | Tempo | Filmes |
| --- | ---: | ---: |
| Uma thread | 20,19 s | 30 |
| Até dez threads | 4,22 s | 30 |

Nesta rodada, a execução com várias threads levou cerca de 79% menos tempo. As threads permitem que outras requisições avancem enquanto uma delas espera a resposta do servidor. Os tempos podem variar de acordo com a conexão.

[Material de apoio da EBAC](https://github.com/havokkmorands/multithreading)
