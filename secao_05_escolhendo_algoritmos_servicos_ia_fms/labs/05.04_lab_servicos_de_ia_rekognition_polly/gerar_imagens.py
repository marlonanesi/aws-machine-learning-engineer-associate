#!/usr/bin/env python3
"""Lab 5.4: gera duas imagens de exemplo (etiqueta de roteador e fatura simples) com texto, para o Rekognition ler.

Dados fictícios. Rode na pasta do lab:  python gerar_imagens.py
"""
from PIL import Image, ImageDraw, ImageFont


def fonte(tamanho):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(caminho, tamanho)
        except OSError:
            continue
    return ImageFont.load_default(size=tamanho)


def desenhar(arquivo, titulo, linhas, tamanho=(900, 520)):
    img = Image.new("RGB", tamanho, "white")
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, tamanho[0] - 10, tamanho[1] - 10], outline="black", width=4)
    d.text((40, 30), titulo, fill="black", font=fonte(44))
    y = 120
    for linha in linhas:
        d.text((40, y), linha, fill="black", font=fonte(34))
        y += 64
    img.save(arquivo)
    print("gerado:", arquivo)


desenhar("etiqueta_roteador.png", "CONECTA FIBRA", [
    "Modelo: ONU-X200 Wi-Fi 6",
    "Serial: CF-2026-004815",
    "MAC: 3C:5A:B4:11:22:33",
    "Rede padrao: CONECTA_4815",
])
desenhar("fatura_exemplo.png", "FATURA 10/2026", [
    "Cliente: 100231",
    "Plano: Fibra 300 Mbps",
    "Valor: R$ 99,90",
    "Vencimento: 10/11/2026",
])
