# Tutor de SQL/Dados: agente de IA com Gemini

Projeto da disciplina **Engenharia de Prompt e Aplicações em IA** (UDF, Profa. Kadidja Valéria), entregue na
Unidade 4 do repositório `tendencias_ciencia_computacao` (pasta `unidade4/projeto_tutor_sql`).

Agente que ensina SQL em português: explica conceitos, executa consultas `SELECT` do aluno em um banco de prática
(SQLite, somente leitura), propõe exercícios e mostra o resultado real da execução. Segue a arquitetura em 4 camadas
do Guia A1 (perceptiva, cognitiva, decisória e executiva) e trata privacidade, viés e ética como parte do design.

## Como rodar

**No Google Colab (recomendado)**

1. Abra `notebooks/tutor_sql.ipynb` no Colab.
2. Crie uma chave em [Google AI Studio](https://aistudio.google.com) e salve em *Secrets* com o nome `GEMINI_API_KEY`.
3. Execute as células em ordem. Sem chave, o notebook roda em modo offline (sem LLM).

O modelo padrão é `gemini-3.5-flash-lite` (variável `MODEL_NAME`). Se não estiver disponível na sua conta,
use `listar_modelos(API_KEY)` e troque o valor.

**Localmente**

```bash
cd unidade4/projeto_tutor_sql
pip install -r requirements-dev.txt
export GEMINI_API_KEY="sua-chave"   # nunca commite a chave
python -c "
import os, sys; sys.path.insert(0, 'src')
from tutor_sql import TutorSQL, GeminiLLM
tutor = TutorSQL(GeminiLLM(os.environ['GEMINI_API_KEY']))
print(tutor.responder('SELECT curso, COUNT(*) FROM alunos GROUP BY curso'))
"
```

**Testes (não precisam de chave)**

```bash
pytest
```

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `src/tutor_sql.py` | Código do agente (fonte única) |
| `notebooks/tutor_sql.ipynb` | Notebook Colab gerado a partir do código; para regenerar: `python tools/build_notebook.py` |
| `tests/` | 43 testes automatizados com LLM falso |
| `docs/especificacao.md` | Especificação do agente: persona, camadas, prompt, memória, ferramenta |
| `docs/etica_e_vies.md` | Viés algorítmico, privacidade (LGPD), frameworks éticos e responsabilidade social |
| `docs/plano_de_testes.md` | Testes automatizados, adversariais, de stress e validação com usuários |
| `docs/roteiro_apresentacao.md` | Roteiro do Projeto Final e demonstração |

## Mapa dos critérios de avaliação

| Critério | Onde está |
|---|---|
| Criação de agentes de IA | `src/tutor_sql.py`, `notebooks/tutor_sql.ipynb` |
| Chatbot e ferramentas, com especificação | `docs/especificacao.md` |
| Viés algorítmico e responsabilidade social | `docs/etica_e_vies.md` |
| Projeto final (solução inteligente) | `docs/roteiro_apresentacao.md` |
| Repositório GitHub | Pasta `unidade4/projeto_tutor_sql` do repositório de Tendências |

## Comandos do agente

`/ajuda`, `/esquema`, `/nivel iniciante|intermediario|avancado`, `/esquecer`.

## Limitações

- Nenhuma chamada real ao Gemini foi testada durante a construção; apenas a lógica do agente (43 testes). Os testes
  com o modelo real estão no plano de testes.
- O mascaramento de dados pessoais cobre CPF, e-mail e telefone; não detecta nomes ou endereços.
- O banco de prática é SQLite, e algumas sintaxes diferem de PostgreSQL e MySQL.
- Os dados do banco de prática são fictícios.
