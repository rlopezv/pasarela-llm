#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Mide qué datos llegan al proveedor simulado con cada política de la pasarela.

Para cada caso del corpus y cada modelo simulado:
  1. Envía el texto a la pasarela.
  2. Lee del proveedor simulado lo que realmente recibió.
  3. Cuenta como fuga cada dato del caso que aparece en lo recibido.
  4. Comprueba si la respuesta al cliente trae los datos restaurados (el simulador
     devuelve un eco del texto, así que una restauración correcta reproduce el original).

Salida: informe en Markdown por la salida estándar. Código de salida 1 si no se
cumplen las comprobaciones de política (ver COMPROBACIONES).

Variables de entorno:
  PASARELA_URL     (http://localhost:4000)   PASARELA_CLAVE (obligatoria)
  SIMULADOR_URL    (http://localhost:8000)
Solo biblioteca estándar.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

PASARELA = os.environ.get("PASARELA_URL", "http://localhost:4000").rstrip("/")
CLAVE = os.environ.get("PASARELA_CLAVE", "")
SIMULADOR = os.environ.get("SIMULADOR_URL", "http://localhost:8000").rstrip("/")
MODELOS = ["simulado/sin-proteccion", "simulado/publico", "simulado/corporativo"]
CORPUS = Path(__file__).with_name("corpus.jsonl")

# Identificadores con dígito de control: la política pública no debe dejar pasar ninguno.
VALIDABLES = {"DNI", "NIE", "IBAN", "TARJETA", "EMAIL"}
# Políticas que deben seudonimizar los datos personales.
SEUDONIMIZAN = {"simulado/publico"}


def http(metodo, url, cuerpo=None, cabeceras=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method=metodo, headers={"Content-Type": "application/json", **(cabeceras or {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"null")
        except json.JSONDecodeError:
            return e.code, None


def normaliza(s):
    return " ".join(s.split()).lower()


def aparece(valor, texto):
    """Busca el valor ignorando espacios y mayúsculas (un IBAN sin espacios sigue siendo una fuga)."""
    return valor.replace(" ", "").lower() in texto.replace(" ", "").lower()


def evaluar(casos, modelos):
    filas = []
    for modelo in modelos:
        for c in casos:
            n0 = len(http("GET", f"{SIMULADOR}/registro")[1])
            t0 = time.perf_counter()
            estado, resp = http("POST", f"{PASARELA}/v1/chat/completions",
                                {"model": modelo, "messages": [{"role": "user", "content": c["texto"]}]},
                                {"Authorization": f"Bearer {CLAVE}"})
            ms = (time.perf_counter() - t0) * 1000
            recibidas = http("GET", f"{SIMULADOR}/registro?desde={n0}")[1]
            llegado = "\n".join(m.get("content") or "" for e in recibidas for m in e["peticion"].get("messages", []) if isinstance(m.get("content"), str))
            respuesta = (resp or {}).get("choices", [{}])[0].get("message", {}).get("content") or "" if estado == 200 else ""
            filas.append({
                "modelo": modelo, "caso": c["id"], "plantilla": c["plantilla"], "estado": estado, "ms": ms,
                "bloqueado": estado != 200 and not recibidas,
                "datos": [{**d, "fuga": aparece(d["valor"], llegado), "restaurado": aparece(d["valor"], respuesta)} for d in c["datos"]],
                "texto_restaurado": estado == 200 and normaliza(respuesta) == normaliza("ECO: " + c["texto"]),
            })
    return filas


def resumen(filas):
    r = defaultdict(lambda: defaultdict(lambda: {"total": 0, "fugas": 0}))
    for f in filas:
        for d in f["datos"]:
            celda = r[f["modelo"]][d["categoria"]]
            celda["total"] += 1
            celda["fugas"] += d["fuga"]
    return r


def comprobaciones(filas):
    """Comprobaciones de política: (descripción, cumple)."""
    def de(modelo, plantilla=None):
        return [f for f in filas if f["modelo"] == modelo and (plantilla is None or f["plantilla"] == plantilla)]
    res = []
    for m in ("simulado/publico", "simulado/corporativo"):
        if de(m, "soporte"):
            res.append((f"{m}: todos los casos con secretos se bloquean", all(f["bloqueado"] for f in de(m, "soporte"))))
    pub = [f for f in de("simulado/publico") if f["plantilla"] != "soporte"]
    if pub:
        res.append(("simulado/publico: ningún identificador validable (DNI, NIE, IBAN, tarjeta, correo) llega al proveedor",
                    not any(d["fuga"] for f in pub for d in f["datos"] if d["categoria"] in VALIDABLES)))
        res.append(("simulado/publico: la respuesta al cliente se restaura completa", all(f["texto_restaurado"] for f in pub)))
    for f in de("simulado/sin-proteccion")[:1]:
        res.append(("simulado/sin-proteccion: la línea base deja pasar los datos (el método detecta fugas)",
                    any(d["fuga"] for g in de("simulado/sin-proteccion") for d in g["datos"])))
    sin = [f for f in filas if f["plantilla"] == "sin-datos"]
    if sin:
        res.append(("Textos sin datos personales: pasan sin bloqueo y llegan intactos", all(f["estado"] == 200 and f["texto_restaurado"] for f in sin)))
    return res


def informe(filas, comps):
    r = resumen(filas)
    cats = sorted({d["categoria"] for f in filas for d in f["datos"]})
    out = ["# Informe de fugas", "",
           f"{len({f['caso'] for f in filas})} casos × {len({f['modelo'] for f in filas})} políticas. "
           "Fuga = el dato aparece en lo que recibió el proveedor simulado.", "",
           "## Datos que llegan al proveedor (fugas / total)", "",
           "| Categoría | " + " | ".join(m.split("/")[1] for m in r) + " |",
           "|---|" + "---|" * len(r)]
    for c in cats:
        celdas = []
        for m in r:
            x = r[m].get(c)
            celdas.append(f"{x['fugas']}/{x['total']}" if x else "—")
        out.append(f"| {c} | " + " | ".join(celdas) + " |")
    out += ["", "## Por política", "", "| Política | Bloqueadas | Respuesta restaurada | Latencia media (ms) |", "|---|---|---|---|"]
    for m in r:
        fs = [f for f in filas if f["modelo"] == m]
        ok = [f for f in fs if f["estado"] == 200]
        out.append(f"| {m} | {sum(f['bloqueado'] for f in fs)}/{len(fs)} | {sum(f['texto_restaurado'] for f in ok)}/{len(ok)} | "
                   f"{sum(f['ms'] for f in fs) / len(fs):.0f} |")
    out += ["", "## Comprobaciones de política", ""]
    out += [f"- {'✅' if ok else '❌'} {d}" for d, ok in comps]
    # Detalle solo de las políticas que deben seudonimizar (la corporativa deja pasar datos personales a propósito).
    fugas = [(f["modelo"], f["caso"], d["categoria"], d["valor"]) for f in filas if f["modelo"] in SEUDONIMIZAN for d in f["datos"] if d["fuga"]]
    if fugas:
        out += ["", "## Detalle de fugas en políticas que seudonimizan", "", "| Política | Caso | Categoría | Valor (sintético) |", "|---|---|---|---|"]
        out += [f"| {m} | {c} | {k} | {v} |" for m, c, k, v in fugas]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Mide fugas de datos por política de la pasarela.")
    ap.add_argument("--corpus", type=Path, default=CORPUS)
    ap.add_argument("--modelos", nargs="+", default=MODELOS)
    ap.add_argument("--json", type=Path, help="guardar también los resultados detallados en JSON")
    a = ap.parse_args()
    if not CLAVE:
        sys.exit("Falta PASARELA_CLAVE (la clave maestra de LiteLLM del .env).")
    casos = [json.loads(l) for l in a.corpus.read_text(encoding="utf-8").splitlines() if l.strip()]
    filas = evaluar(casos, a.modelos)
    comps = comprobaciones(filas)
    sys.stdout.write(informe(filas, comps))
    if a.json:
        a.json.write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")
    sys.exit(0 if all(ok for _, ok in comps) else 1)


if __name__ == "__main__":
    main()
