# Como ajustar um laboratório

Este guia é para quem conduz os laboratórios (o Daniel) e para quem quiser sugerir melhorias. Você pode mudar um lab, desde que ele continue cumprindo o **mesmo objetivo** e não quebre os labs que vêm depois.

## O contrato de cada lab: `lab.json`
Cada pasta de lab tem um `lab.json` com o que **não muda sem aviso**:
- `objetivo`: o resultado do lab;
- `pre`: os labs anteriores de que ele depende;
- `partes`: o passo a passo, com o "Resultado esperado" de cada parte;
- `arquivos`: os arquivos de apoio do lab;
- `limpeza`: os scripts de limpeza (todo lab termina limpando o que criou);
- `nomes_fixos`: nomes de recursos que **outros labs usam** (por exemplo `mla-kb-conecta`, `mla-churn-xgb`). Renomear um deles quebra os labs seguintes.

O resto é livre: ordem e palavras da narração, exemplos, valores de parâmetros, mais ou menos detalhes no roteiro.

## Fluxo de trabalho
1. **Antes de gravar ou testar:** `python _compartilhado/preflight.py 8.6` (troque pelo id do lab). Mostra se a conta tem o que o lab precisa dos labs anteriores e o que está ligado e cobrando.
2. **Edite** o `roteiro.md`, os scripts ou o notebook.
3. **Conferir:** `python _compartilhado/validar_lab.py 8.6`. Erros bloqueiam o commit; avisos não.
4. **Notebook:** o `.ipynb` é a versão oficial. Antes de commitar, apague as saídas com `python _compartilhado/validar_lab.py --limpar-saidas 8.6`.
5. **Commit** em um branch por lab, com mensagem curta, por exemplo `lab 8.6: usa Nova Pro no RetrieveAndGenerate`. Peça revisão antes de juntar com a `main`.
6. Executou o lab inteiro numa conta nova e deu certo? Troque, no topo do roteiro, `Status: RASCUNHO` por `Validado em AAAA-MM-DD`.

Para o `git` rodar a conferência sozinho a cada commit, ative o hook uma vez: `git config core.hooksPath .githooks`.

## O que muda quando você altera algo
| Você mudou | Atualize também |
|---|---|
| O nome de um recurso em `nomes_fixos` | Os labs que o usam (procure o nome no repositório) e o `lab.json` de todos |
| Adicionou ou removeu uma parte do roteiro | O campo `partes` do `lab.json` |
| Criou um arquivo de apoio ou um script de limpeza | O campo `arquivos` (e `limpeza`) do `lab.json`, e o roteiro, que precisa citar o script |
| O custo estimado | O bloco de custo no topo do roteiro e o `custo` do `lab.json` |
| Precisou de uma permissão nova | `_compartilhado/politicas/mla-ia-generativa.json` e o lab 1.5 |

## Regras que valem sempre
- **Custo:** todo lab tem a estimativa em US$ no topo e termina com a limpeza. Nada fica ligado cobrando.
- **Região:** `us-east-2` (Ohio), a do plano gratuito para o Brasil.
- **Segredos:** nunca versionar chaves, tokens ou senhas. O validador bloqueia o padrão de chave da AWS, mas a atenção é sua.
- **Português do Brasil**, com acentuação, e sem travessão longo (use vírgula ou hífen).
- **Código em arquivos**, não colado inteiro no roteiro.
- Detalhes em [_compartilhado/convencoes.md](_compartilhado/convencoes.md).

## O que não está neste repositório
O material do instrutor (guias por lab, roteiros de gravação, aulas teóricas e ferramentas de produção) fica numa pasta `instrutor/` que o Git ignora e é compartilhada por fora. Se você a recebeu, mantenha-a na raiz do curso: os materiais dos laboratórios ficam em `instrutor/labs/secao_NN_tema/<lab>/`. Nada daqui deve linkar para ela.
