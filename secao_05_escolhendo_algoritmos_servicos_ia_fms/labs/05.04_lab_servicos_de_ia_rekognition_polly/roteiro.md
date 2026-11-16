# Lab 5.4 - Serviços de IA via API: Rekognition e Polly

> **Status: RASCUNHO.** Código escrito, ainda não executado numa conta nova. Se um nome de API, ID de modelo ou preço divergir do que você vê na tela, siga a documentação atual da AWS e avise quem conduz o curso.

> **Custos e Free Tier.** Custo estimado: **US$ 0 a 0,05**. Rekognition cobra por imagem analisada e o Polly por caracteres sintetizados (poucos centavos para este lab). Nada fica ligado: **não há recursos para apagar**, só arquivos locais.

## Objetivo
Chamar serviços de IA prontos com poucas linhas de código, ler o texto de uma etiqueta com o **Amazon Rekognition**, gerar um aviso falado com o **Amazon Polly**, ver o que o plano gratuito permite de **Comprehend** e **Textract** e comparar o esforço com treinar um modelo próprio.

## Pré-requisitos
- Lab 1.5 concluído e espaço `mla-lab` do JupyterLab em execução
- A política `mla-ia-generativa`, anexada à role de execução no lab 1.5, que libera Rekognition, Polly, Comprehend e Textract (Detect e Analyze)
- Região **us-east-2 (Ohio)**

## Serviços usados
- Amazon Rekognition
- Amazon Polly
- Amazon Comprehend e Amazon Textract (tentativa, podem não estar disponíveis)

## Parte 1 - Gerar as imagens de exemplo
1. Abra `05_servicos_de_ia.ipynb`, execute as células de instalação e de contexto.
2. Execute a célula que roda `gerar_imagens.py`. Ele cria `etiqueta_roteador.png` e `fatura_exemplo.png` com dados fictícios.

**Resultado esperado:** a etiqueta da Conecta Fibra aparece no notebook, com modelo, serial, MAC e nome da rede.

## Parte 2 - Rekognition: ler o texto da etiqueta
1. Execute a célula do `DetectText`.
2. Observe as linhas detectadas e a **confiança** de cada uma.

**Resultado esperado:** o Rekognition devolve as quatro linhas da etiqueta com confiança alta (acima de 90%), sem nenhum treino.

> **Cai na prova:** **Rekognition** analisa imagens e vídeos (objetos, rostos, texto, moderação de conteúdo) por API. Para extrair **formulários e tabelas** de documentos, o serviço indicado é o **Textract**.

## Parte 3 - Rekognition: rótulos de uma foto (opcional)
1. Coloque uma foto sua, por exemplo de um roteador ou de uma sala, com o nome `foto.jpg` na pasta do lab (use **Upload** do JupyterLab).
2. Execute a célula do `DetectLabels`.

**Resultado esperado:** uma lista de rótulos com confiança, como `Electronics` ou `Router`, dependendo da foto.

## Parte 4 - Polly: um aviso falado
1. Execute a célula do Polly: ela usa a voz neural `Camila`, de português do Brasil, e salva `aviso.mp3`.
2. Ouça o áudio no próprio notebook.

**Resultado esperado:** um aviso falado em português e a contagem de caracteres cobrados.

> **Cai na prova:** **Polly** converte texto em fala, **Transcribe** converte fala em texto, **Translate** traduz e **Lex** constrói assistentes de voz e texto.

## Parte 5 - Comprehend e Textract
1. Execute as duas células. Elas tentam **detectar o sentimento** de uma reclamação (Comprehend) e **extrair um formulário** da fatura (Textract).
2. Leia o resultado: se a conta permitir, aparecem o sentimento e os blocos extraídos. Se não, o notebook mostra que o serviço está indisponível nesta conta.

**Resultado esperado:** um dos dois cenários. Nos dois casos, o conceito é o mesmo: uma chamada de API, sem treinar nada.

## Parte 6 - Compare com treinar um modelo próprio
1. Leia a tabela da última parte do notebook.
2. Responda para si mesmo: quando faria sentido treinar um modelo próprio para ler etiquetas de roteador?

**Resultado esperado:** você consegue argumentar que, para texto comum, o serviço pronto vence em tempo, dados e manutenção, e que um modelo próprio só compensa para algo muito específico, como defeitos particulares dos seus equipamentos.

## Pontos de verificação
- Você chamou serviços de IA sem treinar nem hospedar nada
- Você sabe diferenciar Rekognition, Textract, Comprehend, Transcribe, Translate, Polly, Lex e Personalize
- **Cai na prova:** menor esforço operacional que atenda o requisito = serviço de IA pronto

## Limpeza
Nada foi criado na AWS. Execute a última célula para apagar os arquivos locais (imagens e áudio) e **pare o espaço** do JupyterLab quando terminar.
