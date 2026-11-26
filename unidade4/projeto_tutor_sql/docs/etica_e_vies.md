# Viés Algorítmico, Ética e Responsabilidade Social

Análise do Tutor de SQL/Dados com base na Unidade 4 do Guia A1. O viés não é um bug acidental: reproduz
ambientes e escolhas que já carregam desigualdades (Barcaui, 2025, conforme o Guia A1).

## 1. Onde o viés pode aparecer

| Tipo | Risco no Tutor | Mitigação adotada ou proposta |
|---|---|---|
| **Dados** | O LLM foi treinado com dados que podem favorecer o inglês e o português formal; gírias e dialetos regionais podem ser mal interpretados. O banco de prática é pequeno e fictício, com nomes e cursos escolhidos por mim, o que limita a diversidade dos exemplos. | Testar com variações de linguagem (plano de testes); ampliar o banco com exemplos diversos; incentivar feedback dos colegas. |
| **Algoritmo** | Regras por palavra-chave (`PALAVRAS_DADOS`) favorecem quem usa o vocabulário "esperado" e podem recusar perguntas legítimas feitas de outro modo (falso positivo de "fora do escopo"). A recusa afeta mais quem tem menos domínio do jargão. | Registrar cada recusa na auditoria, revisar falsos positivos e ampliar a lista; evolução: classificar a intenção com LLM com regras de fallback. |
| **Aplicação** | O tutor ensina em SQLite. Usar as respostas em PostgreSQL ou MySQL sem adaptação pode induzir erros. Usá-lo para cumprir avaliações em vez de aprender é um desvio de contexto. | Aviso no README e no prompt; exercícios com dicas antes da solução; deixar claro o dialeto. |

## 2. Privacidade e LGPD (privacidade como princípio de arquitetura)

| Princípio (Guia A1) | Aplicação no Tutor |
|---|---|
| Coleta mínima | O agente só precisa da pergunta; CPF, e-mail e telefone são mascarados antes de chegar à memória ou ao LLM. |
| Criptografia | A chamada ao Gemini usa HTTPS. Não há armazenamento local de conversas. |
| Controle de acesso | A chave de API fica nos *Secrets* do Colab e nunca no repositório (`.gitignore`). |
| Uso secundário | As conversas não são reaproveitadas para treinar ou ajustar o agente. Qualquer reuso exigiria novo consentimento explícito. |
| Direito de apagar | `/esquecer` apaga a memória e a auditoria da sessão. |

**Ponto a verificar:** os termos do provedor de LLM (Google) sobre retenção e uso de dados na camada gratuita da API.
Não os confirmei; antes de qualquer uso com dados reais, é preciso ler os termos vigentes.

**Limite do mascaramento:** a detecção usa expressões regulares e não pega nomes próprios, endereços ou dados em formatos
incomuns. Por isso o aviso: não envie dados pessoais.

## 3. Aplicando os frameworks éticos

**Caso de decisão:** o aluno pede a resposta pronta de um exercício. O Tutor deve entregar?

| Framework | Pergunta | Conclusão |
|---|---|---|
| Consequencialista | Qual ação causa o menor dano total? | Entregar tudo agrada no curto prazo, mas prejudica o aprendizado e pode facilitar fraude acadêmica. Dica primeiro, solução se pedida. |
| Deontológico | Quais regras devem ser protegidas a qualquer custo? | Integridade acadêmica e honestidade: o agente não finge ser avaliação nem esconde que é uma IA. |
| Virtudes | Qual ação reflete responsabilidade e transparência? | Ser claro sobre o que fez (mostrar o SQL executado) e sobre o que não sabe. |

**Resolução da tensão:** o prompt manda dar dicas antes da solução, "a menos que o aluno peça a solução". Preserva a
autonomia do aluno (deontológico), mas começa pelo caminho que ajuda a aprender (consequencialista e virtudes).
A ética aqui é um processo de resolução de tensões, não um checklist.

## 4. Licença social para operar

| Pilar (Guia A1) | Como o projeto responde |
|---|---|
| Accountability | Quem responde quando o agente erra? Eu, como autor, sob orientação da professora; o aluno é responsável por conferir o resultado mostrado. A trilha de auditoria registra cada decisão. |
| Participação | Colegas devem testar antes da apresentação; o feedback entra no ciclo de melhoria. Ainda não foi feito (ver plano de testes). |
| Remediação | Canal para contestar uma resposta ou recusa: *issues* no repositório do GitHub. |

## 5. Avaliação além de acurácia e latência

| Dimensão | Pergunta | Indicador proposto |
|---|---|---|
| Confiança | O aluno sente que é tratado de forma justa? | Questionário curto aos testadores. |
| Robustez | Como o sistema lida com o que não viu no treino? | Taxa de falha em testes adversariais e de gírias. |
| Impacto | Qual o efeito real na vida das pessoas? | O aluno aprendeu ou apenas copiou? Comparar quem usou dicas com quem pediu só a solução. |

## 6. Limites desta análise

É uma análise de projeto acadêmico, sem testes com usuários reais nem auditoria formal de viés com métricas.
Os riscos acima são hipóteses fundamentadas na arquitetura e devem ser validados no plano de testes.
