"""Resume una sesión de Claude Code: qué skills, agentes y comandos se lanzaron, cuántos
tokens gastó y cuántos minutos duró. Si la sesión lanzó subagentes, da lo mismo para cada uno.

Uso: python leer_sesion.py [archivo.jsonl | carpeta de un repositorio]
  - con un archivo .jsonl, lee esa sesión;
  - con una carpeta, lee la sesión más reciente que se abrió en esa carpeta;
  - sin nada, lee la sesión más reciente de la carpeta actual.
Las sesiones están en ~/.claude/projects/<carpeta-del-proyecto>/<id>.jsonl
"""
import collections
import datetime
import glob
import json
import os
import re
import sys


def leer(path):
    """Lee un archivo de sesión y devuelve lo que pasó en él."""
    herramientas = collections.Counter()
    skills, agentes, comandos = [], [], []
    usos = {}  # id del mensaje -> usage. Un mensaje ocupa varias líneas con el mismo usage.
    inicio = fin = None
    with open(path, encoding="utf-8") as archivo:
        for numero, linea in enumerate(archivo):
            try:
                registro = json.loads(linea)
            except json.JSONDecodeError:
                continue
            if not isinstance(registro, dict):
                continue
            # Empieza en el primer mensaje de la persona y acaba en el último del modelo. Los
            # demás registros no son tiempo de trabajo: un subagente hereda adjuntos con la
            # hora de la sesión que lo lanzó, y su resultado puede entregarse minutos después.
            tipo = registro.get("type")
            hora = momento(registro.get("timestamp")) if tipo in ("user", "assistant") else None
            if hora:
                inicio = min(inicio, hora) if inicio else hora
                if tipo == "assistant":
                    fin = max(fin, hora) if fin else hora
            mensaje = registro.get("message")
            if not isinstance(mensaje, dict):
                continue
            if isinstance(mensaje.get("usage"), dict):
                usos[mensaje.get("id") or f"linea-{numero}"] = mensaje["usage"]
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
                    agentes.append(datos.get("description") or datos.get("subagent_type") or "?")
    tokens = collections.Counter()
    for uso in usos.values():
        for clave, valor in uso.items():
            if isinstance(valor, int):
                tokens[clave] += valor
    return {
        "herramientas": herramientas, "skills": skills, "agentes": agentes,
        "comandos": comandos, "tokens": tokens, "minutos": minutos(inicio, fin),
    }


def momento(texto):
    try:
        hora = datetime.datetime.fromisoformat(texto.replace("Z", "+00:00"))
    except (AttributeError, ValueError):
        return None
    return hora if hora.tzinfo else hora.replace(tzinfo=datetime.timezone.utc)


def minutos(inicio, fin):
    if not inicio or not fin:
        return None
    return max(1, round((fin - inicio).total_seconds() / 60))


def miles(numero):
    return f"{numero:,}".replace(",", ".")


def total(tokens):
    """El número para la columna «Tokens»: lo que el modelo escribió más lo que leyó nuevo."""
    return tokens["output_tokens"] + tokens["input_tokens"] + tokens["cache_creation_input_tokens"]


def linea_tokens(tokens):
    return (f"{miles(total(tokens))} tokens ({miles(tokens['output_tokens'])} escritos, "
            f"{miles(tokens['input_tokens'] + tokens['cache_creation_input_tokens'])} leídos nuevos; "
            f"aparte, {miles(tokens['cache_read_input_tokens'])} releídos de caché)")


def carpeta_de_proyectos():
    """La carpeta donde Claude Code guarda las sesiones, una subcarpeta por repositorio."""
    config = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return os.path.join(config, "projects")


def sesiones_de(carpeta):
    """Las sesiones que Claude Code guardó para un repositorio, de la más antigua a la más reciente."""
    proyectos = carpeta_de_proyectos()
    buscada = re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(carpeta)).lower()
    if os.path.isdir(proyectos):
        for nombre in os.listdir(proyectos):
            if nombre.lower() == buscada:
                return sorted(glob.glob(os.path.join(proyectos, nombre, "*.jsonl")), key=os.path.getmtime)
    return []


def sesion_mas_reciente(carpeta):
    """La sesión más reciente que Claude Code guardó para un repositorio."""
    sesiones = sesiones_de(carpeta)
    if sesiones:
        return sesiones[-1]
    sys.exit(f"No encuentro sesiones de {os.path.abspath(carpeta)} en {carpeta_de_proyectos()}.\n"
             "Pasa la ruta del archivo .jsonl de la sesión.")


def main(argumentos):
    for salida in (sys.stdout, sys.stderr):
        if hasattr(salida, "reconfigure"):
            salida.reconfigure(encoding="utf-8", errors="replace")
    destino = argumentos[0] if argumentos else os.getcwd()
    path = sesion_mas_reciente(destino) if os.path.isdir(destino) else destino
    if not os.path.isfile(path):
        sys.exit(f"No existe {path}.\n{__doc__}")

    principal = leer(path)
    print("Sesión:", path)
    print("Comandos que lanzó la persona:", ", ".join(principal["comandos"]) or "ninguno")
    print("Skills que cargó el modelo:   ", ", ".join(principal["skills"]) or "ninguna")
    print("Subagentes que lanzó:         ", ", ".join(principal["agentes"]) or "ninguno")
    print("Llamadas a herramientas:      ",
          ", ".join(f"{n} {v}" for n, v in principal["herramientas"].most_common()) or "ninguna")
    print("Minutos:                      ", principal["minutos"] or "?")
    print("Tokens de la sesión principal:", linea_tokens(principal["tokens"]))

    carpeta = os.path.join(os.path.splitext(path)[0], "subagents")
    archivos = sorted(glob.glob(os.path.join(carpeta, "*.jsonl")), key=os.path.getmtime)
    if not archivos:
        return
    print()
    print(f"Subagentes de esta sesión ({len(archivos)}), uno por uno. Sus tokens no están en la línea de arriba:")
    suma = collections.Counter()
    for archivo in archivos:
        ficha = {}
        try:
            with open(os.path.splitext(archivo)[0] + ".meta.json", encoding="utf-8") as meta:
                ficha = json.load(meta)
        except (OSError, json.JSONDecodeError):
            pass
        datos = leer(archivo)
        suma += datos["tokens"]
        nombre = ficha.get("description") or os.path.basename(archivo)
        tipo = ficha.get("agentType") or "?"
        print(f"- {nombre} (agente: {tipo})")
        print(f"    minutos: {datos['minutos'] or '?'} · {linea_tokens(datos['tokens'])}")
        print("    skills que cargó:", ", ".join(datos["skills"]) or "ninguna")
        print("    herramientas:", ", ".join(f"{n} {v}" for n, v in datos["herramientas"].most_common()) or "ninguna")
    print("Tokens de todos los subagentes juntos:", linea_tokens(suma))


if __name__ == "__main__":
    if len(sys.argv) > 2 or (len(sys.argv) == 2 and sys.argv[1] in ("-h", "--help")):
        sys.exit(__doc__)
    main(sys.argv[1:])
