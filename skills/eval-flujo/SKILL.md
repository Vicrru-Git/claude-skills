---
name: eval-flujo
description: Compara dos formas de hacer la misma tarea con Claude Code (por ejemplo, vuestro flujo de agentes contra una sesión normal, o un agente contra tres) y decide con datos cuál os quedáis. Úsala cuando alguien pida un eval, comparar dos flujos, o saber si una skill, un agente o un comando mejora de verdad el resultado.
---

# eval-flujo: comparar dos formas de trabajar con la misma tarea

Un **eval** (evaluación) es pasar la misma tarea por dos formas de trabajar, varias veces, y medir todas las ejecuciones con las mismas preguntas de sí o no. Sirve para responder con datos a una pregunta como «¿nuestro flujo de agentes da mejor resultado que una sesión normal de Claude Code?».

Esta skill guía a la persona por cinco pasos y deja tres documentos en `docs/evals/<nombre-del-eval>/`, dentro del repositorio de la persona: `plan.md`, `notas.md` y `resultados.md`. Las carpetas `plantillas/`, `scripts/` y `ejemplos/` que se nombran aquí están en la carpeta de esta skill, no en el repositorio de la persona.

## Palabras que usa esta skill

- **Tarea:** el cambio pequeño que se pide, el mismo en todas las ejecuciones. Mejor si se hace en unos 15 minutos.
- **Forma A y forma B:** las dos maneras de trabajar que se comparan. Entre A y B cambia **una sola cosa**. Si cambian dos, no se sabrá cuál explica la diferencia.
- **Ejecución:** una vez que se hace la tarea de principio a fin, en una sesión nueva de Claude Code.
- **Comprobación:** una pregunta que se responde con sí o no mirando el resultado. Ejemplo: «¿cambió algún archivo que el ticket no pedía?».
- **Regla de decisión:** la frase que dice qué resultado hace falta para quedarse con A. Se escribe antes de ejecutar nada.

## Reglas para ti, Claude

- La persona decide; tú preparas, lees y cuentas. No elijas tú la tarea, las comprobaciones ni la regla de decisión: propón y espera su respuesta.
- No hagas tú las ejecuciones en esta sesión. Cada ejecución va en una sesión nueva, para que ninguna herede el contexto de otra ni el de este eval.
- No cambies el plan después de ver resultados. Si la persona quiere cambiar una comprobación a mitad, apúntalo en `notas.md` como cambio y marca en la tabla las ejecuciones hechas antes del cambio.
- Nunca datos de producción: la app corre en local con datos inventados, y si el flujo crea tareas en vuestro gestor de tickets (Jira, Linear, YouTrack), en un proyecto de pruebas.
- Escribe en frases completas y sin jerga. Si usas una palabra de la lista de arriba, úsala siempre con el mismo significado.

## Paso 1 · El plan (antes de ejecutar nada)

Copia `plantillas/plan.md` a `docs/evals/<nombre>/plan.md` y rellénalo con la persona, una pregunta cada vez:

1. **La pregunta del eval**, en una frase. Ejemplo: «¿Nuestro comando `/ticket` hace menos cambios no pedidos que una sesión normal?».
2. **Forma A y forma B**, y la única cosa que cambia entre ellas. Tres comparaciones típicas:
   - el flujo completo (el comando que lanza los agentes) contra una sesión normal a la que se le pega el mismo ticket;
   - un agente que lo hace todo contra el mismo trabajo repartido entre varios agentes;
   - el flujo con una pieza (una skill, un agente) contra el mismo flujo sin esa pieza.
3. **La tarea**: el texto exacto del ticket, que se pegará igual en todas las ejecuciones, y el commit del que parten todas.
4. **Las comprobaciones**: entre tres y cinco preguntas de sí o no. Ayuda a la persona a cubrir estos tres tipos:
   - *el resultado*: lo que tiene que verse en la pantalla o pasar en un test para dar la tarea por hecha;
   - *el camino*: si se lanzó la skill o el agente que se esperaba, y si se tocaron archivos fuera del ticket;
   - *un fallo ya visto*: algo que salió mal otro día y que no se quiere volver a ver.
   Cada comprobación dice cómo se mira: en el navegador, en `git diff --stat`, en un test, o en el archivo de la sesión.
5. **La regla de decisión.** Ejemplo: «Nos quedamos con el flujo si pasa más comprobaciones que la sesión normal en las dos ejecuciones, y no gasta más del doble de tokens». Si no hay regla escrita, no sigas al paso 2.
6. **Cuántas ejecuciones:** dos por forma, cuatro en total. Con una sola por forma se tiene una anécdota: el modelo no responde igual dos veces, y sin repetir no se distingue una diferencia real de la suerte. Si no hay tiempo para cuatro, hacedlo con dos y escribidlo como límite en `resultados.md`.

## Paso 2 · Las ejecuciones

Prepara un sitio separado para cada ejecución, todas desde el mismo commit, para que ninguna vea los cambios de otra. Dos maneras; pregunta cuál encaja:

- **Una persona, una máquina:** un *worktree* por ejecución. Un worktree es una segunda copia de trabajo del mismo repositorio, en otra carpeta y en otra rama.
  `git worktree add ../eval-A1 -b eval/A1 <commit>` y lo mismo para `A2`, `B1` y `B2`.
- **Un equipo, varias máquinas:** cada persona hace una ejecución en su máquina, en una rama `eval/A1`, `eval/A2`, `eval/B1` o `eval/B2` creada desde el mismo commit. Sirve cuando la app pesa demasiado para arrancarla varias veces en un ordenador.

Dale a la persona, para cada ejecución, el texto exacto que tiene que pegar en una sesión nueva: en la forma A, el comando del flujo con el ticket; en la forma B, lo que diga el plan. Pídele que al terminar cada ejecución apunte la hora de inicio y de fin y haga un commit en su rama.

Si alguien ayuda a Claude a mitad de una ejecución (le corrige, le da una pista), se apunta: esa ayuda cuenta como parte del resultado.

## Paso 3 · Leer y anotar (codificación abierta)

Para cada ejecución, reúne lo que pasó:

- `git diff --stat <commit>..eval/A1` para ver qué archivos cambiaron;
- `python scripts/leer_sesion.py <archivo-de-sesión>` para ver qué skills y agentes se lanzaron y cuántos tokens se gastaron. Claude Code guarda cada sesión en `~/.claude/projects/<carpeta-del-proyecto>/<id>.jsonl`. Si no hay Python, saca los mismos datos leyendo ese archivo: las llamadas a las herramientas `Skill` y `Agent`, y los campos `usage`.

Después copia `plantillas/notas.md` y pide a la persona que escriba, para cada ejecución, **una frase con lo primero que salió mal**, sin categorías preparadas y sin buscar todavía la causa. Ejemplos: «no cargó la skill de backend», «cambió el estilo de un botón que nadie pidió». Si no salió nada mal, se escribe «nada». Esto se llama **codificación abierta** (*open coding*): mirar casos reales y apuntar lo que se ve, antes de decidir qué medir.

La frase la escribe la persona, no tú. Tú le enseñas los datos y, si te lo pide, le señalas qué mirar.

## Paso 4 · Agrupar (codificación axial)

Con las notas de todas las ejecuciones, y las de otros días si las hay:

1. Agrupa las frases que hablan del mismo problema y ponle a cada grupo un nombre corto. Ejemplo: «pieza que no se lanza», «cambios no pedidos», «criterio sin comprobar».
2. Cuenta cuántas notas caen en cada grupo, separando forma A y forma B.
3. Para el grupo más repetido, propón una comprobación nueva de sí o no que lo detecte. Se añade al plan para el **siguiente** eval, no para este.

Esto se llama **codificación axial** (*axial coding*): convertir notas sueltas en una lista corta de tipos de fallo, contados. El grupo más grande es lo primero que merece arreglo.

## Paso 5 · La tabla y el veredicto

Copia `plantillas/resultados.md` y rellena una fila por ejecución y una columna por comprobación, más tokens, minutos y ayudas de una persona. Después:

1. Aplica la regla de decisión del plan tal como está escrita y di qué forma gana, o que no hay diferencia.
2. Mira si la peor ejecución de la forma que gana supera a la mejor de la otra. Si es así, la diferencia es clara. Si las ejecuciones de A y de B se cruzan, dilo: con cuatro ejecuciones no se puede afirmar más.
3. Escribe los límites: cuántas ejecuciones, una sola tarea, quién ejecutó en qué máquina, qué ayudas hubo.
4. Escribe el siguiente paso, uno solo: arreglar la pieza del grupo más repetido, quitar la pieza que no aportó, o repetir el eval con otra tarea.

Un resultado «la sesión normal lo hace igual de bien» es útil: significa que esa pieza del flujo se puede quitar y mantener menos cosas.
