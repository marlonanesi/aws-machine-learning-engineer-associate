# Lab 1.5 - Preparando o SageMaker AI Studio e o primeiro notebook

> **Status: RASCUNHO.** Escrito a partir da documentação, ainda não executado numa conta nova. Nomes de telas e do tipo de instância padrão podem variar.

> **Custos e Free Tier.** Custo estimado: **US$ 0,05 a 0,20** (o espaço do JupyterLab em `ml.t3.medium` cobra por hora ligado). O domínio em si não cobra, só o armazenamento dos seus arquivos (centavos). **Pare o espaço** no fim do lab e sempre que parar de estudar.

## Objetivo
Criar o domínio do **Amazon SageMaker AI Studio**, abrir um ambiente **JupyterLab**, baixar o material do curso e gerar os dados da Conecta Fibra. Esse é o ambiente em que todos os próximos laboratórios vão rodar.

## Pré-requisitos
- Lab 1.4 concluído (conta, MFA e orçamento)
- Entrar no console com o usuário `mla-admin`, região **us-east-2 (Ohio)**

## Serviços usados
- Amazon SageMaker AI (Studio, JupyterLab)
- Amazon S3
- IAM (role de execução criada pelo assistente)

## O que você vai criar
- Um **domínio** do SageMaker AI (configuração rápida)
- Um **espaço** JupyterLab (`mla-lab`) em instância pequena
- O bucket `mla-c02-<conta>-us-east-2`, com os dados do curso na pasta `dados/`

## Parte 1 - Criar o domínio do Studio
1. No console, abra **Amazon SageMaker AI** e, no menu lateral, **Studio**.
2. Clique em **Create a SageMaker domain** (Criar um domínio do SageMaker).
3. Escolha **Set up for single user (Quick setup)** (Configuração para um único usuário, rápida).
4. Espere a criação (alguns minutos). O assistente cria o **domínio**, um **perfil de usuário** e a **role de execução** (execution role), a identidade que o seu código usa para acessar o S3 e o SageMaker.

**Resultado esperado:** o domínio aparece como **Ready** (Pronto) e você vê o botão **Open Studio**.

> **Cai na prova:** a **execution role** é a role do IAM que o SageMaker assume para acessar seus dados e serviços. Treino, endpoints e notebooks usam roles, não o seu usuário.

## Parte 2 - Abrir o JupyterLab
1. Clique em **Open Studio**.
2. Em **Applications** (Aplicações), escolha **JupyterLab** e **Create JupyterLab space** (Criar espaço).
3. Nome: `mla-lab`. Instância: **ml.t3.medium**. Imagem: a mais recente do **SageMaker Distribution**. Armazenamento: **5 GB** (o suficiente).
4. Marque o **desligamento automático por inatividade** (idle shutdown), se a tela oferecer, em 60 minutos.
5. Clique em **Run space** (Executar espaço) e, quando estiver pronto, **Open JupyterLab**.

**Resultado esperado:** o JupyterLab abre numa nova aba, com o gerenciador de arquivos à esquerda.

## Parte 3 - Liberar os serviços de IA para a role de execução
A role criada pelo Studio dá conta do SageMaker, mas pode não ter acesso ao bucket do curso e **não** usa o Amazon Bedrock, o S3 Vectors nem os serviços de IA (Rekognition, Polly e outros). Vamos acrescentar uma política única, que os laboratórios do curso vão usar.

1. No console, abra **IAM**, **Roles** (Funções) e procure a role de execução do seu domínio (o nome começa com `AmazonSageMaker-ExecutionRole-`). Dica: no **SageMaker AI**, **Domains**, abra o seu domínio e veja o **Execution role**.
2. **Add permissions** (Adicionar permissões), **Create inline policy** (Criar política em linha), aba **JSON**.
3. Cole o conteúdo do arquivo `_compartilhado/politicas/mla-ia-generativa.json`. Nome da política: `mla-ia-generativa`. Salve.

**Resultado esperado:** a role mostra a política `mla-ia-generativa` anexada.

> **Por que tão ampla?** Estamos numa conta de estudo. Na seção de segurança, você vai trocá-la por uma política de **menor privilégio**.

## Parte 4 - Baixar o material do curso
1. No JupyterLab, abra o **Terminal** (File, New, Terminal).
2. Baixe o material do curso: `git clone https://github.com/marlonanesi/aws-machine-learning-engineer-associate.git mla-c02` e entre na pasta com `cd mla-c02`.
   - Sem acesso ao repositório? Use o botão **Upload** do JupyterLab com o arquivo `.zip` do curso e descompacte com `unzip`.
3. Abra a pasta `secao_01_boas_vindas_exame_ambiente/labs/01.05_lab_sagemaker_studio_e_primeiro_notebook` e o arquivo `00_ambiente.ipynb`.

**Resultado esperado:** o notebook abre com o kernel **Python 3**.

## Parte 5 - Executar o notebook de ambiente
Execute as células do notebook, na ordem (**Shift + Enter**). Ele faz o seguinte:

1. Instala o SageMaker Python SDK na série 2.x.
2. Descobre a sua conta e região e **cria o bucket do curso** `mla-c02-<conta>-us-east-2` (com bloqueio de acesso público).
3. Gera os dados da Conecta Fibra com `gerar_clientes.py`.
4. Mostra os dados com pandas e destaca os problemas de qualidade (nulos, duplicados e outliers), que vamos tratar nos próximos laboratórios.
5. Envia os arquivos para `s3://<bucket>/dados/`.

**Resultado esperado:** o notebook imprime algo como `clientes_conecta.csv: 20600 linhas, churn médio 12.0%` e o caminho `s3://mla-c02-.../dados/clientes_conecta.csv`. Confira o arquivo no console do **S3**.

## Parte 6 - Parar o espaço
1. Volte à aba do **Studio**, em **JupyterLab**, e clique em **Stop** (Parar) no espaço `mla-lab`.
2. Confirme que o status mudou para **Stopped**.

**Resultado esperado:** o espaço não está mais cobrando. Seus arquivos continuam salvos, e você retoma com **Run** no próximo lab.

## Pontos de verificação
- O domínio está **Ready** e o espaço `mla-lab` **Stopped** no fim
- O bucket `mla-c02-<conta>-us-east-2` existe e tem `dados/clientes_conecta.csv`
- A role de execução tem a política `mla-ia-generativa`
- Você sabe que a execution role é a identidade do código
- **Cai na prova:** Studio (ambiente de desenvolvimento), notebooks e jobs rodam com **execution role**; dados ficam no S3

## Limpeza
- **Pare o espaço** do JupyterLab (Parte 5). **Não apague o domínio nem o bucket**: eles serão usados em todo o curso.
- O domínio só cobra pelo armazenamento da sua pasta pessoal. A exclusão completa do ambiente acontece no último lab do curso.
- Confira em **Billing and Cost Management**, **Free Tier**, que o consumo está baixo.
