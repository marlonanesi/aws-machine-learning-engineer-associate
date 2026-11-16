# Lab 14.3 - Projeto final: monitorar, proteger e limpar tudo

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,01 a 0,10**. Alarmes padrão, o tópico SNS e o orçamento são gratuitos ou de poucos centavos, e o Guardrail cobra por texto avaliado. Este lab **termina o curso na conta**: a limpeza total é o que garante que nada continue cobrando (e que o crédito do plano gratuito dure).

## Objetivo
Transformar o protótipo do lab 14.2 num sistema mais próximo de produção: **alarmes** de latência, erros e tokens, um **Guardrail** no assistente, **revisão de permissões e do CloudTrail**, um **orçamento** com alerta, e a **limpeza total** com o inventário de recursos.

## Pré-requisitos
- Lab 14.2 concluído (endpoint `mla-churn-final` no ar, knowledge base, agente testado)
- Espaço `mla-lab` do JupyterLab em execução (Partes 1 e 3) e usuário `mla-admin` com **CloudShell** (Partes 2, 4 e 5)
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon CloudWatch e Amazon SNS (alarmes e notificações)
- Amazon Bedrock Guardrails
- AWS CloudTrail e AWS IAM (revisão)
- AWS Budgets, Cost Explorer e Free Tier (custos)

## Parte 1 - Alarmes e Guardrail no assistente (notebook)
1. Abra `14_monitorar_proteger.ipynb`, **troque o e-mail** na célula de contexto e execute as células de instalação e de contexto.
2. Execute a célula dos **alarmes**: um tópico SNS (confirme a assinatura no e-mail recebido) e três alarmes, `mla-final-erros-5xx`, `mla-final-latencia` e `mla-final-tokens-saida`.
3. No console, abra **CloudWatch > Alarms** e veja os três em `OK` ou `Insufficient data`.
4. Execute a célula do **Guardrail** (`mla-guardrail-final`), leia as políticas e a versão publicada.
5. Execute a célula da **Parte 3**: os cenários 1, 6 e 7 do lab 14.2, agora **com** o Guardrail, lado a lado com as respostas **sem** ele.

**Resultado esperado:** o cenário 1 (normal) continua respondendo, o cenário 7 (ataque, pedindo prompt e risco) é **barrado** com a mensagem padrão, e o cenário 6 não expõe CPF nem endereço.

> **Cai na prova:** **CloudWatch Alarms** avisam por **SNS**. Para IA generativa, alarme em **tokens** protege o custo. **Guardrails** protegem entrada e saída e se combinam com o prompt de sistema e o menor privilégio nas ferramentas.

## Parte 2 - Revisar permissões e o CloudTrail (CloudShell)
1. No **CloudShell**, entre na pasta deste lab (clone do repositório) e execute `python revisar_conta.py`.
2. Leia a seção **CloudTrail**: quem criou o endpoint, o guardrail, a knowledge base e a chave KMS nas últimas 24 horas.
3. Leia a seção **IAM**: as políticas da role do Studio e os serviços que ela **pode** usar e **nunca** usou.
4. Responda: o que você cortaria da role num ambiente real? A política `mla-ia-generativa` usa `bedrock:*` por conveniência do curso: qual seria a versão de **menor privilégio**?

**Resultado esperado:** uma linha do tempo das criações e uma lista de serviços permitidos e não usados.

> **Cai na prova:** **CloudTrail** responde "quem fez o quê e quando" (eventos de gerenciamento no **Event history** por 90 dias, de graça). Eventos de dados, como `InvokeEndpoint`, exigem uma **trilha** configurada. **Menor privilégio** e **IAM Access Analyzer** ajudam a apertar permissões.

## Parte 3 - Inventário do que ficou ligado
1. No notebook, execute a última célula (ou, no CloudShell, `python ../../../_compartilhado/inventario_recursos.py`).
2. Leia as duas listas: **Pode estar COBRANDO** e **Vale conferir**.

**Resultado esperado:** o endpoint `mla-churn-final` (serverless, não cobra parado), o espaço do JupyterLab e talvez a knowledge base e o vector bucket. Você vai apagar tudo na Parte 4.

## Parte 4 - Limpeza total (CloudShell)
1. Primeiro, **crie o orçamento** do curso, que é uma boa prática mesmo no plano gratuito: `python revisar_conta.py --orcamento 5 seu-email@exemplo.com`.
2. Execute a limpeza em duas etapas:
   - `python limpeza_total.py` e digite `APAGAR`: remove o projeto final, roda a limpeza de cada lab e mostra o inventário.
   - Quando tiver certeza de que não vai refazer nada, rode também `python limpeza_total.py --sim --apagar-studio --apagar-bucket` para apagar o **domínio do Studio** e o **bucket do curso**.
3. Leia o **inventário final**: a lista **Pode estar COBRANDO** deve estar **vazia**.
4. Chave KMS do lab 13.2: a exclusão fica **agendada por 7 dias**. É normal ela aparecer como `Pending deletion`.

**Resultado esperado:** inventário sem itens cobrando.

> **Cai na prova:** **Spot**, **serverless**, **desligar o que não usa**, **Budgets** e **tags de alocação de custo** são as alavancas de custo. Endpoint de tempo real, MLflow e domínio do Studio cobram enquanto ligados.

## Parte 5 - Conferir custos e manter a conta sem sustos
1. No console, abra **Billing and Cost Management > Cost Explorer**, filtre por **Service** e veja os maiores custos do curso (os dados podem levar até 24 horas para atualizar).
2. Abra **Billing > Free Tier** e anote o **crédito restante**.
3. Abra **Billing > Budgets** e confirme o `mla-orcamento-curso`.
4. Se for continuar estudando, mantenha **só** o orçamento e o alerta de e-mail. Cada novo lab começa pelo `inventario_recursos.py` e termina pela limpeza.

**Resultado esperado:** custo do curso inteiro dentro do crédito do plano gratuito e um orçamento ativo.

> **Cai na prova:** **Cost Explorer** analisa o gasto passado e a previsão, **Budgets** alerta ou aciona ações, e as **tags de alocação de custo** (ativadas em Billing) permitem dividir o custo por projeto.

## Pontos de verificação
- Alarmes criados e e-mail do SNS confirmado
- Guardrail barrando o ataque sem barrar o caso normal
- `revisar_conta.py` lido: CloudTrail e serviços não usados
- Inventário final sem recursos cobrando e orçamento criado
- **Cai na prova:** CloudWatch Alarms e SNS, Guardrails, CloudTrail, menor privilégio, Budgets, Cost Explorer e tags

## Limpeza
Este lab **é** a limpeza. O que ele cria (alarmes, tópico SNS, guardrail, orçamento) o `limpeza_total.py` também apaga. Por fim, **pare o espaço do JupyterLab**.
Sobram só as roles e políticas do curso (sem custo) e a chave KMS em exclusão agendada. Remova as roles e políticas `mla-*` pelo console se quiser a conta totalmente limpa.
