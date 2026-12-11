#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Prueba de humo del modo local: cada alias local/<rol> responde a través de la pasarela.

Vale para los dos motores (Ollama y vLLM). Código de salida 1 si algún rol falla.
Variables de entorno: PASARELA_URL (http://localhost:4000), PASARELA_CLAVE (obligatoria).
Solo biblioteca estándar.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

PASARELA = os.environ.get("PASARELA_URL", "http://localhost:4000").rstrip("/")
CLAVE = os.environ.get("PASARELA_CLAVE", "")
ROLES = ["razonamiento", "implementacion", "revision", "ligero"]
PREGUNTA = "Responde solo con la palabra: listo"


def preguntar(modelo):
    cuerpo = json.dumps({"model": modelo, "max_tokens": 200,
                         "messages": [{"role": "user", "content": PREGUNTA}]}).encode()
    req = urllib.request.Request(f"{PASARELA}/v1/chat/completions", data=cuerpo, method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {CLAVE}"})
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            d = json.loads(r.read())
        texto = (d["choices"][0]["message"].get("content") or "").strip()
        return bool(texto), texto, time.perf_counter() - t0
    except (urllib.error.URLError, KeyError, json.JSONDecodeError) as e:
        detalle = e.read().decode(errors="replace")[:300] if isinstance(e, urllib.error.HTTPError) else str(e)
        return False, detalle, time.perf_counter() - t0


def main():
    if not CLAVE:
        sys.exit("Falta PASARELA_CLAVE (la clave maestra de LiteLLM del .env).")
    print("| Modelo | Resultado | Segundos | Respuesta |\n|---|---|---|---|")
    fallos = 0
    for rol in ROLES:
        ok, texto, s = preguntar(f"local/{rol}")
        fallos += not ok
        print(f"| local/{rol} | {'✅' if ok else '❌'} | {s:.1f} | {' '.join(texto.split())[:80]} |")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
