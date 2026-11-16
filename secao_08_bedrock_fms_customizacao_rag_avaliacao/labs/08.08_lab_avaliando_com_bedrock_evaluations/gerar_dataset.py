#!/usr/bin/env python3
"""Lab 8.8: gera o dataset de avaliação (JSON Lines) do assistente de atendimento da Conecta Fibra.

Cada linha tem o prompt (instrução + contexto do manual + pergunta), a resposta de referência e a categoria,
no formato aceito pelo Bedrock Evaluations. Inclui perguntas que NÃO têm resposta nos manuais (o modelo deve dizer que não sabe).

Rode na pasta do lab:  python gerar_dataset.py
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[3] / "_compartilhado" / "base_conhecimento"
INSTRUCAO = ("Você é o assistente de atendimento da Conecta Fibra. Responda em português, em até três frases, usando APENAS o contexto "
             "abaixo. Se o contexto não tiver a informação, responda que não encontrou e que vai encaminhar para um atendente.")
NAO_SEI = "Não encontrei essa informação nos nossos manuais. Vou encaminhar você para um atendente."

# perguntas sem resposta nos manuais (o contexto vem do documento mais próximo do assunto)
EXTRAS = [
    ("Vocês têm o plano Fibra 2 Giga?", "planos_e_precos.md", NAO_SEI),
    ("Vocês oferecem internet para empresas com IP fixo?", "planos_e_precos.md", NAO_SEI),
]


def linha(pergunta, doc, referencia, categoria):
    contexto = (BASE / doc).read_text(encoding="utf-8")
    prompt = f"{INSTRUCAO}\n\nContexto:\n{contexto}\n\nPergunta do cliente: {pergunta}"
    return {"prompt": prompt, "referenceResponse": referencia, "category": categoria}


def main():
    perguntas = json.loads((BASE / "perguntas_teste.json").read_text(encoding="utf-8"))
    linhas = [linha(p["pergunta"], p["documento_esperado"], p["resposta_esperada"], "com_resposta_no_manual") for p in perguntas[:10]]
    linhas += [linha(q, d, r, "sem_resposta_no_manual") for q, d, r in EXTRAS]
    saida = Path("avaliacao_atendimento.jsonl")
    saida.write_text("\n".join(json.dumps(l, ensure_ascii=False) for l in linhas) + "\n", encoding="utf-8")
    print(f"{saida}: {len(linhas)} linhas ({sum(l['category'] == 'com_resposta_no_manual' for l in linhas)} com resposta e {len(EXTRAS)} sem resposta)")


if __name__ == "__main__":
    main()
