#!/usr/bin/env python3
"""Confere se um laboratório continua de pé depois de uma edição (rede de segurança para quem ajusta os labs).

Uso (na raiz do repositório):
    python _compartilhado/validar_lab.py                 # todos os labs
    python _compartilhado/validar_lab.py 8.6 14.2        # só estes
    python _compartilhado/validar_lab.py --staged        # só os labs com arquivos no próximo commit (usado pelo hook)
    python _compartilhado/validar_lab.py --limpar-saidas # apaga as saídas dos notebooks antes de commitar

Cada lab tem um contrato, o `lab.json` da pasta: objetivo, pré-requisitos, partes, arquivos, scripts de limpeza e os nomes de
recursos que OUTROS labs usam (`nomes_fixos`). Você pode mudar o passo a passo à vontade; o que o contrato protege:
  ERRO   - o lab perdeu uma parte obrigatória do roteiro (custo, objetivo, limpeza...), um arquivo ou um nome fixo,
           tem JSON, YAML ou Python inválido, notebook com saída gravada, ou algo que parece uma chave da AWS;
  AVISO  - mudou o número de partes, ficou travessão longo, ou o roteiro ainda diz RASCUNHO.
Mudou de propósito um nome fixo ou um arquivo? Atualize o `lab.json` (e os labs que dependem dele) no mesmo commit.
Sai com código 1 se houver ERRO (o hook de commit usa isso).
"""
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
OBRIGATORIAS = ["# Lab ", "## Objetivo", "## Pré-requisitos", "## Serviços usados", "## Pontos de verificação", "## Limpeza"]
SEGREDOS = [(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b", "chave de acesso da AWS"), (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "chave privada"),
            (r"(?i)aws_secret_access_key\s*[=:]\s*\S{20,}", "segredo da AWS"), (r"(?i)aws_session_token\s*[=:]\s*\S{40,}", "token de sessão")]
TEXTO = {".md", ".py", ".json", ".yml", ".yaml", ".sh", ".sql", ".ipynb", ".txt"}


def labs():
    return sorted(p.parent for p in RAIZ.glob("secao_*/labs/*/lab.json"))


def validar(pasta):
    erros, avisos = [], []
    c = json.loads((pasta / "lab.json").read_text(encoding="utf-8"))
    roteiro_p = pasta / "roteiro.md"
    if not roteiro_p.exists():
        return [f"falta o roteiro.md"], avisos
    roteiro = roteiro_p.read_text(encoding="utf-8")

    for h in OBRIGATORIAS:
        if h not in roteiro:
            erros.append(f"roteiro.md sem a seção obrigatória '{h.strip()}'")
    if "US$" not in roteiro.split("## Objetivo")[0]:
        erros.append("roteiro.md sem o bloco de custo (com a estimativa em US$) antes do Objetivo")
    if "Resultado esperado" not in roteiro:
        erros.append("roteiro.md sem nenhum 'Resultado esperado' (o aluno precisa saber se deu certo)")
    partes = re.findall(r"^## Parte (\d+) - ", roteiro, re.M)
    if len(partes) != len(c["partes"]):
        avisos.append(f"o contrato tem {len(c['partes'])} partes e o roteiro tem {len(partes)} (se foi proposital, atualize o lab.json)")
    if "RASCUNHO" in roteiro or "PRELIMINAR" in roteiro:
        avisos.append("o roteiro ainda está marcado como RASCUNHO/PRELIMINAR (troque por 'Validado em AAAA-MM-DD' depois de executar)")

    for arq in c["arquivos"]:
        if not (pasta / arq).exists():
            erros.append(f"arquivo do contrato não existe mais: {arq}")
    for arq in c["limpeza"]:
        if arq in c["arquivos"] and arq not in roteiro:
            erros.append(f"o roteiro não menciona o script de limpeza {arq}")

    textos = {}
    for f in pasta.rglob("*"):
        if f.is_file() and f.suffix in TEXTO and f.name != "guide.md" and "__pycache__" not in f.parts:
            textos[f] = f.read_text(encoding="utf-8", errors="ignore")
    todo = "\n".join(textos.values())
    for nome in c["nomes_fixos"]:
        if nome not in todo:
            erros.append(f"nome fixo '{nome}' sumiu do lab (outros labs dependem dele)")

    for f, t in textos.items():
        rel = f.name
        for padrao, o_que in SEGREDOS:
            if re.search(padrao, t):
                erros.append(f"{rel}: parece conter {o_que}. Nunca versione credenciais")
        if f.suffix == ".json" and f.name != "lab.json":
            try:
                json.loads(t)
            except ValueError as e:
                erros.append(f"{rel}: JSON inválido ({str(e)[:60]})")
        elif f.suffix in (".yml", ".yaml"):
            try:
                import yaml
                yaml.safe_load(t)
            except ImportError:
                pass
            except Exception as e:  # noqa: BLE001
                erros.append(f"{rel}: YAML inválido ({str(e)[:60]})")
        elif f.suffix == ".py":
            try:
                ast.parse(t)
            except SyntaxError as e:
                erros.append(f"{rel}: Python inválido (linha {e.lineno})")
        elif f.suffix == ".ipynb":
            try:
                nb = json.loads(t)
            except ValueError:
                erros.append(f"{rel}: notebook inválido")
                continue
            if any(c_.get("outputs") for c_ in nb["cells"] if c_["cell_type"] == "code"):
                erros.append(f"{rel}: tem saídas gravadas (rode --limpar-saidas antes de commitar)")
            for i, c_ in enumerate(nb["cells"]):
                if c_["cell_type"] == "code":
                    cod = "".join(c_["source"])
                    cod = "\n".join("pass" if l.lstrip().startswith(("%", "!")) else l for l in cod.splitlines())
                    try:
                        ast.parse(cod)
                    except SyntaxError as e:
                        erros.append(f"{rel}: célula {i} com erro de sintaxe (linha {e.lineno})")
        if f.suffix in (".md", ".ipynb") and re.search("[—–]", t):
            avisos.append(f"{rel}: tem travessão longo (use vírgula ou hífen)")
    return erros, avisos


def limpar_saidas(pastas):
    n = 0
    for pasta in pastas:
        for f in pasta.glob("*.ipynb"):
            nb = json.loads(f.read_text(encoding="utf-8"))
            mudou = False
            for c in nb["cells"]:
                if c["cell_type"] == "code" and (c.get("outputs") or c.get("execution_count")):
                    c["outputs"], c["execution_count"], mudou = [], None, True
            if mudou:
                f.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                print("saídas apagadas:", f.relative_to(RAIZ))
                n += 1
    print(f"{n} notebook(s) limpo(s).")


def pastas_staged():
    saida = subprocess.run(["git", "diff", "--cached", "--name-only"], cwd=RAIZ, capture_output=True, text=True).stdout
    achadas = set()
    for linha in saida.splitlines():
        partes = Path(linha).parts
        if len(partes) >= 4 and partes[0].startswith("secao_") and partes[1] == "labs" and (RAIZ / partes[0] / partes[1] / partes[2] / "lab.json").exists():
            achadas.add(RAIZ / partes[0] / partes[1] / partes[2])
    return sorted(achadas)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    todas = labs()
    if "--staged" in sys.argv:
        alvo = pastas_staged()
        if not alvo:
            return 0
    elif args:
        alvo = [p for p in todas if any(json.loads((p / "lab.json").read_text(encoding="utf-8"))["id"] == a for a in args)]
        if len(alvo) != len(args):
            print("lab não encontrado; ids válidos:", ", ".join(json.loads((p / "lab.json").read_text(encoding="utf-8"))["id"] for p in todas))
            return 2
    else:
        alvo = todas
    if "--limpar-saidas" in sys.argv:
        limpar_saidas(alvo)
        return 0
    total_erros = 0
    for pasta in alvo:
        erros, avisos = validar(pasta)
        total_erros += len(erros)
        marca = "ERRO " if erros else ("aviso" if avisos else "ok   ")
        print(f"[{marca}] {pasta.name}")
        for e in erros:
            print("     ERRO :", e)
        for a in avisos:
            print("     aviso:", a)
    print(f"\n{len(alvo)} lab(s) conferido(s), {total_erros} erro(s).")
    return 1 if total_erros else 0


if __name__ == "__main__":
    sys.exit(main())
