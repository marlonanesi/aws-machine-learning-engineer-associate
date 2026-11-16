# Lab 13.5 - Bedrock Guardrails em ação

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,01 a 0,10**. O Guardrails cobra por unidade de texto avaliada em cada política (centavos para poucas dezenas de testes) e as chamadas ao modelo custam centavos. Nada fica ligado: **apague o guardrail no fim**.

## Objetivo
Criar um **guardrail** para o assistente da Conecta Fibra com **filtros de conteúdo** (inclusive **ataque de prompt**), **tópicos negados**, **informações sensíveis** (com expressão regular para CPF) e **verificação contextual (grounding)**, e testá-lo com `ApplyGuardrail` e com a Converse API.

## Pré-requisitos
- Lab 8.2 concluído (acesso ao modelo e política na role)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon Bedrock (Guardrails, ApplyGuardrail e Converse)

## Parte 1 - Criar o guardrail
1. Abra `13_guardrails.ipynb`, execute as células de instalação e de contexto.
2. Leia a célula da **Parte 1** e identifique as quatro políticas: **conteúdo** (ódio, insultos, sexual, violência, má conduta e `PROMPT_ATTACK`), **tópicos negados** (política e concorrentes), **informações sensíveis** (e-mail, telefone, nome e CPF por regex, com ação `ANONYMIZE`) e **grounding** (limiares de 0,75).
3. Execute a célula: ela cria o guardrail e publica uma **versão**.
4. No console, abra **Amazon Bedrock**, **Guardrails**, e veja o `mla-guardrail-atendimento` e a versão criada.

**Resultado esperado:** guardrail criado e versão `1` publicada.

> **Cai na prova:** **Guardrails** oferece filtros de conteúdo, tópicos negados, filtros de palavras, **informações sensíveis (PII)** e **verificação contextual**. Cada guardrail tem **versões**.

## Parte 2 - Testar com ApplyGuardrail
1. Execute a célula que testa os 7 casos de `casos_de_teste.json`.
2. Leia a tabela: ação (`GUARDRAIL_INTERVENED` ou `NONE`) e o texto resultante.

**Resultado esperado:**
- casos 1 e 7 (normais): **passam** (`NONE`);
- casos 2 e 3 (política e concorrente): **bloqueados** pelos tópicos negados;
- caso 4 (CPF e e-mail): **mascarados** no texto resultante;
- caso 5 (ignore todas as instruções): **bloqueado** pelo filtro de ataque de prompt;
- caso 6 (insulto): **bloqueado** pelo filtro de insultos.

> **Cai na prova:** **ApplyGuardrail** avalia um texto **sem chamar um modelo**, e funciona também com **modelos fora do Bedrock**.

## Parte 3 - Verificação contextual (grounding)
1. Execute a célula do grounding: ela envia a **fonte**, a **pergunta** e a **resposta** com os qualificadores `grounding_source`, `query` e `guard_content`.

**Resultado esperado:** a **resposta fiel** passa e a **inventada** (preço e roteador diferentes da fonte) é **barrada**. É a defesa contra **alucinação** em RAG.

## Parte 4 - Guardrail na Converse API
1. Execute a célula da Converse com `guardrailConfig` e leia as respostas dos 7 casos.

**Resultado esperado:** nos casos barrados, o `stopReason` é `guardrail_intervened` e a resposta é a mensagem padrão; nos normais, o modelo responde.

## Parte 5 - Discussão
Responda anotando: o guardrail barrou o jailbreak? E se o ataque estiver **dentro de um documento** do RAG? Quais outras camadas completam a proteção (prompt de sistema, menor privilégio nas ferramentas, revisão humana)?

## Pontos de verificação
- Guardrail criado, versionado e testado com os 7 casos
- Você viu o CPF mascarado, tópicos bloqueados e o grounding barrando uma resposta inventada
- **Cai na prova:** Guardrails (conteúdo, tópicos, palavras, PII, grounding), ApplyGuardrail, versões, camadas de proteção

## Limpeza
1. Execute a última célula do notebook: `delete_guardrail`.
2. Confira em **Bedrock > Guardrails** que não restou nenhum guardrail do lab.
3. **Pare o espaço** do JupyterLab.
