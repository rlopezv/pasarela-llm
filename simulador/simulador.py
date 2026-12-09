#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Proveedor simulado: hace de «modelo público» y registra exactamente lo que recibe.

API compatible con OpenAI (subconjunto):
  POST /v1/chat/completions   Registra la petición y responde con un eco del
                              último mensaje del usuario, para comprobar si la
                              pasarela restaura los marcadores.
  GET  /v1/models             Lista un único modelo, «simulado».
  GET  /registro?desde=N      Peticiones recibidas a partir del número N (JSON).
  DELETE /registro            Vacía el registro.
  GET  /salud                 Comprobación de estado.

Sin dependencias: solo la biblioteca estándar. El registro se guarda en memoria
y, si se define REGISTRO_FICHERO, también en un fichero JSON Lines.
"""
import json
import os
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PUERTO = int(os.environ.get("PUERTO", "8000"))
FICHERO = os.environ.get("REGISTRO_FICHERO")
PREFIJO_ECO = "ECO: "

_registro = []
_cerrojo = threading.Lock()


def texto_de(contenido):
    """Extrae el texto de un mensaje (cadena o lista de partes)."""
    if isinstance(contenido, str):
        return contenido
    if isinstance(contenido, list):
        return "\n".join(p.get("text", "") for p in contenido if isinstance(p, dict))
    return ""


def registrar(peticion):
    with _cerrojo:
        entrada = {"n": len(_registro), "instante": time.time(), "peticion": peticion}
        _registro.append(entrada)
        if FICHERO:
            with open(FICHERO, "a", encoding="utf-8") as f:
                f.write(json.dumps(entrada, ensure_ascii=False) + "\n")
        return entrada["n"]


class Manejador(BaseHTTPRequestHandler):
    server_version = "simulador/0.1"

    def _json(self, codigo, cuerpo):
        datos = json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, formato, *args):  # sin ruido en la salida
        pass

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/salud":
            return self._json(200, {"estado": "ok"})
        if url.path == "/v1/models":
            return self._json(200, {"object": "list", "data": [{"id": "simulado", "object": "model", "owned_by": "laboratorio"}]})
        if url.path == "/registro":
            desde = int(parse_qs(url.query).get("desde", ["0"])[0])
            with _cerrojo:
                return self._json(200, _registro[desde:])
        self._json(404, {"error": "ruta desconocida"})

    def do_DELETE(self):
        if urlparse(self.path).path == "/registro":
            with _cerrojo:
                _registro.clear()
            return self._json(200, {"estado": "vacío"})
        self._json(404, {"error": "ruta desconocida"})

    def do_POST(self):
        if urlparse(self.path).path not in ("/v1/chat/completions", "/chat/completions"):
            return self._json(404, {"error": "ruta desconocida"})
        longitud = int(self.headers.get("Content-Length", "0"))
        try:
            peticion = json.loads(self.rfile.read(longitud) or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"error": "JSON no válido"})
        registrar(peticion)

        mensajes = peticion.get("messages") or []
        ultimo = next((texto_de(m.get("content")) for m in reversed(mensajes) if m.get("role") == "user"), "")
        respuesta = PREFIJO_ECO + ultimo
        ident = "simulado-" + uuid.uuid4().hex[:12]
        modelo = peticion.get("model", "simulado")
        uso = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}

        if peticion.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for delta, fin in (({"role": "assistant", "content": respuesta}, None), ({}, "stop")):
                trozo = {"id": ident, "object": "chat.completion.chunk", "created": int(time.time()), "model": modelo,
                         "choices": [{"index": 0, "delta": delta, "finish_reason": fin}]}
                self.wfile.write(f"data: {json.dumps(trozo, ensure_ascii=False)}\n\n".encode("utf-8"))
            self.wfile.write(b"data: [DONE]\n\n")
            return

        self._json(200, {
            "id": ident, "object": "chat.completion", "created": int(time.time()), "model": modelo,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": respuesta}, "finish_reason": "stop"}],
            "usage": uso,
        })


if __name__ == "__main__":
    print(f"Proveedor simulado escuchando en el puerto {PUERTO}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PUERTO), Manejador).serve_forever()
