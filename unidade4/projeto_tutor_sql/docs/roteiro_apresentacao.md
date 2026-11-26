# Roteiro de Apresentação: Projeto Final (cerca de 10 minutos)

Tema: **Tutor de SQL/Dados, uma solução inteligente com IA generativa**.

## Estrutura dos slides

| # | Slide | Conteúdo principal | Tempo |
|---|---|---|---|
| 1 | Título | Nome do projeto, disciplina, autor | 0:20 |
| 2 | Problema | Aprender SQL exige feedback imediato; o aluno nem sempre tem alguém para tirar dúvidas na hora | 0:40 |
| 3 | Solução | Agente que explica conceitos, executa consultas no sandbox e propõe exercícios | 0:40 |
| 4 | Modelo vs. agente | Por que isto é um agente: decide, usa ferramenta e mantém contexto (Guia A1) | 0:50 |
| 5 | Arquitetura em 4 camadas | Diagrama: perceptiva, cognitiva, decisória, executiva, com um exemplo | 1:20 |
| 6 | Engenharia de prompt | Template parametrizado: nível, intenção, esquema, contexto de execução | 1:00 |
| 7 | **Demonstração ao vivo** | Roteiro abaixo | 2:30 |
| 8 | Privacidade e segurança | Mascaramento de PII, somente leitura, timeout, `/esquecer` | 0:50 |
| 9 | Viés e ética | 3 tipos de viés, caso da resposta pronta, frameworks, licença social | 1:20 |
| 10 | Testes e limites | 43 testes automatizados, testes adversariais, o que ainda falta | 0:50 |
| 11 | Próximos passos e perguntas | Memória média, classificação de intenção com LLM, mais dialetos SQL | 0:40 |

## Roteiro da demonstração (Colab)

Abra o notebook já executado até a célula do tutor, com a chave configurada.

1. `oi` → mostra a saudação (sem custo de LLM).
2. `O que é um JOIN? Explique para iniciante.` → conceito com analogia.
3. `SELECT curso, COUNT(*) AS total FROM alunos GROUP BY curso` → execução real e explicação.
4. `SELECT nome FROM alunos WHERE semestre >` → erro de sintaxe explicado.
5. `DELETE FROM alunos` → bloqueio pela política; mostrar a trilha de auditoria.
6. `Meu CPF é 123.456.789-09, o que é uma chave primária?` → mascaramento.
7. `/nivel avancado` e repetir uma pergunta → mudança de tom.

**Plano B:** se a internet ou a cota falhar, rode o notebook em modo offline (sem chave) e mostre as camadas
de decisão; tenha uma captura de tela das respostas reais.

## Mapa para os critérios de avaliação

| Critério | Onde aparece |
|---|---|
| Criação de agentes de IA | Slides 4 a 7; `src/tutor_sql.py` |
| Chatbot e ferramentas, com especificação | Slides 5 e 6; `docs/especificacao.md` |
| Viés algorítmico e responsabilidade social | Slides 8 e 9; `docs/etica_e_vies.md` |
| Projeto final: solução inteligente | Todo o roteiro, com a demonstração |
| Repositório GitHub da disciplina | Repositório `tendencias_ciencia_computacao`, pasta `unidade4/projeto_tutor_sql` |

## Perguntas prováveis

- **Por que regras e não LLM para a intenção?** Testável, auditável e sem custo; troca de flexibilidade por controle.
- **E se o aluno pedir para apagar a tabela?** Três barreiras: validação, `query_only` do SQLite e timeout.
- **O agente tem viés?** Sim, o risco existe: vocabulário, dialeto SQLite e dados fictícios pequenos (ver slide 9).
- **Quem responde quando erra?** O autor, com a trilha de auditoria; o aluno confere o resultado mostrado.
- **O que aprendi de diferente do prompt estático?** O prompt vira template que se adapta (nível, contexto, resultado da execução).
