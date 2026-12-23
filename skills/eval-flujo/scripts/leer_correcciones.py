"""Lista los momentos en que la persona intervino en las sesiones de Claude Code de un
repositorio: interrumpió al modelo, rechazó una herramienta o escribió después de una
respuesta. De esos momentos salen los fallos reales que un eval debería comprobar.

El script no decide qué es una corrección: muchos mensajes son solo la petición siguiente.
Eso lo decide quien lee la lista.

Uso: python leer_correcciones.py [carpeta del repositorio] [--pieza NOMBRE] [--dias N]
  - sin carpeta, lee las sesiones de la carpeta actual;
  - --pieza deja solo las sesiones en que se lanzó esa skill, ese agente o ese comando;
  - --dias deja solo las sesiones de los últimos N días.
Solo ve las sesiones de este ordenador, y Claude Code borra las antiguas pasado un tiempo.
"""
import argparse
import json
import os
import re
import sys
import time

# Sin esta línea, importar leer_sesion deja una carpeta __pycache__ dentro de la skill.
sys.dont_write_bytecode = True
from leer_sesion import carpeta_de_proyectos, minutos, momento, sesiones_de  # noqa: E402

# Así marca Claude Code, dentro de la sesión, una interrupción y una herramienta rechazada.
INTERRUPCION = "[Request interrupted"
RECHAZO = "The user doesn't want to proceed with this tool use"
MOTIVO = "the user said:"
AVISO = re.compile(r"<system-reminder>.*?</system-reminder>", re.DOTALL)

LARGO_PERSONA = 400  # caracteres que se enseñan de lo que escribió la persona
LARGO_MODELO = 200   # y de lo último que dijo el modelo
PASOS = 4            # cuántas de las últimas herramientas del modelo se enseñan


def recorta(texto, largo):
    texto = re.sub(r"\s+", " ", texto or "").strip()
    return texto if len(texto) <= largo else texto[:largo - 1] + "…"


def texto_de(contenido):
    """El texto de un resultado de herramienta, que llega como cadena o como lista de bloques."""
    if isinstance(contenido, list):
        return " ".join(b.get("text", "") for b in contenido if isinstance(b, dict))
    return contenido or ""


def que_hizo(nombre, datos):
    """Una llamada a herramienta en pocas palabras: su nombre y sobre qué actuó."""
    if datos.get("file_path"):
        return f"{nombre} {'/'.join(re.split(r'[\\/]', str(datos['file_path']))[-3:])}"
    for clave in ("command", "skill", "pattern", "url", "description"):
        if datos.get(clave):
            return f"{nombre} {recorta(str(datos[clave]), 80)}"
    return nombre


def intervenciones_de(path):
    """Lee una sesión y devuelve sus datos y las intervenciones de la persona, en orden."""
    intervenciones = []
    skills, agentes, comandos = [], [], []
    llamadas = {}          # id de una llamada a herramienta -> qué hizo
    pasos = []             # lo que hizo el modelo desde el último mensaje de la persona
    dicho = ""             # lo último que dijo el modelo
    ha_respondido = False  # el primer mensaje de la sesión es la petición, no una intervención
    modelo_actuo = False   # si el modelo hizo algo desde la última intervención
    inicio = fin = None

    def apunta(clase, hora, antes, texto=""):
        intervenciones.append({"clase": clase, "hora": hora, "antes": antes, "dicho": dicho, "texto": texto})

    with open(path, encoding="utf-8") as archivo:
        for linea in archivo:
            try:
                registro = json.loads(linea)
            except json.JSONDecodeError:
                continue
            if not isinstance(registro, dict) or registro.get("isSidechain"):
                continue
            tipo = registro.get("type")
            mensaje = registro.get("message")
            if tipo not in ("user", "assistant") or not isinstance(mensaje, dict):
                continue
            hora = momento(registro.get("timestamp"))
            if hora:
                inicio = inicio or hora
                if tipo == "assistant":
                    fin = hora
            contenido = mensaje.get("content")
            bloques = [{"type": "text", "text": contenido}] if isinstance(contenido, str) else (contenido or [])
            bloques = [b for b in bloques if isinstance(b, dict)]

            if tipo == "assistant":
                ha_respondido = modelo_actuo = True
                for bloque in bloques:
                    if bloque.get("type") == "text" and bloque.get("text", "").strip():
                        dicho = bloque["text"]
                    elif bloque.get("type") == "tool_use":
                        nombre, datos = bloque.get("name", ""), bloque.get("input") or {}
                        llamadas[bloque.get("id")] = que_hizo(nombre, datos)
                        pasos.append(llamadas[bloque.get("id")])
                        if nombre == "Skill":
                            skills.append(datos.get("skill") or datos.get("command") or "?")
                        if nombre in ("Agent", "Task"):
                            agentes.append(datos.get("subagent_type") or "general-purpose")
                continue

            # Un registro "user" trae lo que escribió la persona, pero también los resultados de
            # las herramientas y textos que añade Claude Code (el cuerpo de una skill, avisos).
            ultima = intervenciones[-1] if intervenciones and not modelo_actuo else None
            for bloque in bloques:
                if bloque.get("type") == "tool_result":
                    texto = texto_de(bloque.get("content")).lstrip()
                    # Solo cuenta si el resultado empieza por la marca: la misma frase puede
                    # aparecer dentro de la salida de una herramienta que no se rechazó.
                    if bloque.get("is_error") and texto.startswith(RECHAZO):
                        rechazada = llamadas.get(bloque.get("tool_use_id"), "una herramienta")
                        motivo = texto.split(MOTIVO, 1)[1] if MOTIVO in texto else ""
                        if ultima and ultima["clase"] == "rechazo":
                            # Varias llamadas rechazadas a la vez son una sola intervención.
                            ultima["antes"].append(rechazada)
                            ultima["texto"] = ultima["texto"] or motivo
                        else:
                            apunta("rechazo", hora, [rechazada], motivo)
                            modelo_actuo = False
                            ultima = intervenciones[-1]
                    continue
                if bloque.get("type") != "text" or registro.get("isMeta") or registro.get("isCompactSummary"):
                    continue
                texto = AVISO.sub("", bloque.get("text", "")).strip()
                comandos += re.findall(r"<command-name>(.*?)</command-name>", texto)
                if texto.startswith(INTERRUPCION):
                    # Rechazar una herramienta deja también esta marca: es el mismo gesto.
                    if not (ultima and ultima["clase"] == "rechazo"):
                        apunta("interrupción", hora, pasos[-PASOS:])
                        modelo_actuo = False
                        ultima = intervenciones[-1]
                elif texto and not texto.startswith("<") and ha_respondido:
                    # Tras interrumpir o rechazar, lo siguiente que escribe la persona es su motivo.
                    if ultima and ultima["clase"] != "mensaje" and not ultima["texto"].strip():
                        ultima["texto"] = texto
                    else:
                        apunta("mensaje", hora, pasos[-PASOS:], texto)
                        modelo_actuo = False
                        ultima = intervenciones[-1]
                    pasos = []

    return {
        "archivo": os.path.basename(path), "inicio": inicio, "minutos": minutos(inicio, fin),
        "skills": skills, "agentes": agentes, "comandos": comandos, "intervenciones": intervenciones,
    }


def usa_pieza(sesion, pieza):
    lanzadas = sesion["skills"] + sesion["agentes"] + sesion["comandos"]
    return any(pieza.lower() in nombre.lower() for nombre in lanzadas)


def unicos(nombres):
    return ", ".join(dict.fromkeys(nombres)) or "ninguno"


def fecha(hora, formato="%Y-%m-%d %H:%M"):
    return hora.astimezone().strftime(formato) if hora else "?"


def main():
    for salida in (sys.stdout, sys.stderr):
        if hasattr(salida, "reconfigure"):
            salida.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("carpeta", nargs="?", default=os.getcwd(), help="carpeta del repositorio")
    parser.add_argument("--pieza", help="solo las sesiones en que se lanzó esta skill, este agente o este comando")
    parser.add_argument("--dias", type=int, help="solo las sesiones de los últimos N días")
    opciones = parser.parse_args()

    archivos = sesiones_de(opciones.carpeta)
    if not archivos:
        sys.exit(f"No encuentro sesiones de {os.path.abspath(opciones.carpeta)} en {carpeta_de_proyectos()}.")
    if opciones.dias:
        limite = time.time() - opciones.dias * 86400
        archivos = [a for a in archivos if os.path.getmtime(a) >= limite]
    sesiones = [intervenciones_de(a) for a in archivos]
    if opciones.pieza:
        sesiones = [s for s in sesiones if usa_pieza(s, opciones.pieza)]
    sesiones = [s for s in sesiones if s["inicio"]]
    if not sesiones:
        sys.exit("Ninguna sesión guardada cumple esos filtros.")

    todas = [i for s in sesiones for i in s["intervenciones"]]
    cuenta = {clase: sum(1 for i in todas if i["clase"] == clase) for clase in ("mensaje", "interrupción", "rechazo")}
    con_alguna = [s for s in sesiones if s["intervenciones"]]
    print(f"Sesiones de {os.path.abspath(opciones.carpeta)}: {len(sesiones)}, "
          f"del {fecha(sesiones[0]['inicio'], '%d/%m/%Y')} al {fecha(sesiones[-1]['inicio'], '%d/%m/%Y')}"
          + (f", en las que se lanzó «{opciones.pieza}»" if opciones.pieza else "") + ".")
    print(f"En {len(con_alguna)} de ellas la persona intervino: {cuenta['mensaje']} mensajes tras una respuesta, "
          f"{cuenta['interrupción']} interrupciones y {cuenta['rechazo']} herramientas rechazadas.")
    print("Esta lista no dice cuáles son correcciones: muchos mensajes son solo la petición siguiente.")

    for sesion in con_alguna:
        print()
        print(f"Sesión del {fecha(sesion['inicio'])} · {sesion['minutos'] or '?'} min · {sesion['archivo']}")
        print(f"  skills: {unicos(sesion['skills'])} · agentes: {unicos(sesion['agentes'])} "
              f"· comandos: {unicos(sesion['comandos'])}")
        for numero, i in enumerate(sesion["intervenciones"], 1):
            print(f"  {numero}. {fecha(i['hora'], '%H:%M')} · {i['clase']}")
            if i["clase"] == "rechazo":
                print(f"       La persona rechazó: {'; '.join(i['antes'])}")
            elif i["antes"]:
                print(f"       El modelo acababa de usar: {'; '.join(i['antes'])}")
            if i["dicho"]:
                print(f"       Lo último que había dicho: «{recorta(i['dicho'], LARGO_MODELO)}»")
            if i["texto"].strip():
                print(f"       La persona escribió: «{recorta(i['texto'], LARGO_PERSONA)}»")


if __name__ == "__main__":
    main()
