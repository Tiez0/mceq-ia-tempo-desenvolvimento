# Protocolo do Projeto Final (MCEQ 12576 – PUC-Campinas, 2º sem. 2026)

Registrado em **04/12/2026**, **antes** de rodar qualquer teste inferencial ou de comparar os grupos.
Até este momento a equipe só inspecionou a estrutura da base (colunas, unidades, contagens gerais).
Declaração de transparência: o resultado agregado publicado pelos autores originais
(mediana 30,7% menor com IA, Wilcoxon p = 0,0029, δ de Cliff = −0,42) já era conhecido pela
equipe, porque está no resumo do artigo de origem. A análise abaixo é uma reanálise com teste,
direção e critérios fixados aqui; tudo o que não está neste protocolo será rotulado como exploratório.

| Campo | Conteúdo |
|---|---|
| **EQUIPE / MEMBROS** | Nicolas Marques Linares (RA 24015266); Pedro Tiezo Sales Shimizu (RA 24005158) |
| **PROBLEMA (lacuna)** | A adoção de assistentes de programação com IA é decidida muitas vezes por opinião. Os resultados publicados sobre tempo de tarefa divergem (Peng et al., 2023: 55,8% mais rápido; Becker et al., 2025: 19% mais lento), boa parte da evidência é de percepção autorrelatada, e o papel da experiência do desenvolvedor como moderador continua pouco testado. |
| **PERGUNTA DE PESQUISA** | Em desenvolvedores que realizaram a mesma tarefa de evolução de uma aplicação Java/Spring Boot (Fase 1 de Borg et al., 2026), o uso de um assistente de IA está associado a menor tempo de conclusão da tarefa, comparado ao desenvolvimento sem assistente? Essa associação difere entre níveis de proficiência em Java? |
| **H0** | µ_IA = µ_sem (tempo médio de conclusão igual nos dois grupos) |
| **H1 (unilateral)** | µ_IA < µ_sem (quem usou assistente concluiu em tempo médio menor). Unilateral porque a literatura agregada aponta a direção (Maier et al., 2026). |
| **H2 (secundária, exploratória)** | A diferença (sem − IA) difere entre não avançados (Beginner + Intermediate) e avançados (Advanced). Tratada como **exploratória**: a disciplina não cobriu análise com dois fatores e a célula de iniciantes é pequena. Só descritiva por estrato (medianas, A de Vargha–Delaney com IC bootstrap), sem decisão por p-valor. |
| **VI (fator) e níveis** | Uso de assistente de IA na tarefa: coorte AI-devs (`ai = True`) × !AI-devs (`ai = False`). |
| **VD e unidade** | Tempo de conclusão da tarefa, em **minutos** = `clean_time` / 60 (a coluna está em segundos). |
| **CONTROLE / MODERADORA** | Controle (pelo desenho original): mesma tarefa, mesma base de código, mesmo conjunto de testes de aceitação; só entram soluções aprovadas nos testes. Moderadora: proficiência em Java autorrelatada (Q1-5: Beginner / Intermediate / Advanced). |
| **O QUE MUDOU EM RELAÇÃO À FICHA (Marco 1, 02/11/2026)** | (1) Fonte: o experimento próprio previsto foi substituído por dados públicos, por exigência da regra R4 do roteiro. (2) População: estudantes de ES → desenvolvedores, em sua maioria profissionais (só 1 estudante na base). (3) Ferramenta: GitHub Copilot → qualquer assistente de IA (Copilot, ChatGPT, Cursor etc.). (4) Tipo de estudo: experimento com sorteio → **observacional** (as coortes da Fase 1 foram formadas pela preferência e pelo hábito de uso de IA, não por sorteio). (5) Experiência: iniciante × avançado → proficiência em Java, agrupada em não avançado × avançado. Problema, direção de H1 e papel da moderadora foram mantidos. |
| **BASE ESCOLHIDA** | Pacote de replicação de Borg et al. (2026), *Echoes of AI*, Empirical Software Engineering 31, 161, DOI 10.1007/s10664-026-10889-1. Repositório `github.com/codescene-research/echoes-of-ai-emse-2025`, commit `472ebca6d20af5d6de4264897ba98220ce521fd0` (11/12/2025); DOI do pacote indicado no artigo: 10.5281/zenodo.17977295. Arquivo: `data/task1_preprocessed.csv`. Licença MIT. Acesso em 04/12/2026. |
| **JUSTIFICATIVA DA BASE** | Proveniência: artigo revisado por pares + repositório com commit fixo e DOI. Documentação: `data/README.md` descreve cada coluna. Licença MIT permite uso e redistribuição. Tamanho: 76 soluções válidas na Fase 1 (68 com tempo utilizável). VI e VD existem na base. Medição descrita no artigo (sistema de submissão; correções por e-mail; corte em 16 h). |
| **TIPO DE ESTUDO** | Observacional (sem afirmações causais). |
| **DESENHO** | 2 grupos independentes (k = 2). |
| **UNIDADE DE ANÁLISE E n POR GRUPO** | Participante (uma solução da Fase 1). n esperado: 36 com IA e 32 sem IA (após a regra dos autores de excluir tempos > 16 h). |
| **TESTE PREVISTO, α E ESTATÍSTICA** | t de Welch unilateral (H1: µ_IA < µ_sem), α = 0,05, sobre o tempo em minutos. Pressupostos verificados com Shapiro-Wilk por grupo (α = 0,05) e razão entre desvios-padrão. |
| **TESTE ALTERNATIVO (se pressupostos falharem)** | Mann-Whitney unilateral (alternativa: tempos com IA estocasticamente menores). **Regra de decisão:** se Shapiro-Wilk rejeitar a normalidade em pelo menos um grupo, a decisão sobre H0 é tomada pelo Mann-Whitney. Os dois testes são relatados de qualquer forma. |
| **TAMANHO DE EFEITO E IC** | Welch: diferença de médias (min) com IC 95% de Welch e d de Cohen. Mann-Whitney: A de Vargha–Delaney, A = P(T_IA > T_sem), com IC 95% bootstrap; diferença de medianas (min) e redução percentual da mediana com IC 95% bootstrap (10 000 reamostras, semente `default_rng(2026)`). Gráfico: boxplot com os pontos individuais. |
| **ANÁLISES EXPLORATÓRIAS PREVISTAS** | (E1) H2 por estrato de proficiência (descritiva). (E2) Sensibilidade: repetir o teste decisivo só com quem declarou ter feito a tarefa sem interrupção (Q2-1 = "Yes"). (E3) Conferência de reprodução: recalcular o p-valor bilateral e o δ de Cliff publicados pelos autores. |
| **AMEAÇAS À VALIDADE INICIAIS** | Conclusão: n moderado; dados assimétricos (por isso o teste alternativo). Interna: autosseleção (AI-devs são usuários habituais que preferem IA; podem diferir em proficiência e motivação); tempos de sessões interrompidas corrigidos por estimativa enviada por e-mail. Construção: tempo como proxy de produtividade; "uso de IA" heterogêneo (ferramentas e frequência variadas). Externa: maioria de profissionais, uma tarefa Java/Spring Boot, ferramentas do fim de 2024; não generalizar para estudantes nem para agentes de código atuais. |
