"""Resume una sesión de Claude Code: qué skills, agentes y comandos se lanzaron, y cuántos tokens gastó.

Uso: python leer_sesion.py <archivo.jsonl>
Las sesiones están en ~/.claude/projects/<carpeta-del-proyecto>/<id>.jsonl
"""
import collections
import glob
import json
import os
import re
import sys


def main(path):
    herramientas = collections.Counter()
    skills, agentes, comandos = [], [], []
    tokens = collections.Counter()
    with open(path, encoding="utf-8") as archivo:
        for linea in archivo:
            try:
                registro = json.loads(linea)
            except json.JSONDecodeError:
                continue
            mensaje = registro.get("message")
            if not isinstance(mensaje, dict):
                continue
            for clave, valor in (mensaje.get("usage") or {}).items():
                if isinstance(valor, int):
                    tokens[clave] += valor
            contenido = mensaje.get("content")
            if isinstance(contenido, str):
                comandos += re.findall(r"<command-name>(.*?)</command-name>", contenido)
                continue
            for bloque in contenido or []:
                if not isinstance(bloque, dict):
                    continue
                if bloque.get("type") == "text":
                    comandos += re.findall(r"<command-name>(.*?)</command-name>", bloque.get("text", ""))
                if bloque.get("type") != "tool_use":
                    continue
                nombre = bloque.get("name", "")
                datos = bloque.get("input") or {}
                herramientas[nombre] += 1
                if nombre == "Skill":
                    skills.append(datos.get("skill") or datos.get("command") or "?")
                if nombre in ("Agent", "Task"):
                    agentes.append(datos.get("subagent_type") or datos.get("description") or "?")

    print("Comandos que lanzó la persona:", ", ".join(comandos) or "ninguno")
    print("Skills que cargó el modelo:   ", ", ".join(skills) or "ninguna")
    print("Subagentes que lanzó:         ", ", ".join(agentes) or "ninguno")
    print("Llamadas a herramientas:")
    for nombre, veces in herramientas.most_common():
        print(f"  {nombre}: {veces}")
    print("Tokens de la sesión principal:")
    imprimir_tokens(tokens)
    carpeta = os.path.join(os.path.splitext(path)[0], "subagents")
    de_subagentes = collections.Counter()
    for otro in glob.glob(os.path.join(carpeta, "*.jsonl")):
        de_subagentes += tokens_de(otro)
    if de_subagentes:
        print("Tokens de sus subagentes (se suman a los de arriba):")
        imprimir_tokens(de_subagentes)


def tokens_de(path):
    tokens = collections.Counter()
    with open(path, encoding="utf-8") as archivo:
        for linea in archivo:
            try:
                mensaje = json.loads(linea).get("message")
            except json.JSONDecodeError:
                continue
            if isinstance(mensaje, dict):
                for clave, valor in (mensaje.get("usage") or {}).items():
                    if isinstance(valor, int):
                        tokens[clave] += valor
    return tokens


def imprimir_tokens(tokens):
    print(f"  escritos por el modelo: {tokens['output_tokens']:,}")
    print(f"  leídos nuevos:          {tokens['input_tokens'] + tokens['cache_creation_input_tokens']:,}")
    print(f"  leídos de caché:        {tokens['cache_read_input_tokens']:,}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
