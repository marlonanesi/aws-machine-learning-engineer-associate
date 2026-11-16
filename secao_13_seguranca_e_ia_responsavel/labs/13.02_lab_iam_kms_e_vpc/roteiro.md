# Lab 13.2 - IAM mínimo, KMS e SageMaker em VPC

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,10 a 0,50**. Os **endpoints de interface da VPC cobram por hora** (cinco, em uma subnet) e a chave KMS cobra proporcionalmente ao mês. O job de Processing dura poucos minutos. **Faça o lab de uma vez e execute o `limpar_seguranca.py`.**

## Objetivo
Criar uma **role de menor privilégio**, uma **chave KMS** própria e uma **VPC privada** com endpoints, e rodar um job do SageMaker **sem acesso à internet**, com volume e saída **criptografados**, vendo ainda um **AccessDenied** causado pelo menor privilégio.

## Pré-requisitos
- Labs 3.5 e 1.5 concluídos (dados processados e política do lab 1.5, que inclui KMS)
- Usuário `mla-admin` e **AWS CloudShell** (região **us-east-2**)
- Espaço `mla-lab` do JupyterLab em execução

## Serviços usados
- IAM, AWS KMS, Amazon VPC (subnet, security group, VPC endpoints)
- Amazon SageMaker AI (Processing em modo VPC), Amazon S3

## Arquitetura
```
Notebook --> Processing job (role AmazonSageMaker-MlaMinimo, subnet privada, isolamento de rede)
                 |-- lê s3://BUCKET/lab-13-02/entrada (SSE-KMS)   [permitido]
                 |-- tenta ler s3://BUCKET/dados/...              [AccessDenied]
VPC mla-vpc: sem internet gateway e sem NAT. Endpoints: S3 (gateway) + SageMaker API, ECR, Logs e STS (interface)
```

## Parte 1 - Criar o ambiente seguro (CloudShell)
1. Abra o **CloudShell**, entre na pasta do lab e execute: `python setup_seguranca.py`.
2. O script cria: a **chave KMS** (`alias/mla-ml`, com rotação), a **VPC** `mla-vpc` com subnet privada e security group, o endpoint de **gateway do S3** e **cinco endpoints de interface**, e a role `AmazonSageMaker-MlaMinimo` com a política de `politica-minima.json`.
3. Leia a política mínima: só o prefixo `lab-13-02/`, só a chave do curso, logs, imagens do ECR e a rede.

**Resultado esperado:** o resumo com os IDs, gravado em `s3://<bucket>/lab-13-02/seguranca.json`. Leva alguns minutos (os endpoints precisam ficar disponíveis).

> **Cai na prova:** **menor privilégio** = só as ações, os recursos e as chaves necessários. **PassRole** permite entregar a role ao SageMaker. **Endpoints da VPC (PrivateLink)** mantêm o tráfego fora da internet.

## Parte 2 - Dados criptografados
1. Abra `13_vpc.ipynb`, execute as células de instalação e de contexto (mostra a configuração criada).
2. Execute a célula da **Parte 1**: envia uma amostra de 500 clientes ao S3 com **SSE-KMS** e a chave do curso.

**Resultado esperado:** `criptografia: aws:kms | chave: <id>`.

## Parte 3 - O job isolado
1. Leia a célula da **Parte 2**: a **role mínima**, o `NetworkConfig` com **subnet privada**, **security group** e **isolamento de rede**, e as chaves KMS do **volume** e da **saída**.
2. Execute-a. O Processing job roda o `verificar.py`: lê o arquivo, tenta acessar a internet e grava um resultado.

**Resultado esperado:** o job termina em `Completed`.

## Parte 4 - Conferir o resultado
1. Execute a célula da **Parte 3**.

**Resultado esperado:** o JSON mostra `arquivos_lidos: 1`, `linhas: 500` e **`tem_internet: false`** com o erro de rede. A saída aparece criptografada com a chave do curso.

> **Cai na prova:** **isolamento de rede** impede chamadas de saída do container; com **VPC + endpoint do S3**, o job ainda lê e grava dados pelo caminho privado.

## Parte 5 - O AccessDenied
1. Execute a célula da **Parte 4**: o mesmo job tenta ler `dados/clientes_conecta.csv`, fora do prefixo permitido.
2. Leia a falha e o `FailureReason`.

**Resultado esperado:** o job **falha** com acesso negado ao objeto. É o menor privilégio funcionando.

## Parte 6 - Diagnosticar
Leia a Parte 5 do notebook e responda: qual foi a causa? (A **política da role** limita o recurso ao prefixo do lab.) Como confirmar no **CloudTrail**? (Evento do S3/SageMaker com `errorCode: AccessDenied` e a identidade usada.)

## Pontos de verificação
- Job rodando em VPC privada, sem internet, com KMS no volume e na saída
- Um AccessDenied provocado e entendido
- **Cai na prova:** IAM (execution role, PassRole, menor privilégio), KMS (SSE-KMS, chave do cliente, kms:Decrypt), VPC (subnet privada, security group, endpoint), CloudTrail

## Limpeza (obrigatória)
1. No **CloudShell**, execute `python limpar_seguranca.py`: apaga os endpoints da VPC (que cobram por hora), o security group, a subnet, a VPC, a role mínima, **agenda a exclusão da chave KMS em 7 dias** e apaga os arquivos do lab.
2. Confira em **VPC**, **Endpoints**, que os endpoints do curso sumiram.
3. **Pare o espaço** do JupyterLab.
