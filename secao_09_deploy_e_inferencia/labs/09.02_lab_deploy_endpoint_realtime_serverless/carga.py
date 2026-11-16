"""Gerador de carga simples para testar o auto scaling do endpoint (lab 9.2).

Uso no notebook:
    import carga
    carga.gerar("mla-churn-rt", linha_csv, segundos=420, threads=8)
"""
import threading
import time

import boto3


def gerar(endpoint, corpo_csv, segundos=420, threads=8, regiao=None):
    """Envia requisições em paralelo durante `segundos` e imprime a taxa por minuto."""
    runtime = boto3.client("sagemaker-runtime", region_name=regiao)
    parar = time.time() + segundos
    contador = {"ok": 0, "erro": 0}
    trava = threading.Lock()

    def trabalhador():
        while time.time() < parar:
            try:
                runtime.invoke_endpoint(EndpointName=endpoint, ContentType="text/csv", Body=corpo_csv)
                with trava:
                    contador["ok"] += 1
            except Exception:
                with trava:
                    contador["erro"] += 1
                time.sleep(0.5)

    ts = [threading.Thread(target=trabalhador, daemon=True) for _ in range(threads)]
    inicio = time.time()
    for t in ts:
        t.start()
    ultimo = 0
    while time.time() < parar:
        time.sleep(30)
        with trava:
            feitas = contador["ok"]
        decorrido = (time.time() - inicio) / 60
        print(f"{decorrido:4.1f} min | {feitas} requisições ({(feitas - ultimo) * 2} por minuto) | erros: {contador['erro']}")
        ultimo = feitas
    for t in ts:
        t.join(timeout=5)
    return contador
