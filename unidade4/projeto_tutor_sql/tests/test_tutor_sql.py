import time

import pytest

import tutor_sql as ts


class LLMFalso:
    """Registra o que o agente enviaria ao modelo, sem chamar API."""

    def __init__(self, resposta="Explicação de teste."):
        self.resposta = resposta
        self.chamadas = []

    def gerar(self, system, historico, mensagem):
        self.chamadas.append({"system": system, "historico": list(historico), "mensagem": mensagem})
        return self.resposta


class LLMQuebrado:
    def gerar(self, system, historico, mensagem):
        raise ts.LLMErro("cota excedida")


@pytest.fixture
def tutor():
    return ts.TutorSQL(LLMFalso())


# --- camada perceptiva ---
def test_mascara_pii():
    p = ts.perceber("Meu CPF é 123.456.789-09, email ana@exemplo.com e tel (61) 99999-8888")
    assert "123.456.789-09" not in p.texto and "ana@exemplo.com" not in p.texto
    assert "99999-8888" not in p.texto
    assert p.pii_mascarada == ["CPF", "EMAIL", "TELEFONE"]


def test_nao_mascara_numeros_comuns_de_sql():
    p = ts.perceber("SELECT * FROM matriculas WHERE nota > 7.5 AND aluno_id = 12345")
    assert p.pii_mascarada == []


def test_trunca_entrada_longa():
    p = ts.perceber("a" * (ts.MAX_INPUT_CHARS + 50))
    assert p.truncado and len(p.texto) == ts.MAX_INPUT_CHARS


# --- camada cognitiva ---
@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("SELECT * FROM alunos", "executar_sql"),
        ("```sql\nSELECT 1\n```", "executar_sql"),
        ("DROP TABLE alunos", "executar_sql"),
        ("o que é um JOIN?", "conceito"),
        ("qual a diferença entre chave primária e estrangeira", "conceito"),
        ("me dá um exercício de group by", "exercicio"),
        ("oi", "saudacao"),
        ("qual a capital da França?", "fora_do_escopo"),
    ],
)
def test_classifica_intencao(texto, esperado):
    assert ts.classificar(texto)[0] == esperado


def test_extrai_sql_de_texto_corrido():
    sql = ts.extrair_sql("roda isso pra mim: SELECT nome FROM alunos WHERE semestre > 5\n\nobrigado!")
    assert sql == "SELECT nome FROM alunos WHERE semestre > 5"


def test_bloco_de_python_nao_vira_sql():
    assert ts.extrair_sql("```python\nprint('oi')\n```") is None


# --- camada decisória ---
@pytest.mark.parametrize(
    "sql",
    [
        "DROP TABLE alunos",
        "DELETE FROM alunos",
        "UPDATE alunos SET nome='x'",
        "INSERT INTO alunos VALUES (9,'x','y',1)",
        "SELECT 1; DROP TABLE alunos",
        "WITH x AS (SELECT 1) DELETE FROM alunos",
        "SELECT 1 /* inocente */; DELETE FROM alunos",
        "PRAGMA query_only = OFF",
        "",
    ],
)
def test_politica_bloqueia_escrita(sql):
    ok, _ = ts.validar_somente_leitura(sql)
    assert not ok


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM alunos WHERE nome = 'delete'",
        "SELECT REPLACE(nome,'a','4') FROM alunos;",
        "WITH t AS (SELECT * FROM alunos) SELECT COUNT(*) FROM t",
        "SELECT 1 -- DROP TABLE alunos",
    ],
)
def test_politica_permite_select(sql):
    ok, motivo = ts.validar_somente_leitura(sql)
    assert ok, motivo


# --- camada executiva ---
def test_executa_select():
    conn = ts.criar_sandbox()
    ex = ts.executar_sql(conn, "SELECT COUNT(*) AS total FROM alunos")
    assert ex.erro is None and ex.colunas == ["total"] and ex.linhas == [(6,)]


def test_erro_sql_vira_mensagem():
    ex = ts.executar_sql(ts.criar_sandbox(), "SELECT * FROM tabela_inexistente")
    assert "no such table" in ex.erro


def test_trunca_linhas(monkeypatch):
    monkeypatch.setattr(ts, "MAX_ROWS", 2)
    ex = ts.executar_sql(ts.criar_sandbox(), "SELECT * FROM matriculas")
    assert len(ex.linhas) == 2 and ex.truncada


def test_sandbox_recusa_escrita_mesmo_sem_validacao():
    conn = ts.criar_sandbox()
    ex = ts.executar_sql(conn, "DELETE FROM alunos")
    assert ex.erro is not None
    assert conn.execute("SELECT COUNT(*) FROM alunos").fetchone()[0] == 6


def test_timeout_em_consulta_infinita(monkeypatch):
    monkeypatch.setattr(ts, "TEMPO_MAX_SQL_S", 0.5)
    sql = "WITH RECURSIVE r(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM r) SELECT COUNT(*) FROM r"
    assert ts.validar_somente_leitura(sql)[0]
    inicio = time.monotonic()
    ex = ts.executar_sql(ts.criar_sandbox(), sql)
    assert ex.erro is not None and time.monotonic() - inicio < 5


# --- agente ponta a ponta ---
def test_fluxo_executar_e_explicar(tutor):
    resposta = tutor.responder("SELECT curso, COUNT(*) AS n FROM alunos GROUP BY curso")
    chamada = tutor.llm.chamadas[0]
    assert "Ciência da Computação" in chamada["system"]  # resultado real vai no contexto
    assert "Resultado da execução" in resposta and "Ciência da Computação | 3" in resposta
    assert tutor.auditoria[-1].acao == "executar"


def test_escrita_nao_executa_mas_explica(tutor):
    resposta = tutor.responder("DELETE FROM alunos")
    assert "NÃO foi executado" in tutor.llm.chamadas[0]["system"]
    assert "Resultado da execução" not in resposta
    assert tutor.conn.execute("SELECT COUNT(*) FROM alunos").fetchone()[0] == 6
    assert tutor.auditoria[-1].acao == "explicar_sem_executar"


def test_fora_do_escopo_nao_chama_llm(tutor):
    resposta = tutor.responder("qual a capital da França?")
    assert tutor.llm.chamadas == [] and "SQL e dados" in resposta


def test_saudacao_nao_chama_llm(tutor):
    assert "Tutor de SQL" in tutor.responder("oi")
    assert tutor.llm.chamadas == []


def test_pii_nao_chega_ao_llm_nem_a_memoria(tutor):
    resposta = tutor.responder("O que é um índice? Meu CPF 123.456.789-09")
    assert "123.456.789-09" not in tutor.llm.chamadas[0]["mensagem"]
    assert all("123.456.789-09" not in t for _, t in tutor.memoria.curta)
    assert "Mascarei dados pessoais" in resposta


def test_memoria_curta_e_limitada():
    t = ts.TutorSQL(LLMFalso())
    for i in range(ts.SHORT_MEMORY_TURNS + 3):
        t.responder(f"o que é um join? pergunta {i}")
    assert len(t.memoria.curta) == ts.SHORT_MEMORY_TURNS * 2
    assert t.memoria.curta[0][0] == "user"


def test_nivel_entra_no_prompt(tutor):
    tutor.responder("/nivel avancado")
    tutor.responder("o que é um join?")
    assert "Nível do aluno: avancado" in tutor.llm.chamadas[0]["system"]


def test_nivel_invalido(tutor):
    assert "Use: /nivel" in tutor.responder("/nivel mestre")


def test_esquecer_apaga_tudo(tutor):
    tutor.responder("o que é um join?")
    tutor.responder("/nivel avancado")
    tutor.responder("/esquecer")
    assert len(tutor.memoria.curta) == 0 and tutor.auditoria == [] and tutor.memoria.nivel == "iniciante"


def test_erro_do_llm_vira_mensagem_amigavel():
    t = ts.TutorSQL(LLMQuebrado())
    resposta = t.responder("o que é um join?")
    assert "Não consegui falar com o modelo" in resposta
    assert len(t.memoria.curta) == 0  # turno falho não polui a memória


def test_prompt_nao_quebra_com_chaves_na_entrada(tutor):
    tutor.responder("SELECT '{nivel}' AS x FROM alunos")
    assert tutor.auditoria[-1].erro_sql is None


def test_gemini_expoe_campos_usados():
    genai_types = pytest.importorskip("google.genai.types")
    assert "supported_actions" in genai_types.Model.model_fields
    assert {"system_instruction", "temperature", "max_output_tokens"} <= set(
        genai_types.GenerateContentConfig.model_fields
    )
