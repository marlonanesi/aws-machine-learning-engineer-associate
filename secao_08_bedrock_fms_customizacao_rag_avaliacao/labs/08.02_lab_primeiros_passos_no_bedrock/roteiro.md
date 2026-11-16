# Lab 8.2 - Primeiros passos no Bedrock: playground, Converse API e custo por token

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0,01 a 0,10**. O Bedrock on-demand cobra por token: este lab usa poucas dezenas de chamadas de modelos pequenos. **Não há recursos para apagar.** Usar um prompt de texto no Bedrock é uma das **atividades que rendem crédito extra** do plano gratuito.

## Objetivo
Explorar o catálogo e o playground do **Amazon Bedrock**, chamar um FM pela **Converse API**, observar o efeito da temperatura e do máximo de tokens, comparar dois modelos em qualidade, latência e **custo por requisição**, e entender as formas de credencial.

## Pré-requisitos
- Lab 1.5 concluído, com a política `mla-ia-generativa` na role de execução
- Espaço `mla-lab` do JupyterLab em execução
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon Bedrock (catálogo, playground, Converse API)

## Parte 1 - Conhecer o playground
1. No console, abra **Amazon Bedrock** e, no menu, **Model catalog** (Catálogo de modelos). Veja os provedores e as modalidades.
2. Abra **Playgrounds**, **Chat / Text** (Chat e texto), escolha um modelo da família **Amazon Nova** e envie um prompt: `Explique em duas frases o que é fibra óptica para um cliente.`
3. Se o console pedir para **habilitar o acesso** ao modelo (alguns provedores exigem), siga o passo. Os modelos da Amazon costumam estar liberados.

**Resultado esperado:** uma resposta no playground. Veja os controles de **temperatura**, **Top P** e **máximo de tokens** e o contador de tokens.

> **Cai na prova:** o **playground** serve para experimentar. Em produção, você chama os modelos por **API**. O catálogo mostra o que cada modelo faz e em que regiões está.

## Parte 2 - O catálogo por código e o ID do modelo
1. Abra `08_bedrock_primeiros_passos.ipynb` e execute as células de instalação e de contexto.
2. Execute a célula do catálogo (`list_foundation_models`).
3. Execute a célula `resolver_modelo`: alguns modelos só aceitam **perfil de inferência** (cross-region) e não o ID direto.

**Resultado esperado:** uma tabela de modelos e os IDs escolhidos para o modelo pequeno (Nova Micro) e o médio (Nova Lite).

## Parte 3 - Primeira chamada pela Converse API
1. Execute a célula que define `perguntar` e faz a primeira chamada.

**Resultado esperado:** a resposta do assistente e um resumo do uso: `inputTokens`, `outputTokens` e `latencia_ms`. O **System prompt** do arquivo `prompts_atendimento.json` define o papel do assistente.

> **Cai na prova:** a **Converse API** padroniza a chamada para vários modelos (`system`, `messages`, `inferenceConfig`). O custo é por **tokens de entrada e de saída**.

## Parte 4 - Temperatura e máximo de tokens
1. Execute a célula da temperatura: a mesma pergunta 3 vezes com temperatura 0 e 3 vezes com temperatura 1.
2. Execute a célula do `maxTokens=30`.

**Resultado esperado:** com temperatura 0, as respostas são muito parecidas. Com temperatura 1, variam bastante. Com 30 tokens, a resposta é **cortada** (`stopReason = max_tokens`).

## Parte 5 - Comparar dois modelos
1. Execute a célula que roda os 6 prompts de atendimento (classificação, resumo, extração, reescrita e uma pergunta sem contexto) nos dois modelos.
2. Execute a célula de resumo: latência média e **custo por 1.000 chamadas**.
3. Leia as respostas: o modelo pequeno acerta as tarefas simples? O prompt 6, sem contexto, foi respondido com segurança ou o modelo **inventou** o preço?

**Resultado esperado:** o modelo pequeno é mais rápido e mais barato e costuma bastar em classificação e extração. No prompt 6, o risco de alucinação aparece: é o motivo do RAG.

> **Cai na prova:** **modelo menor** para tarefas simples em volume (custo e latência); **modelo maior** para raciocínio complexo. O trade-off é qualidade x latência x custo.

## Parte 6 - Credenciais para o Bedrock (só leitura)
1. Leia a última tabela do notebook: **credenciais IAM** (role ou usuário) x **API keys do Bedrock** (curto e longo prazo).
2. No console do Bedrock, abra **API keys** (Chaves de API) apenas para **conhecer** a tela. **Não crie chaves de longo prazo** neste lab.

**Resultado esperado:** você consegue dizer quando usar cada tipo: **roles** em produção, **API keys de curto prazo** em testes, e por que evitar chaves de longo prazo.

> **Cai na prova:** escolher o **tipo de credencial** para acessar FMs: role do IAM com menor privilégio na maioria dos casos; API key para protótipos rápidos.

## Pontos de verificação
- Você chamou um FM pelo playground e pela Converse API
- Você leu tokens, latência e custo de cada chamada
- Você sabe quando preferir o modelo menor e o que acontece quando o máximo de tokens é baixo

## Limpeza
Nada foi criado. **Pare o espaço** do JupyterLab ao terminar e confira o inventário no final do notebook.
