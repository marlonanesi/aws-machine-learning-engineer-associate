# Lab 1.4 - Criando a conta, o orçamento e os alertas de custo

> **Status: RASCUNHO.** Escrito a partir da documentação oficial, ainda não executado numa conta recém-criada. Telas e nomes de botões do cadastro mudam com frequência: se algo estiver diferente, siga o sentido do passo e avise o instrutor.

> **Custos e Free Tier.** Custo estimado: **US$ 0**. Este lab só cria a conta e configura controles. Nenhum recurso cobrado é criado. O orçamento criado aqui é a sua rede de proteção para todo o curso.

## Objetivo
Abrir a conta no plano gratuito da AWS, proteger o acesso com MFA, conferir a região do projeto e armar um orçamento com alertas de custo, para estudar o curso inteiro sem susto.

## Pré-requisitos
- Um e-mail que você acessa e um celular com aplicativo autenticador (Google Authenticator, Microsoft Authenticator ou similar)
- Cartão para validação do cadastro, se a AWS pedir. No plano gratuito não há cobrança automática: a conta fecha quando o crédito acaba
- Nenhum lab anterior

## Serviços usados
- AWS Billing and Cost Management (Budgets, Free Tier, tags de custo), AWS IAM e AWS Cost Explorer

## O que você vai criar
- Uma conta AWS no **plano gratuito** (Free plan)
- MFA no usuário raiz e um usuário de trabalho no IAM
- Um **AWS Budget** com alertas em 50% e 80%

## Parte 1 - Criar a conta no plano gratuito
1. Acesse `https://aws.amazon.com/free` e escolha **Create a Free Account** (Criar uma conta gratuita).
2. Informe e-mail, nome da conta (por exemplo `mla-c02-estudos`) e confirme o código recebido por e-mail.
3. Crie a senha do usuário raiz (root user). Use uma senha longa e guarde no gerenciador de senhas.
4. Preencha os dados de contato e escolha **Personal** (conta pessoal).
5. Quando perguntar o plano, escolha **Free plan** (Plano gratuito), **não** o Paid plan (Plano pago).
6. Conclua a verificação (telefone e, se pedido, cartão).

**Resultado esperado:** você consegue entrar no **AWS Management Console** (Console de gerenciamento da AWS).

> **Importante:** guarde a data de criação. O plano gratuito dura no máximo 6 meses ou até o crédito acabar, o que acontecer primeiro. Depois disso a conta é fechada e os dados ficam retidos por 90 dias.

## Parte 2 - Proteger o usuário raiz com MFA
1. No console, clique no nome da conta (canto superior direito) e abra **Security credentials** (Credenciais de segurança).
2. Em **Multi-factor authentication (MFA)**, escolha **Assign MFA device** (Atribuir dispositivo MFA).
3. Nome do dispositivo: `mla-root-mfa`. Tipo: **Authenticator app** (Aplicativo autenticador).
4. Escaneie o QR code e informe dois códigos consecutivos.

**Resultado esperado:** o usuário raiz mostra um dispositivo MFA ativo. A partir de agora o login pede o código do aplicativo.

## Parte 3 - Criar um usuário de trabalho
O usuário raiz tem poder total e deve ser usado só quando for indispensável. Crie um usuário para o dia a dia.

1. Abra **IAM** (Identity and Access Management), depois **Users** (Usuários), **Create user** (Criar usuário).
2. Nome: `mla-admin`. Marque **Provide user access to the AWS Management Console** (Dar acesso ao console) e crie uma senha.
3. Em permissões, escolha **Attach policies directly** (Anexar políticas diretamente) e selecione `AdministratorAccess`.
4. Crie o usuário, anote o **link de login** da conta (sign-in URL) e entre com ele em uma janela anônima.
5. Ative o MFA também para o `mla-admin` (mesmos passos da parte 2, em **Security credentials** do usuário).

> **Por que AdministratorAccess?** Aqui a conta é só de estudos. Na seção de segurança você vai trabalhar com menor privilégio de verdade. Em conta de trabalho, não faça isso.

**Resultado esperado:** você entra no console como `mla-admin` com MFA.

## Parte 4 - Conferir a região e o saldo de crédito
1. Confira, no canto superior direito do console, a região atual. O curso inteiro usa **US East (Ohio) us-east-2**. Quem tem endereço no Brasil recebe essa região no plano gratuito.
2. Se aparecer outra região, troque para **us-east-2**. Se não for possível trocar, pare e avise o instrutor: é uma restrição do plano.
3. Abra **Billing and Cost Management** (Faturamento e gerenciamento de custos) e vá em **Free Tier** (Nível gratuito). Anote o **crédito disponível** e a **data de término do plano**.

**Resultado esperado:** você vê o crédito de US$ 100 (mais créditos de atividades quando completar) e a data em que o plano termina.

## Parte 5 - Criar o orçamento com alertas
1. Em **Billing and Cost Management**, abra **Budgets** (Orçamentos) e clique em **Create budget** (Criar orçamento).
2. Escolha **Use a template (simplified)** (Usar um modelo) e **Monthly cost budget** (Orçamento mensal de custo).
3. Nome: `mla-c02-orcamento`. Valor: `20` dólares. Informe o seu e-mail para receber alertas.
4. Crie o orçamento. Em seguida abra-o, **Edit** (Editar) e confira os alertas: acrescente alertas em **50%** e **80%** do valor real, e em **100%** do valor previsto (forecast).

**Resultado esperado:** o orçamento aparece na lista com os alertas e o status **OK**.

> **Cai na prova:** AWS Budgets avisa e pode acionar ações (como aplicar uma política), **AWS Cost Explorer** analisa o histórico e projeta custos, e **tags de alocação de custo** dividem o gasto por projeto. O orçamento não bloqueia gasto sozinho: ele alerta.

## Parte 6 - Ativar as tags de custo (para o resto do curso)
1. Em **Billing and Cost Management**, abra **Cost allocation tags** (Tags de alocação de custo).
2. As tags `curso` e `lab` só aparecem depois que algum recurso as usa. **Volte aqui depois do lab seguinte** e ative-as em **User-defined cost allocation tags** (Tags de alocação de custo definidas pelo usuário).

**Resultado esperado:** anotado na sua lista para o próximo lab (a ativação só é possível depois do primeiro recurso com tag).

## Parte 7 - Ganhar créditos extras
O plano gratuito dá até US$ 100 a mais por atividades de exploração. Veja a lista em **Free Tier**, seção de atividades (**Explore AWS**).

1. Atividade que você já completou: **Set a cost budget in AWS Budgets** (definir um orçamento de custo).
2. **Use a text prompt in Amazon Bedrock** (usar um prompt de texto no Bedrock): faremos no laboratório do Bedrock.
3. Outras atividades (opcional): se escolher **Launch an instance using EC2** (lançar uma instância EC2), **encerre a instância imediatamente** depois de concluir a atividade. Evite atividades que criam banco de dados ou servidores permanentes.

**Resultado esperado:** o saldo de créditos aumenta depois que a AWS processa a atividade (pode levar algumas horas).

## Pontos de verificação
- Usuário raiz com MFA, e uso do `mla-admin` no dia a dia
- Região `us-east-2` confirmada
- Orçamento `mla-c02-orcamento` ativo com alertas
- Você sabe onde ver o crédito restante e a data do fim do plano
- **Cai na prova:** diferença entre Budgets (alerta), Cost Explorer (análise) e tags (alocação); usuário raiz não é para uso diário

## Limpeza
Nada para apagar neste lab. Mantenha o orçamento ativo durante todo o curso. No último lab do curso você vai conferir o saldo e encerrar o que sobrou.
