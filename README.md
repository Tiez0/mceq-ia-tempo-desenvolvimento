# Assistentes de IA e tempo de conclusão de uma tarefa de programação

Projeto Final de **Métodos de Computação Experimental e Quantitativa (12576)** – PUC-Campinas, 2º semestre de 2026.
Equipe: Nicolas Marques Linares (RA 24015266) e Pedro Tiezo Sales Shimizu (RA 24005158).

## Pergunta

Em desenvolvedores que fizeram a mesma tarefa de evolução de uma aplicação Java/Spring Boot, o uso de um
assistente de IA está associado a **menor tempo de conclusão**, comparado ao desenvolvimento sem assistente?

- H0: µ_IA = µ_sem  ·  H1: µ_IA < µ_sem (unilateral, α = 0,05)
- Estudo **observacional**: os grupos não foram sorteados (conclusões de associação, não de causa).
- Plano de análise registrado antes de rodar os testes: [`PROTOCOLO.md`](PROTOCOLO.md).

## Origem dos dados

| Item | Valor |
|---|---|
| Artigo | Borg et al. (2026). *Echoes of AI: Investigating the downstream effects of AI assistants on software maintainability*. Empirical Software Engineering 31(6), 161. DOI [10.1007/s10664-026-10889-1](https://doi.org/10.1007/s10664-026-10889-1) |
| Pacote de replicação | [github.com/codescene-research/echoes-of-ai-emse-2025](https://github.com/codescene-research/echoes-of-ai-emse-2025), commit `472ebca6d20af5d6de4264897ba98220ce521fd0` (11/12/2025); DOI indicado no artigo: 10.5281/zenodo.17977295 |
| Arquivo usado | `data/task1_preprocessed.csv` (Fase 1, 76 soluções válidas; colunas descritas no `data/README.md` do pacote) |
| Licença | MIT (permite uso e redistribuição) |
| Data de acesso | 04/12/2026 |
| SHA-256 do arquivo | `28549b49fef44dce839ced07ed9955861fef5d51191a574a484190d9c921f1c9` |

## Como reexecutar

```bash
git clone https://github.com/Tiez0/mceq-ia-tempo-desenvolvimento.git
cd mceq-ia-tempo-desenvolvimento
python -m pip install -r requirements.txt   # Python 3.12
python analise.py
```

O script vai do dado bruto aos números e à figura do artigo:

1. baixa o CSV do commit fixo para `dados/brutos/` (se ainda não existir) e confere o SHA-256 (o script para se o arquivo for diferente do analisado);
2. gera `dados/limpos/fase1_limpo.csv` (decisões de limpeza comentadas no próprio script);
3. roda descritiva, Shapiro-Wilk, t de Welch, Mann-Whitney, tamanhos de efeito e IC bootstrap (semente `default_rng(2026)`);
4. grava em `resultados/`: `resultados.json` (todos os números do artigo), `descritiva.csv` (Tabela 1) e `figura1_tempo.png` (Figura 1).

Os dados brutos nunca são editados à mão. Para baixar de novo, apague `dados/brutos/task1_preprocessed.csv` e rode o script.

## Resultado principal

| Grupo | n | Mediana (min) | Média (min) |
|---|---|---|---|
| Sem IA | 32 | 219,5 | 267,2 |
| Com IA | 36 | 152,0 | 186,0 |

Shapiro-Wilk rejeitou a normalidade nos dois grupos, então, pela regra do protocolo, a decisão é do
Mann-Whitney unilateral: U = 334, p = 0,0015, A de Vargha–Delaney = 0,29 (IC 95%: 0,17 a 0,42).
Redução de 30,7% na mediana (IC 95%: 13,0% a 53,1%). H0 rejeitada ao nível de 5%.
