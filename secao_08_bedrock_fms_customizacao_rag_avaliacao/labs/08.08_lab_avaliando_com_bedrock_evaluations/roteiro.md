# Lab 8.8 - Avaliando respostas com Bedrock Evaluations

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,05 a 0,30**. Cada avaliação gera respostas de um modelo e notas de um modelo juiz sobre 12 prompts (poucos tokens). Jobs de avaliação **não rodam** quando o saldo de créditos está perto do limite: acompanhe o crédito antes de começar. Nada fica ligado depois.

## Objetivo
Montar um dataset de avaliação do assistente de atendimento, rodar duas **avaliações automáticas com modelo juiz (LLM-as-a-judge)** no console e comparar **Nova Micro** e **Nova Lite** em correção, completude e utilidade.

## Pré-requisitos
- Lab 8.2 concluído (acesso aos modelos e política na role)
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon Bedrock (Evaluations, Nova Micro, Nova Lite e um modelo juiz)
- Amazon S3

## Parte 1 - Gerar o dataset
1. Abra `08_avaliacao.ipynb`, execute as células de instalação e de contexto.
2. Execute a célula da **Parte 1**: `gerar_dataset.py` cria `avaliacao_atendimento.jsonl` com 12 linhas. Cada uma tem o `prompt` (instrução mais contexto do manual mais pergunta), a `referenceResponse` e a `category`.

**Resultado esperado:** uma tabela com 10 perguntas da categoria `com_resposta_no_manual` e 2 da `sem_resposta_no_manual`.

> **Cai na prova:** um bom dataset de avaliação inclui **casos difíceis**, como perguntas sem resposta, para testar se o modelo **não alucina**.

## Parte 2 - Enviar ao S3
1. Execute a célula que envia o arquivo ao S3. Anote o caminho do dataset e o de resultados que o notebook imprime.

**Resultado esperado:** `s3://mla-c02-<conta>-us-east-2/lab-08-08/dataset/avaliacao_atendimento.jsonl`.

## Parte 3 - Criar as avaliações no console
Repita os passos abaixo **duas vezes**, uma para **Nova Micro** e outra para **Nova Lite**. Mantenha tudo igual, exceto o modelo avaliado.

1. No console, abra **Amazon Bedrock**, **Evaluations** (Avaliações), **Model evaluations**, **Create** (Criar).
2. Tipo: **Automatic** (automática) e **LLM-as-a-judge** (modelo como juiz). Nome: `mla-eval-nova-micro` (e `mla-eval-nova-lite` na segunda vez).
3. **Evaluator model** (modelo juiz): escolha um modelo disponível, por exemplo **Nova Pro**. **Model to evaluate** (modelo avaliado): **Nova Micro** (depois, **Nova Lite**). Tipo de tarefa: **General text generation**.
4. **Metrics** (métricas): **Correctness** (correção), **Completeness** (completude) e **Helpfulness** (utilidade).
5. **Dataset:** o S3 URI do arquivo do passo 2. **Results:** `s3://<seu-bucket>/lab-08-08/resultados/`.
6. **IAM role:** **Create a new service role** (criar nova role). Crie a avaliação e repita para o outro modelo.
7. Acompanhe o status (execute a célula de **jobs** do notebook): `InProgress` até `Completed`, em torno de 5 a 15 minutos.

**Resultado esperado:** duas avaliações em `Completed`.

> **Cai na prova:** no **LLM-as-a-judge**, um **modelo juiz** pontua cada resposta com uma rubrica (correção, completude, utilidade, tom, fidelidade). Escala bem e dispensa referência, mas tem **viés do juiz** e custo de tokens.

## Parte 4 - Ler os resultados
1. No console, abra cada avaliação e veja as **notas médias por métrica** e a distribuição.
2. Abra o detalhe por prompt, com a **explicação do juiz** para as notas mais baixas.
3. No notebook, execute as células que listam os arquivos de resultado no S3.

**Resultado esperado:** as notas dos dois modelos lado a lado e os arquivos de resultado em `lab-08-08/resultados/`.

## Parte 5 - Interpretar
Responda, anotando:
- Qual modelo teve melhores notas? A diferença justifica o custo maior (compare com o lab 8.2)?
- Nas 2 perguntas **sem resposta nos manuais**, os modelos admitiram que não sabiam?
- Qual seria o próximo passo para melhorar (prompt, RAG, modelo maior, revisão humana)?

> **Cai na prova:** **avaliação humana** é o padrão-ouro e entra em casos sensíveis; **métricas automáticas** (BLEU, ROUGE, BERTScore) pedem referência; **Bedrock Evaluations** cobre modelos, RAG e avaliação humana.

## Pontos de verificação
- Duas avaliações concluídas, com o mesmo juiz, as mesmas métricas e o mesmo dataset
- Você sabe ler as notas e a explicação do juiz
- Você conhece as limitações do LLM-as-a-judge

## Limpeza
1. As avaliações terminadas não cobram. Execute a última célula para apagar os arquivos do S3 do lab (`lab-08-08/`).
2. A role de serviço criada pelo console pode ficar (sem custo); apague em **IAM** se quiser.
3. **Pare o espaço** do JupyterLab.
