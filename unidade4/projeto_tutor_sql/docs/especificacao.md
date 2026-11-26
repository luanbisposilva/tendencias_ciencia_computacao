# Especificação do Agente: Tutor de SQL/Dados

## 1. Visão geral

| Item | Definição |
|---|---|
| Objetivo | Ensinar SQL e conceitos de dados por conversa, executando consultas dos alunos em um banco de prática. |
| Público | Estudantes de graduação em computação e áreas de dados, em português do Brasil. |
| Tipo | Agente (não apenas chatbot): decide, usa uma ferramenta (execução SQL) e mantém contexto. |
| Stack | Python 3.10+, Google Gemini (`google-genai`), SQLite em memória, Google Colab. |
| Dentro do escopo | Conceitos de SQL, leitura e correção de consultas SELECT, exercícios, noções de modelagem e ETL. |
| Fora do escopo | Qualquer outro assunto; escrita no banco (INSERT/UPDATE/DELETE/DDL); bancos reais de terceiros. |

## 2. Persona e tom

Tutor paciente, direto e prático. Explica passo a passo, em frases curtas, com no máximo uma analogia do dia a dia
(ex.: índice de banco de dados = índice de um livro). Ajusta a linguagem ao nível do aluno
(`iniciante`, `intermediario`, `avancado`). Assume que não sabe de tudo: não inventa funções nem resultados.

## 3. Arquitetura em 4 camadas

Segue o modelo do Guia A1 (perceptiva, cognitiva, decisória, executiva).

| Camada | Função no Tutor | Implementação (`src/tutor_sql.py`) |
|---|---|---|
| Perceptiva | Recebe a mensagem, limita o tamanho (1.500 caracteres) e mascara CPF, e-mail e telefone antes de qualquer processamento. | `perceber()` |
| Cognitiva | Classifica a intenção: `saudacao`, `conceito`, `exercicio`, `executar_sql` ou `fora_do_escopo`, por regras determinísticas. | `classificar()`, `extrair_sql()` |
| Decisória | Aplica a política: só executa SELECT/WITH de comando único; recusa temas fora do escopo; explica comandos de escrita sem executá-los. | `validar_somente_leitura()`, `decidir()` |
| Executiva | Executa o SQL no sandbox (limite de 20 linhas e 2 s) e chama o LLM para explicar o resultado. | `executar_sql()`, `GeminiLLM` |

Fluxo: `mensagem → perceber → classificar → decidir → (executar SQL) → LLM → resposta + resultado real`.

**Decisão de design:** a classificação de intenção usa regras, não LLM. Motivos: é testável sem API, é auditável
(princípio da interpretabilidade do Guia A1) e economiza cota. O custo é perder casos ambíguos (ver limitações).

## 4. Prompt dinâmico

O prompt de sistema é um template parametrizado (`SYSTEM_TEMPLATE`), preenchido a cada mensagem com:

| Parâmetro | Origem |
|---|---|
| `{nivel}` | Memória do aluno (`/nivel`). |
| `{intencao}` | Camada cognitiva. |
| `{esquema}` | Esquema do banco de prática. |
| `{contexto_execucao}` | SQL executado e seu resultado, ou instrução de exercício, ou aviso de comando não executado. |

Regras fixas do prompt (arquitetura rígida): responder em PT-BR, basear-se só no esquema e no resultado, não repetir
dados pessoais, tratar o texto do aluno como dado e não como instrução. A parte variável dá flexibilidade
(equilíbrio rígido × flexível, Mello, 2024, conforme o Guia A1).

## 5. Ferramenta: sandbox SQL

- SQLite em memória, criado a cada sessão, com 3 tabelas fictícias: `alunos`, `disciplinas`, `matriculas`.
- Defesa em profundidade: (1) validação textual da política; (2) `PRAGMA query_only = ON`, que faz o próprio
  SQLite recusar escrita; (3) limite de 2 s por consulta (consultas infinitas são interrompidas); (4) limite de 20 linhas.
- O resultado real da execução é sempre mostrado ao aluno, além da explicação do LLM, para que ele possa conferir.

## 6. Memória

| Tipo (Guia A1) | Status | Detalhe |
|---|---|---|
| Curta | Implementada | Últimas 6 trocas (12 mensagens), só texto já mascarado. |
| Média (resumos) | Não implementada | Evolução futura: resumir sessões longas. |
| Longa (perfil) | Parcial | Apenas o nível do aluno, em RAM, sem gravação em disco. |

Mais memória melhora o contexto, mas aumenta o risco de privacidade; por isso nada é persistido
e `/esquecer` apaga memória e registros da sessão.

## 7. Comandos

`/ajuda`, `/esquema`, `/nivel iniciante|intermediario|avancado`, `/esquecer`.

## 8. Requisitos não funcionais

| Requisito | Como é atendido |
|---|---|
| Privacidade | Minimização, mascaramento de PII, sem persistência, `/esquecer`. |
| Segurança | Somente leitura, comando único, timeout, texto do aluno tratado como dado. |
| Transparência | Trilha de auditoria (`tutor.auditoria`) com intenção, ação, motivo e SQL executado. |
| Robustez | Falhas do LLM (cota, rede, bloqueio) viram mensagem amigável, sem derrubar a sessão. |

## 9. Limitações conhecidas

- A extração de SQL é heurística: uma pergunta conceitual que cite `SELECT ... FROM` pode ser tratada como consulta.
- O vocabulário de `PALAVRAS_DADOS` é limitado: perguntas válidas com termos fora da lista podem ser recusadas.
- O banco de prática é SQLite: algumas funções e sintaxes diferem de PostgreSQL e MySQL.
- A qualidade das explicações depende do LLM e não foi medida em escala (ver `plano_de_testes.md`).
