#!/usr/bin/env python3
"""Roda DENTRO do job de Processing do lab 13.2 (em VPC privada, com isolamento de rede).

Lê o arquivo de entrada, tenta acessar a internet (deve falhar) e grava um resultado em JSON.
"""
import glob
import json
import os
import urllib.request

BASE = os.environ.get("MLA_PROCESSING_DIR", "/opt/ml/processing")

arquivos = glob.glob(os.path.join(BASE, "input", "*.csv"))
linhas = sum(1 for f in arquivos for _ in open(f, encoding="utf-8"))
try:
    urllib.request.urlopen("https://example.com", timeout=5)
    internet, erro = True, ""
except Exception as e:
    internet, erro = False, str(e)[:120]

resultado = {"arquivos_lidos": len(arquivos), "linhas": linhas, "tem_internet": internet, "erro_ao_tentar_internet": erro}
saida = os.path.join(BASE, "output")
os.makedirs(saida, exist_ok=True)
with open(os.path.join(saida, "resultado.json"), "w", encoding="utf-8") as f:
    json.dump(resultado, f, ensure_ascii=False, indent=2)
print(json.dumps(resultado, ensure_ascii=False))
