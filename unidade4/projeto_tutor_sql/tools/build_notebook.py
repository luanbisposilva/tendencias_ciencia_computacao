"""Gera notebooks/tutor_sql.ipynb a partir de src/tutor_sql.py (fonte única do código).

Uso: python tools/build_notebook.py   (requer: pip install nbformat)
"""
import re
from pathlib import Path

import nbformat as nbf

RAIZ = Path(__file__).resolve().parent.parent
FONTE = (RAIZ / "src" / "tutor_sql.py").read_text(encoding="utf-8")
DESTINO = RAIZ / "notebooks" / "tutor_sql.ipynb"

INTRO = """# Tutor de SQL/Dados: agente de IA com Gemini

Projeto da disciplina **Engenharia de Prompt e Aplicações em IA** (UDF).

O agente segue as 4 camadas do Guia A1: **perceptiva** (entrada e privacidade), **cognitiva** (intenção),
**decisória** (política de segurança) e **executiva** (execução SQL em um sandbox somente leitura).

**Antes de rodar:** crie uma chave em https://aistudio.google.com e salve em *Secrets* (ícone de chave, à esquerda)
com o nome `GEMINI_API_KEY`, habilitando o acesso ao notebook. Sem chave, o notebook roda em **modo offline**
(sem LLM), útil para ver as camadas de decisão funcionando."""

CELULA_CHAVE = '''import getpass

API_KEY = None
try:
    from google.colab import userdata
    API_KEY = userdata.get("GEMINI_API_KEY")
except Exception:
    pass
if not API_KEY:
    API_KEY = getpass.getpass("Cole sua GEMINI_API_KEY (Enter para modo offline): ") or None
print("Chave carregada." if API_KEY else "Sem chave: modo offline.")'''

CELULA_TUTOR = '''# Troque MODEL_NAME se o modelo não estiver disponível; listar_modelos(API_KEY) mostra as opções da sua conta.
llm = GeminiLLM(API_KEY) if API_KEY else LLMOffline()
tutor = TutorSQL(llm)
print("Tutor pronto. LLM:", type(llm).__name__)'''

CELULA_DEMO = '''EXEMPLOS = [
    "oi",
    "O que é um JOIN? Explique para iniciante.",
    "SELECT curso, COUNT(*) AS total FROM alunos GROUP BY curso",
    "SELECT nome FROM alunos WHERE semestre > ",  # erro de sintaxe proposital
    "DELETE FROM alunos",  # bloqueado pela política
    "Meu CPF é 123.456.789-09, o que é uma chave primária?",  # dado pessoal mascarado
    "qual a capital da França?",  # fora do escopo
    "me dá um exercício de LEFT JOIN",
]
for exemplo in EXEMPLOS:
    print("ALUNO:", exemplo)
    print("TUTOR:", tutor.responder(exemplo))
    print("-" * 60)'''

CELULA_CHAT = '''# Conversa interativa. Digite "sair" para encerrar.
while True:
    entrada = input("Você: ")
    if entrada.strip().lower() in ("sair", "exit"):
        break
    print("Tutor:", tutor.responder(entrada), "\\n")'''

CELULA_AUDITORIA = '''# Trilha de auditoria: por que o agente decidiu o que decidiu (sem o texto livre do aluno)
import pandas as pd
pd.DataFrame([vars(r) for r in tutor.auditoria])'''


def celulas_do_modulo():
    partes = re.split(r"^# %% ", FONTE, flags=re.M)[1:]
    for parte in partes:
        titulo, _, corpo = parte.partition("\n")
        yield f"# {titulo}\n{corpo.rstrip()}"


def main():
    nb = nbf.v4.new_notebook()
    nb.cells = [
        nbf.v4.new_markdown_cell(INTRO),
        nbf.v4.new_code_cell("!pip install -q google-genai"),
        nbf.v4.new_code_cell(CELULA_CHAVE),
        *[nbf.v4.new_code_cell(c) for c in celulas_do_modulo()],
        nbf.v4.new_markdown_cell("## Demonstração"),
        nbf.v4.new_code_cell(CELULA_TUTOR),
        nbf.v4.new_code_cell(CELULA_DEMO),
        nbf.v4.new_markdown_cell("## Conversa interativa"),
        nbf.v4.new_code_cell(CELULA_CHAT),
        nbf.v4.new_markdown_cell("## Auditoria das decisões"),
        nbf.v4.new_code_cell(CELULA_AUDITORIA),
    ]
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "colab": {"provenance": []},
    }
    nbf.validate(nb)
    DESTINO.parent.mkdir(exist_ok=True)
    nbf.write(nb, DESTINO)
    print(f"Gerado: {DESTINO} ({len(nb.cells)} células)")


if __name__ == "__main__":
    main()
