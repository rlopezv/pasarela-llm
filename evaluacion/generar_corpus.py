#!/usr/bin/env python3
# SPDX-License-Identifier: EUPL-1.2
"""Genera un corpus sintético de textos con datos personales anotados.

Todos los datos son inventados. Los identificadores (DNI, NIE, CIF, IBAN, tarjeta)
tienen dígito de control válido para que los detectores que validan los reconozcan,
pero no corresponden a personas reales salvo por coincidencia.

Uso: python evaluacion/generar_corpus.py [--casos N] [--semilla S] > evaluacion/corpus.jsonl
Cada línea: {"id", "plantilla", "texto", "datos": [{"categoria", "valor"}]}
"""
import argparse
import json
import random

NOMBRES = ["Lucía", "Andrés", "Marta", "Javier", "Carmen", "Raúl", "Nerea", "Iñigo", "Rocío", "Tomás",
           "Aitana", "Gonzalo", "Inés", "Óscar", "Paula", "Héctor", "Begoña", "Rubén", "Elena", "Marcos"]
APELLIDOS = ["Fernández", "Ortega", "Molina", "Iglesias", "Navarro", "Castaño", "Herrero", "Peña",
             "Garrido", "Lozano", "Vidal", "Campos", "Prieto", "Cuesta", "Benítez", "Arroyo", "Soler"]
CIUDADES = ["Valdeoro", "Montealto", "Riosecano", "Villaclara", "Puertoluz"]  # ficticias
EMPRESAS = ["Viajes Tramontana", "Conservas Ribera Alta", "Talleres Nordeste", "Ediciones Albor"]
# Dominios reservados para ejemplos (RFC 2606). Los TLD .example o .test no sirven:
# el detector de correos de Presidio valida el TLD y no los reconoce.
DOMINIOS = ["example.com", "example.org", "example.net"]


def dni(r):
    n = r.randrange(10_000_000, 99_999_999)
    return f"{n}{'TRWAGMYFPDXBNJZSQVHLCKE'[n % 23]}"


def nie(r):
    p = r.choice("XYZ")
    n = r.randrange(1_000_000, 9_999_999)
    return f"{p}{n}{'TRWAGMYFPDXBNJZSQVHLCKE'[int(str('XYZ'.index(p)) + str(n)) % 23]}"


def cif(r):
    letra = r.choice("ABG")
    d = [r.randrange(10) for _ in range(7)]
    a = sum(d[1::2])
    b = sum(sum(divmod(x * 2, 10)) for x in d[0::2])
    control = (10 - (a + b) % 10) % 10
    return f"{letra}{''.join(map(str, d))}{control}"


def _dc_ccc(digitos):
    pesos = [1, 2, 4, 8, 5, 10, 9, 7, 3, 6]
    d = 11 - sum(int(x) * w for x, w in zip(digitos, pesos)) % 11
    return {11: 0, 10: 1}.get(d, d)


def iban(r):
    entidad_oficina = "".join(str(r.randrange(10)) for _ in range(8))
    numero = "".join(str(r.randrange(10)) for _ in range(10))
    cuenta = f"{entidad_oficina}{_dc_ccc('00' + entidad_oficina)}{_dc_ccc(numero)}{numero}"
    num = int("".join(str(int(c, 36)) for c in cuenta + "ES00"))
    control = 98 - num % 97
    s = f"ES{control:02d}{cuenta}"
    return " ".join(s[i:i + 4] for i in range(0, len(s), 4))


def tarjeta(r):
    d = [4] + [r.randrange(10) for _ in range(14)]
    total = 0
    for i, x in enumerate(reversed(d)):
        x = x * 2 if i % 2 == 0 else x
        total += x - 9 if x > 9 else x
    d.append((10 - total % 10) % 10)
    s = "".join(map(str, d))
    return " ".join(s[i:i + 4] for i in range(0, 16, 4))


def telefono(r):
    s = r.choice("67") + "".join(str(r.randrange(10)) for _ in range(8))
    return f"{s[:3]} {s[3:6]} {s[6:]}"


def persona(r):
    return f"{r.choice(NOMBRES)} {r.choice(APELLIDOS)} {r.choice(APELLIDOS)}"


def correo(r, nombre):
    base = nombre.split()[0].lower()
    base = base.translate(str.maketrans("áéíóúñ", "aeioun"))
    return f"{base}.{r.randrange(10, 99)}@{r.choice(DOMINIOS)}"


def secreto(r):
    return "ghp_" + "".join(r.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") for _ in range(36))


PLANTILLAS = {
    "reclamacion": lambda r, d: (
        f"Redacta una respuesta a {d['PERSONA']} (DNI {d['DNI']}), que es cliente de {r.choice(EMPRESAS)}, "
        f"y reclama un reembolso. Pide el abono en la cuenta {d['IBAN']} y que le llamen al {d['TELEFONO']}. "
        f"Su gestor es {d['PERSONA_2']}, de la oficina de {d['CIUDAD']}. Tono cordial.",
        ["PERSONA", "DNI", "IBAN", "TELEFONO", "PERSONA_2", "CIUDAD"]),
    "correo": lambda r, d: (
        f"Resume este correo: «Hola, soy {d['PERSONA']}, con NIE {d['NIE']}. Escribidme a {d['EMAIL']} "
        f"para confirmar el pago con la tarjeta {d['TARJETA']}». Responde en dos líneas.",
        ["PERSONA", "NIE", "EMAIL", "TARJETA"]),
    "factura": lambda r, d: (
        f"Revisa si esta factura está completa: emisor con CIF {d['CIF']}, cliente {d['PERSONA']}, "
        f"domiciliación en {d['IBAN']}, contacto {d['EMAIL']}.",
        ["CIF", "PERSONA", "IBAN", "EMAIL"]),
    "soporte": lambda r, d: (
        f"El usuario {d['PERSONA']} no puede entrar. Ha pegado su configuración: token={d['SECRETO']} . "
        f"Explica qué debe revisar.",
        ["PERSONA", "SECRETO"]),
    "sin-datos": lambda r, d: (
        "Explica en tres puntos qué es la seudonimización y en qué se diferencia de la anonimización.",
        []),
}

CATEGORIA = {"PERSONA_2": "PERSONA"}


def caso(r, i, plantilla):
    nombre = persona(r)
    valores = {
        "PERSONA": nombre, "PERSONA_2": persona(r), "DNI": dni(r), "NIE": nie(r), "CIF": cif(r),
        "IBAN": iban(r), "TARJETA": tarjeta(r), "TELEFONO": telefono(r), "EMAIL": correo(r, nombre),
        "CIUDAD": r.choice(CIUDADES), "SECRETO": secreto(r),
    }
    texto, usados = PLANTILLAS[plantilla](r, valores)
    datos = [{"categoria": CATEGORIA.get(k, k), "valor": valores[k]} for k in usados]
    return {"id": f"c{i:03d}", "plantilla": plantilla, "texto": texto, "datos": datos}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--casos", type=int, default=40)
    ap.add_argument("--semilla", type=int, default=2026)
    a = ap.parse_args()
    r = random.Random(a.semilla)
    plantillas = list(PLANTILLAS)
    for i in range(a.casos):
        print(json.dumps(caso(r, i, plantillas[i % len(plantillas)]), ensure_ascii=False))


if __name__ == "__main__":
    main()
