# Lab 10.5 - CI/CD: a aprovação no Model Registry dispara o deploy

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,20 a 0,80**. CodeBuild, CodePipeline e CodeCommit custam centavos neste uso. **O endpoint `mla-churn-prod` cobra por hora enquanto existir** (e, durante o blue/green, tem duas frotas por alguns minutos). **Execute o `limpar_cicd.py` no fim.** Perto do limite de gasto, a AWS bloqueia criar endpoints.

## Objetivo
Automatizar o deploy: **aprovar uma versão no Model Registry** dispara uma regra do **EventBridge**, que inicia o **CodePipeline**; o **CodeBuild** roda o script de deploy e atualiza o endpoint com **blue/green** e **rollback automático** por alarme do CloudWatch.

## Pré-requisitos
- Labs 7.3 e 10.2 concluídos (grupo `mla-churn-xgb` com versões; ideal: uma versão **pendente** criada pelo pipeline do lab 10.2 e uma versão já **aprovada** do lab 7.3)
- Usuário `mla-admin` no console e o **AWS CloudShell** (região **us-east-2**)
- Material do curso clonado no CloudShell (`git clone https://github.com/marlonanesi/aws-machine-learning-engineer-associate.git mla-c02`)

## Serviços usados
- Amazon SageMaker AI (Model Registry, Endpoints), Amazon EventBridge
- AWS CodeCommit, CodeBuild e CodePipeline
- Amazon CloudWatch (alarme), IAM

## Arquitetura
```
Model Registry: versão -> Approved --evento--> EventBridge (regra) --> CodePipeline
CodePipeline: [Fonte: CodeCommit] -> [Deploy: CodeBuild executa deploy_endpoint.py]
deploy_endpoint.py: pega a versão aprovada mais recente -> cria Model e Endpoint config -> update_endpoint (blue/green)
                    alarme mla-churn-5xx em ALARM durante a verificação -> rollback automático
```

## Parte 1 - Entender os arquivos
Abra a pasta do lab e leia, nesta ordem:
1. `regra-eventbridge.json`: o padrão do evento **SageMaker Model Package State Change** com `ModelApprovalStatus = Approved` no grupo `mla-churn-xgb`.
2. `buildspec.yml`: o que o **CodeBuild** executa. A estratégia (`ESTRATEGIA`) é uma variável.
3. `deploy_endpoint.py`: pega a versão **aprovada mais recente**, cria o modelo e a configuração e cria ou **atualiza** o endpoint com `DeploymentConfig` (blue/green) e `AutoRollbackConfiguration` apontando para o alarme.

**Resultado esperado:** você consegue explicar o caminho completo, do clique de aprovação ao endpoint atualizado.

> **Cai na prova:** **CodePipeline** orquestra, **CodeBuild** executa o build/deploy (buildspec), **EventBridge** reage a eventos do **Model Registry**, e o **deployment guardrail** do SageMaker AI faz blue/green com rollback por alarme.

## Parte 2 - Criar a automação (CloudShell)
1. Abra o **AWS CloudShell**, entre na pasta deste lab e execute: `python setup_cicd.py`.
2. O script cria: o **alarme** `mla-churn-5xx`, três **roles** (CodeBuild, CodePipeline e EventBridge) com o mínimo necessário, o **repositório** `mla-churn-deploy` com `buildspec.yml` e `deploy_endpoint.py`, o projeto do **CodeBuild**, o **pipeline** e a **regra** do EventBridge.

**Resultado esperado:** mensagens de criação de cada recurso e, no console de **CodePipeline**, o pipeline `mla-churn-deploy-pipeline` já em execução (criar o pipeline dispara a primeira execução).

## Parte 3 - Primeira execução: o endpoint de produção nasce
1. No **CodePipeline**, acompanhe os estágios **Fonte** e **Deploy**. Abra os detalhes do estágio **Deploy** para ver o log do **CodeBuild**.
2. No **SageMaker AI**, **Endpoints**, veja o `mla-churn-prod` em `Creating` e depois `InService`.

**Resultado esperado:** o log mostra `versão aprovada: arn:...` e `teste de fumaça, probabilidade de churn: ...`. O pipeline termina em verde. O endpoint foi criado com a versão aprovada que existia.

## Parte 4 - Aprovar uma nova versão (o gatilho)
1. No **SageMaker AI**, **Models**, **Model registry**, abra o grupo `mla-churn-xgb`. Escolha a versão **pendente** criada no lab 10.2 (se não houver, rode de novo a Parte 7 do notebook do lab 7.3, que cria uma versão pendente).
2. Clique em **Update status** (Atualizar status), escolha **Approved** (Aprovado) e confirme.
3. Vá ao **CodePipeline**: uma **nova execução** começa sozinha, disparada pelo evento.

**Resultado esperado:** o pipeline inicia segundos depois da aprovação, sem ninguém apertar botão.

> **Cai na prova:** a **mudança de estado de aprovação** no Model Registry gera um evento que pode iniciar o **deploy automático**.

## Parte 5 - Acompanhar o blue/green
1. No **SageMaker AI**, **Endpoints**, abra `mla-churn-prod`: o status vai para `Updating`. O log do CodeBuild mostra `atualizando ... com blue/green (ALL_AT_ONCE)`.
2. O SageMaker sobe uma **frota nova (verde)** ao lado da atual (azul), desloca o tráfego, espera a **janela de verificação** (alarmes) e apaga a frota antiga.

**Resultado esperado:** o endpoint volta a `InService` com a configuração nova, e o log termina com `deploy concluído`.

## Parte 6 - Forçar um rollback (opcional e recomendado)
1. Aprove outra versão (ou faça uma alteração no `buildspec.yml` e um novo commit para disparar o pipeline).
2. Assim que o endpoint entrar em `Updating`, rode no CloudShell: `python testar_rollback.py`. O script força o alarme `mla-churn-5xx` para `ALARM` durante a verificação.
3. Observe: o SageMaker **reverte** para a configuração anterior e o **CodeBuild falha** com a mensagem `Deploy NÃO concluído: o endpoint voltou para ...`.

**Resultado esperado:** endpoint `InService` na **versão anterior** e pipeline em falha. Foi o **rollback automático**.

> **Cai na prova:** **blue/green com rollback automático por alarme do CloudWatch** é a estratégia que protege a produção. Alternativas: **canary** (fração do tráfego primeiro) e **linear** (passos iguais).

## Pontos de verificação
- Aprovar no Model Registry iniciou o pipeline sem intervenção
- O endpoint foi atualizado com blue/green
- Você viu (ou entendeu) o rollback pelo alarme
- **Cai na prova:** Model Registry + EventBridge + CodePipeline + CodeBuild; canary x linear x all-at-once; roles de menor privilégio no CodeBuild e no CodePipeline

## Limpeza (obrigatória)
1. No **CloudShell**, execute `python limpar_cicd.py`. Ele apaga a regra do EventBridge, o pipeline, o projeto do CodeBuild, o repositório, o alarme, o **endpoint `mla-churn-prod`** (com configs e modelos), as roles e os artefatos do pipeline no S3.
2. Confira em **SageMaker AI**, **Endpoints**, que **não restou nenhum endpoint**, e em **CodePipeline** que o pipeline sumiu.
3. Os pacotes do Model Registry **ficam** (não cobram). **Pare o espaço** do JupyterLab, se estiver ligado.
