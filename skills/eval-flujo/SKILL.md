---
name: eval-flujo
description: Compara dos o tres formas de hacer la misma tarea con Claude Code (una skill contra una sesión sin ella, una skill contra su versión mejorada, una skill contra un agente, vuestro flujo contra una sesión normal) y decide con datos cuál os quedáis. Ayuda a escribir el plan, lanza cada ejecución en un subagente con su propio worktree, las corrige con las comprobaciones acordadas y deja un informe HTML. Úsala cuando alguien pida un eval, comparar dos formas de trabajar, o saber si una skill, un agente o un comando mejora de verdad el resultado.
---

# eval-flujo: comparar formas de trabajar con la misma tarea

Un **eval** (evaluación) es un examen: la misma tarea pasa por dos o tres formas de trabajar, varias veces, y todas las ejecuciones se corrigen con las mismas preguntas de sí o no. Responde con datos a preguntas como «¿mi skill da mejor resultado que una sesión sin ella?» o «¿este añadido mejora la skill o solo la alarga?».

Tiene cuatro pasos: el plan, las ejecuciones, la corrección y el informe. Deja dos archivos en `docs/evals/<nombre>/`, dentro del repositorio de la persona: `plan.md` e `informe.html`. Las carpetas `plantillas/`, `scripts/` y `ejemplos/` que se nombran aquí están en la carpeta de esta skill.

## Palabras que usa esta skill

- **Tarea:** el cambio pequeño que se pide, el mismo en todas las ejecuciones. Mejor si se hace en unos 10 minutos.
- **Forma:** cada manera de trabajar que se compara. Se llaman A y B (y C si hay tres), más el nombre que les dé la persona: «con la skill», «sesión limpia». Entre una forma y otra cambia **una sola cosa**. Si cambian dos, no se sabrá cuál explica la diferencia.
- **Ejecución:** una vez que se hace la tarea de principio a fin. A1 y A2 son las dos ejecuciones de la forma A.
- **Comprobación:** una pregunta que se responde con sí o no mirando el resultado. «Sí» es siempre el resultado bueno. Ejemplo: «¿solo cambiaron archivos que la tarea pedía?».
- **Regla de decisión:** la frase que dice qué resultado hace falta para quedarse con una forma. Se escribe antes de ejecutar nada.

## Reglas para ti, Claude

- La persona decide; tú propones, lanzas, lees y cuentas. La tarea, las comprobaciones y la regla de decisión las propones tú y las aprueba ella.
- Explica mientras guías: al empezar cada paso, di en una o dos frases qué se va a hacer y por qué. No des una clase.
- No hagas tú ninguna ejecución en esta sesión, que ya conoce el plan: cada ejecución va en un subagente nuevo.
- Un subagente recibe solo la tarea y lo que define su forma. No le digas que es un eval, ni cuáles son las comprobaciones, ni que hay otras formas.
- No cambies el plan después de ver resultados. Si la persona quiere cambiar una comprobación a mitad, apúntalo como límite en el informe.
- Nunca datos de producción: la app corre en local con datos inventados, y si algo crea tareas en vuestro gestor de tickets (Jira, Linear, YouTrack), en un proyecto de pruebas.
- Escribe en frases completas y sin jerga.

## Paso 1 · El plan (antes de ejecutar nada)

El plan sale de una conversación, no de un formulario. Tu trabajo es entender qué quiere saber la persona y llevarla, decisión a decisión, hasta un eval pequeño que se pueda lanzar hoy.

### Antes de preguntar, mira el repositorio

Lee qué piezas hay en `.claude/skills/`, `.claude/agents/` y `.claude/commands/`, las que vengan de un plugin instalado, y el `CLAUDE.md`. Cuando la persona nombre una pieza, léela entera antes de seguir. Si ya trae algo pensado (notas, un tablero, una idea suelta), pídele que lo pegue. No preguntes nada que el repositorio o lo que ha pegado ya respondan.

### Los fallos que ya pasaron están en las sesiones guardadas

Claude Code guarda en el ordenador de cada persona sus sesiones recientes. Una comprobación sacada de ahí vale más que una inventada, porque vigila un fallo que ya ocurrió: una vez en que la persona tuvo que corregir el trabajo.

Cuando se sepa qué pieza se pone a examen (decisión 1), lanza `python scripts/leer_correcciones.py <raíz del repositorio> --pieza <nombre>`. Lista cada momento en que la persona interrumpió al modelo, rechazó una herramienta o escribió después de una respuesta, junto a lo que el modelo acababa de hacer. Sin `--pieza` lee todas las sesiones del repositorio, que es lo que toca cuando la pieza todavía no existe y se quiere saber qué falla sin ella. Si la lista sale muy larga, `--dias 14` la deja en las dos últimas semanas.

El script no sabe qué es una corrección, y la mayoría de los mensajes son solo la petición siguiente. Lee la lista y quédate con los momentos en que la persona rehízo, deshizo o prohibió algo. Agrúpalos por problema, igual que en el paso 3: un nombre corto por grupo, cuántas veces pasó y en cuántas sesiones. Enseña los grupos en la decisión 2, cada uno con un caso contado en una frase, y que la persona diga cuáles reconoce y cuáles le importan.

- Cada grupo que la persona elija da una comprobación de tipo «fallo ya visto» en la decisión 6. La petición de una de esas sesiones puede ser la tarea de la decisión 5.
- En el plan, cuenta el fallo con tus palabras. No copies mensajes de las sesiones, que pueden llevar datos de un cliente.
- La lista tiene dos límites: solo ve las sesiones de este ordenador, no las del resto del equipo, y Claude Code borra las antiguas (el ajuste `cleanupPeriodDays` dice a los cuántos días). Si no hay sesiones, o de la lista no sale ningún grupo, dilo, sigue con lo que la persona recuerde y apúntalo como límite en el informe.

### Cómo preguntar

- **Una decisión por turno**, con la herramienta de preguntas si la tienes (`AskUserQuestion`). Tu recomendación va primero, con su razón, sacada de lo que has leído; después, las alternativas reales.
- **Las opciones salen de su repositorio y llevan sus nombres**: no «una skill», sino «vuestra skill `alta-tarea`».
- **Concreta lo vago en el mismo turno**: «Dices que "funcione mejor". ¿Qué verías en el resultado si funcionara mejor?».
- **Lleva la contraria cuando el eval vaya a salir mal**, y di por qué: cambian dos cosas entre las formas; la tarea es demasiado grande; una comprobación no se responde con sí o no, o nadie sabe cómo mirarla; la regla da por bueno cualquier resultado.
- **Si la persona no sabe qué contestar**, explica esa decisión en dos frases con un ejemplo de su propio repositorio y propón tú.

### Las decisiones que el plan necesita

Van más o menos en este orden. No son un cuestionario: salta las que ya estén claras y párate en las que no.

1. **Qué se pone a examen:** una skill, un agente, un comando, o un flujo entero (un comando que lanza varios agentes). Si es un flujo entero y es su primer eval, recomienda empezar por una de sus piezas: el eval es más pequeño y la diferencia se ve mejor.
2. **Qué les hace dudar de esa pieza:** un fallo que vieron, un cambio que quieren hacerle, o la sospecha de que sobra. De aquí salen la pregunta del eval y al menos una comprobación. Antes de preguntarlo, mira las sesiones guardadas y enseña los grupos de correcciones que salgan.
3. **Contra qué se compara.** Depende de la duda:
   - «¿sirve para algo?»: la pieza contra una sesión limpia, que recibe solo la tarea;
   - «¿este cambio la mejora?»: la pieza tal como está contra la pieza con el cambio;
   - «¿mejor como skill o como agente?»: una contra el otro;
   - las dos primeras dudas a la vez: tres formas, que son la sesión limpia, la pieza actual y la pieza con el cambio.
   Entre una forma y otra cambia una sola cosa. Si una forma todavía no existe (la skill con el cambio, el agente), ayuda a escribirla ahora, en la carpeta `formas/` del paso 2 y sin tocar la original.
4. **La pregunta del eval**, en una frase. Proponla tú con lo anterior y que la persona la corrija. Ejemplo: «¿La skill de alta de tareas describe solo el problema si le añadimos esa instrucción?».
5. **La tarea:** un encargo real y pequeño de los que esa pieza hace, con su texto exacto, que recibirán igual todas las ejecuciones. Propón uno o dos sacados del repositorio. Si el resultado no es código (una tarea para el gestor de tickets, un texto, un CSV), la tarea pide dejarlo en un archivo `resultado.md` en la raíz, sin crear nada fuera del repositorio.
6. **Las comprobaciones:** entre tres y seis preguntas de sí o no. Propón hasta diez, sacadas de lo que la pieza promete y del fallo que vieron, y que la persona elija. Que cubran estos tres tipos:
   - *el resultado*: lo que tiene que verse o pasar para dar la tarea por hecha;
   - *el camino*: si se tocaron archivos fuera de la tarea, si se usó la pieza que se esperaba;
   - *un fallo ya visto*: algo que salió mal otro día y que no se quiere volver a ver. Si sale de las sesiones guardadas, el plan dice cuántas veces se vio.
   Cada comprobación dice cómo se mira: en el archivo de resultado, en `git diff --stat`, en un test, o a ojo por una persona.
7. **La regla de decisión.** Ejemplo: «Nos quedamos con la skill si pasa más comprobaciones que la sesión limpia y no gasta más del doble de tokens». Sin regla escrita no sigas al paso 2: después de ver los resultados, cualquiera encuentra una razón para quedarse con lo que construyó.
8. **Cuántas ejecuciones:** dos por forma. El modelo no responde igual dos veces, y con una sola no se distingue una diferencia real de la suerte. Di antes cuántos subagentes son (cuatro con dos formas, seis con tres) y que cada uno gasta tokens. Si la persona quiere gastar menos, una por forma, y se escribe como límite.

Cómo se lanzan las ejecuciones no se pregunta: sale de la decisión 1. Van en subagentes, salvo los dos casos del apartado «Cuando una ejecución no cabe en un subagente». Di cuál toca y por qué.

### Cerrar el plan

Escribe `docs/evals/<nombre>/plan.md` a partir de `plantillas/plan.md`. Enseña el plan completo, di en una frase qué va a pasar ahora y pide un «adelante» antes de lanzar nada. En `ejemplos/ejemplos.md` hay un eval real y comparaciones típicas, por si la persona quiere ver uno terminado.

## Paso 2 · Las ejecuciones

1. **Guarda las formas.** Copia a `docs/evals/<nombre>/formas/A/`, `formas/B/`… lo que define cada forma, tal como está ahora: la carpeta entera de la skill, el archivo del agente o la instrucción. Una sesión limpia no tiene carpeta. Las ejecuciones leen estas copias, así queda guardado qué se comparó aunque la skill cambie después.
2. **Comprueba el punto de partida.** Un worktree es una segunda copia de trabajo del repositorio, en otra carpeta y en otra rama, y solo contiene lo que está en un commit. Mira `git status`: si hay cambios sin commit que la tarea necesita, pide a la persona que haga commit. Apunta en el plan el commit del que parten todas (`git rev-parse HEAD`).
3. **Escribe el texto de cada forma.** Todos llevan la misma tarea y terminan igual: «Cuando termines, haz commit de tus cambios y responde con un resumen de tres líneas». Lo único que cambia es el principio:
   - forma con una skill: «Antes de empezar, lee `<ruta absoluta de formas/A>/SKILL.md` y trabaja como dice.»;
   - sesión limpia: nada. Si la skill que se compara está instalada, añade «No uses la skill `<nombre>`.»;
   - forma con un agente: lanza ese tipo de agente, o di «Lee `<ruta absoluta>` y trabaja como dice.»;
   - forma con una instrucción: la instrucción.
4. **Lanza todas las ejecuciones en el mismo mensaje**, cada una con la herramienta de subagentes (`Agent`), con aislamiento por worktree (`isolation: "worktree"`) y con su etiqueta como descripción («eval A1», «eval B2»). Así corren a la vez, cada una en su copia, y ninguna ve los cambios de otra. Si tu herramienta no tiene ese aislamiento, crea tú un worktree por ejecución (`git worktree add ../<repo>-eval-A1 -b eval/<nombre>/A1`) y di a cada subagente la ruta absoluta de su carpeta y que trabaje solo dentro de ella.
5. Mientras corren, cuenta a la persona qué está pasando y qué vais a mirar cuando terminen. No hagas tú la tarea ni leas la skill para adelantarte.

Si un subagente se para a preguntar o falla, eso es un resultado: se apunta, no se relanza con ayuda.

## Paso 3 · La corrección

Cuando terminen todas:

1. **Reúne lo que pasó en cada ejecución.** El aviso de fin de cada subagente da su carpeta, su rama, sus tokens y su duración. Con eso:
   - `git diff --stat <commit>..<rama>` para ver qué archivos cambió, y el archivo de resultado si lo hay;
   - `python scripts/leer_sesion.py` para ver, subagente por subagente, qué skills cargó, qué herramientas usó, sus tokens y sus minutos. Sin Python, usa los números del aviso.
2. **Responde cada comprobación con sí o no, y con la prueba al lado**: la línea del archivo, el nombre del archivo cambiado, la salida del test. Si no se puede mirar, se apunta «sin mirar», no «sí».
3. **Las comprobaciones a ojo las responde la persona.** Enséñale los resultados como «ejecución 1, 2, 3, 4», en orden mezclado y sin decir de qué forma es cada una, y que responda. Así no juzga con cariño lo que construyó.
4. **Una frase por ejecución: lo primero que salió mal**, tal como se ve, sin buscar todavía la causa. Propón tú la frase y que la persona la corrija. Si no salió nada mal, «nada». Después agrupa las frases que hablan del mismo problema, pon un nombre corto a cada grupo y cuenta cuántas caen en cada forma. El grupo más repetido es lo primero que merece arreglo, y da una comprobación nueva para el siguiente eval.
5. **Aplica la regla de decisión tal como está escrita** y di qué forma gana, o que no hay diferencia. Mira además si la peor ejecución de la forma que gana supera a la mejor de la otra: si es así, la diferencia es clara; si se cruzan, dilo, porque con tan pocas ejecuciones no se puede afirmar más.

## Paso 4 · El informe

Copia `plantillas/informe.html` a `docs/evals/<nombre>/informe.html` y sustituye el bloque de datos del final (el `<script id="datos">`) por los datos de este eval, con los mismos campos que trae de ejemplo y sin la línea `"ejemplo"`. No cambies nada más del archivo: él solo dibuja el veredicto, una barra de comprobaciones pasadas por forma, la tabla con una fila por ejecución, los fallos agrupados, los límites y el siguiente paso.

- En **límites** van siempre: cuántas ejecuciones por forma, que es una sola tarea, que las ejecuciones son subagentes y no sesiones normales, y cualquier ayuda o cambio de plan que hubiera.
- El **siguiente paso** es uno solo: quedarse con la forma que gana, arreglar el grupo de fallos más repetido, quitar la pieza que no aportó, o repetir con otra tarea.

Da a la persona la ruta del informe para que lo abra en el navegador, y resume el veredicto en dos frases. Un resultado «la sesión limpia lo hace igual de bien» es útil: significa que esa pieza se puede quitar y mantener menos cosas.

Para terminar, ofrece limpiar: `git worktree list` enseña los worktrees de las ejecuciones. Se quitan con `git worktree remove <carpeta>` cuando la persona ya no quiera mirarlos; sus ramas se quedan hasta que ella las borre. La carpeta `.claude/worktrees/` no se sube al repositorio.

## Cuando una ejecución no cabe en un subagente

Hay dos casos que van a mano, en sesiones nuevas de Claude Code que abre la persona:

- una forma es un comando (`/ticket`) o un flujo que lanza sus propios agentes, y el subagente no puede lanzarlos;
- la pregunta es si Claude carga una pieza **por sí solo** (una skill que no se lanza, un agente que no se usa). A un subagente se le dice qué leer, así que eso no lo mide.

Entonces prepara tú un worktree por ejecución con `git worktree add ../<repo>-eval-A1 -b eval/<nombre>/A1`. Si la forma es «sin una pieza» y la pieza está en el repositorio, quítala dentro de ese worktree y haz commit antes de empezar. Da a la persona, para cada ejecución, la carpeta que tiene que abrir y el texto exacto que tiene que pegar en una sesión nueva. Cuando termine cada una, léela con `python scripts/leer_sesion.py <carpeta del worktree>` y sigue por el paso 3. En los límites del informe se escribe que las ejecuciones fueron sesiones a mano.
