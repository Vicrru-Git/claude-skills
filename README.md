# claude-skills

Piezas para trabajar con Claude Code, listas para copiar a vuestro repositorio. Hay de tres tipos:

- Una **skill** es una carpeta con un archivo `SKILL.md` que le explica a Claude cómo hacer un tipo de tarea. Claude la carga cuando la tarea lo pide, o cuando la persona la invoca con `/nombre`.
- Un **comando** es un archivo de instrucciones que solo se ejecuta cuando una persona escribe `/nombre`.
- Un **agente** (o subagente) es una sesión aparte que Claude lanza para una parte del trabajo, con sus propias instrucciones y sus propias herramientas. Devuelve un resultado y su contexto no se mezcla con el de la sesión principal.

## Qué hay

| Pieza | Tipo | Para qué sirve |
|---|---|---|
| [`eval-flujo`](skills/eval-flujo/SKILL.md) | Skill | Comparar dos o tres formas de hacer la misma tarea con Claude Code (por ejemplo, una skill contra una sesión sin ella) y decidir con datos cuál os quedáis. Lanza las ejecuciones en subagentes y deja un informe HTML. |
| [`/issue`](commands/issue.md) | Comando y dos agentes | Llevar un ticket hasta un pull request abierto: un agente lo desarrolla, otro lo revisa sin conocer el razonamiento del primero, y una persona hace el merge. |
| [`/grill`](commands/grill.md) | Comando | Poner a prueba un plan antes de construirlo: Claude lee el código y cuestiona el plan decisión a decisión, hasta que queda claro qué se va a hacer. |
| [`/adr`](commands/adr.md) | Comando | Guardar una decisión de la sesión como registro de decisión (ADR): las reglas que fija, el motivo de cada una y las alternativas descartadas, para que una sesión futura no la deshaga. |
| [`/adr-fold`](commands/adr-fold.md) | Comando | Poner al día los registros de decisión: encuentra los que se pisan, los que el código contradice y los que hablan de archivos que ya no existen, y aplica solo los arreglos que aprobéis. |

## Instalación

Hay dos maneras. La primera es la más simple y no depende de nada más.

### 1. Copiar los archivos a vuestro repositorio

```bash
git clone https://github.com/Vicrru-Git/claude-skills
```

Los comandos siguientes se ejecutan desde la raíz de vuestro repositorio, con la ruta al clon que corresponda. Para la skill `eval-flujo`:

```bash
mkdir -p .claude/skills && cp -r claude-skills/skills/eval-flujo .claude/skills/
```

Para el flujo `/issue`, que son tres archivos (el comando y sus dos agentes):

```bash
mkdir -p .claude/commands .claude/agents && cp claude-skills/commands/issue.md .claude/commands/ && cp claude-skills/agents/issue-*.md .claude/agents/
```

Para el comando `/grill`, que es un solo archivo:

```bash
mkdir -p .claude/commands && cp claude-skills/commands/grill.md .claude/commands/
```

Para `/adr` y `/adr-fold`, que son dos archivos y se usan juntos:

```bash
mkdir -p .claude/commands && cp claude-skills/commands/adr.md claude-skills/commands/adr-fold.md .claude/commands/
```

Después, en una sesión nueva de Claude Code: `/eval-flujo`, `/issue 123`, `/grill` seguido del plan, `/adr` seguido de la decisión, o `/adr-fold`.

Para tenerlas en todos vuestros repositorios, copiadlas a `~/.claude/` en lugar de a `.claude/`.

### 2. Instalarlo como plugin

Dentro de Claude Code:

```
/plugin marketplace add Vicrru-Git/claude-skills
```

```
/plugin install vicrru-skills@vicrru
```

Instalado así, los nombres llevan el prefijo del plugin: `/vicrru-skills:eval-flujo`, `/vicrru-skills:issue 123`, `/vicrru-skills:grill`, `/vicrru-skills:adr` y `/vicrru-skills:adr-fold`.

## eval-flujo en un minuto

Un eval (evaluación) es un examen: la misma tarea pasa por dos o tres formas de trabajar, varias veces, y todas las ejecuciones se corrigen con las mismas preguntas de sí o no. La skill os guía por cuatro pasos y explica cada uno al empezarlo:

1. **Plan:** Claude mira primero qué skills, agentes y comandos tenéis, y después os pregunta, una decisión cada vez y con su recomendación, qué queréis poner a examen y contra qué. De ahí salen la pregunta, las formas, la tarea, las comprobaciones y la regla de decisión, escrita antes de ejecutar. Si ya habéis usado esa pieza, Claude lee también vuestras sesiones guardadas y os enseña, agrupadas, las veces en que tuvisteis que corregirle: cada grupo que elijáis pasa a ser una comprobación. Claude propone y vosotros decidís.
2. **Ejecuciones:** dos por forma. Claude lanza cada una en un subagente con su propio *worktree*, que es una segunda copia de trabajo del repositorio en otra carpeta y en otra rama, para que ninguna vea los cambios de otra.
3. **Corrección:** cada comprobación con sí o no y su prueba al lado, una frase por ejecución con lo primero que salió mal, y la regla aplicada tal como se escribió.
4. **Informe:** una página HTML con el veredicto, una barra de comprobaciones pasadas por forma, la tabla con una fila por ejecución y los fallos agrupados.

Deja dos archivos en `docs/evals/<nombre>/`: `plan.md` e `informe.html`, que se abre en el navegador y no necesita red. Trae dos scripts, que solo leen archivos de vuestro ordenador y no envían nada a ningún sitio:

- `scripts/leer_sesion.py` lee el archivo de una sesión de Claude Code y lista, para ella y para cada subagente, qué skills se cargaron y cuántos tokens y minutos gastó.
- `scripts/leer_correcciones.py` lee todas las sesiones guardadas de un repositorio y lista cada momento en que la persona interrumpió a Claude, rechazó una herramienta o escribió después de una respuesta, junto a lo que Claude acababa de hacer. No decide cuáles de esos momentos son correcciones: eso lo hace Claude al leer la lista, y lo confirmáis vosotros.

Necesita un repositorio git con al menos un commit, porque un worktree solo contiene lo que está en un commit. Si lo que comparáis es un flujo que lanza sus propios agentes, o queréis saber si Claude carga una pieza por sí solo, la skill os prepara las ejecuciones para hacerlas a mano en sesiones nuevas.

En [`ejemplos/ejemplos.md`](skills/eval-flujo/ejemplos/ejemplos.md) hay un eval real resumido y cinco comparaciones típicas.

## /issue en un minuto

Escribís `/issue 123` y la sesión hace de coordinadora: lee el ticket, lanza a los dos agentes, lleva los resultados de uno a otro y deja un comentario en el ticket después de cada paso. No escribe código ella misma y nunca hace el merge.

```mermaid
flowchart TD
    T["Ticket con criterios de aceptación"] --> D["issue-developer: rama propia, tests, comprobaciones, push"]
    D -->|"le falta una decisión"| H["Etiqueta needs-human: el flujo para y pregunta en el ticket"]
    D -->|"rama subida"| R["issue-reviewer: revisa el diff contra el ticket, en frío"]
    R -->|"aprobado"| P["Pull request abierto"]
    R -->|"pide cambios, vuelta 1"| D
    R -->|"pide cambios, vuelta 2"| H
    P --> M["Una persona revisa y hace el merge"]
```

Las tres piezas:

- **El comando [`/issue`](commands/issue.md)** coordina. Es el único que habla con el gestor de tickets: los agentes reciben el texto del ticket y devuelven un bloque de texto.
- **El agente [`issue-developer`](agents/issue-developer.md)** trabaja en un *worktree* propio, que es una segunda copia de trabajo del repositorio en otra carpeta y en otra rama, para no tocar lo que tengáis abierto. Lee primero las reglas del proyecto (`CLAUDE.md` y los documentos a los que apunta), escribe un test por cada criterio de aceptación, pasa las comprobaciones del proyecto y sube la rama. Si le falta una decisión de negocio, no la inventa: devuelve la pregunta.
- **El agente [`issue-reviewer`](agents/issue-reviewer.md)** hace una revisión **en frío**: solo ve el ticket y el diff, nunca el resumen ni el razonamiento del developer. Así juzga el código que hay y no la intención con la que se escribió. Solo lee: no tiene herramientas para editar. Devuelve `approved` o `changes`, con cada hallazgo en su archivo y su línea, y distingue los que bloquean de los menores.

Como mucho hay dos vueltas. Si el reviewer sigue pidiendo cambios en la segunda, el flujo no abre pull request: pone la etiqueta `needs-human` en el ticket y explica qué queda pendiente.

### Qué necesita

- Un repositorio git con un remoto `origin`. Para abrir el pull request usa `gh`, la herramienta de línea de comandos de GitHub, con la sesión iniciada.
- El ticket, en GitHub Issues (`/issue 123`) o en otro gestor que tengáis conectado a Claude Code con un servidor MCP, como Linear, Jira o YouTrack (`/issue ABC-123`).
- Que el ticket tenga **criterios de aceptación**: lo que tiene que ser cierto cuando el trabajo esté hecho. El developer escribe un test por cada uno y el reviewer comprueba uno por uno que se cumplen. Sin criterios, el flujo para antes de empezar y os los pide.
- Que vuestro `CLAUDE.md` diga dos cosas: el comando que tiene que pasar antes de subir código (por ejemplo `npm run check`) y la rama a la que van los pull requests, si no es la rama por defecto. Si no lo dice, el comando lo busca en los scripts del proyecto y, si no lo encuentra, os lo pregunta.

### Los límites, también en los permisos

Las instrucciones dicen que el flujo nunca hace merge y nunca se salta las comprobaciones. Una instrucción es texto que el modelo lee y casi siempre sigue; una regla de permisos la aplica Claude Code y el modelo no puede saltársela. Para que esos dos límites no dependan del modelo, añadid esto al `.claude/settings.json` de vuestro repositorio:

```json
{
  "permissions": {
    "deny": [
      "Bash(gh pr merge:*)",
      "Bash(gh api*/merge*)",
      "Bash(git push*--no-verify*)",
      "PowerShell(gh pr merge:*)",
      "PowerShell(gh api*/merge*)",
      "PowerShell(git push*--no-verify*)"
    ]
  }
}
```

### Adaptarlo a vuestro proyecto

Los tres archivos son texto: abridlos y cambiadlos. Lo que más suele cambiar de un equipo a otro:

- **La lista de seguridad del reviewer.** La que trae es general (quién llama, reglas de acceso a datos, secretos, inyección). Añadid las reglas propias de vuestra arquitectura con el nombre del documento que las fija.
- **El modelo de cada agente.** Sin indicarlo, cada agente usa el modelo de la sesión. Para fijarlo, añadid una línea `model:` a la cabecera del archivo del agente.
- **El idioma.** Los agentes escriben los comentarios y el pull request en el idioma del ticket. Las palabras clave de los bloques (`STATUS`, `VERDICT`, `FINDINGS`) van en inglés porque el comando las busca tal cual.

Antes de adoptarlo, comprobad que os mejora el resultado: `eval-flujo` sirve justo para comparar este flujo con una sesión normal a la que se le pega el mismo ticket.

## /grill en un minuto

Escribís `/grill` seguido de un plan, o `/grill` a secas cuando ya habéis hablado del plan en la sesión, y Claude lo cuestiona antes de que nadie escriba código. Mientras pregunta no cambia ningún archivo.

- **Lee antes de preguntar.** Empieza por vuestro `CLAUDE.md`, los registros de decisiones del proyecto y el código que el plan toca. Lo que el repositorio ya responde no os lo pregunta: lo afirma y cita el archivo y la línea.
- **Hace una pregunta por turno.** Abre con una línea que nombra las decisiones que ve, en el orden en que las va a tratar. Cada pregunta trae primero la respuesta que Claude recomienda, con su motivo, y después las alternativas.
- **Afina las palabras vagas.** Si decís «miembro» y en el código hay `Subscriber` y `Guest`, os dice cuál de los dos entiende y podéis corregirlo.
- **Contrasta lo que decís con el código.** Si afirmáis que algo ya funciona de una manera y el código hace otra, os lo señala y pregunta cuál de las dos vale.
- **Discute lo que se aparta del proyecto.** Un plan que va contra una decisión registrada, o una dependencia nueva para algo que ya resuelve otra, se discute antes que el resto.

Termina cuando ninguna decisión abierta cambiaría lo que se va a construir, o cuando le decís que ya basta. Entonces cierra con tres listas: lo decidido, lo que sigue abierto y los puntos en los que el plan se aparta del código a propósito. Después os dice si alguna decisión merece un registro, si el plan ya se puede construir y si queréis guardar las listas en un archivo para otro día. El registro y el archivo solo los escribe cuando se lo pedís.

### Qué necesita

- Claude Code y un repositorio con código que leer. No depende de ningún otro comando, agente ni herramienta.
- Si vuestro proyecto guarda registros de decisiones (ADR), `/grill` los busca en la carpeta que nombre vuestro `CLAUDE.md`. Si no nombra ninguna, mira en `docs/adr/`, `docs/decisions/`, `doc/adr/` y `adr/`. Si no hay ninguna y una decisión merece un registro, os pregunta dónde guardáis las decisiones.
- En una sesión normal pregunta con el cuadro de opciones de Claude Code. Donde ese cuadro no existe, como en una ejecución con `claude -p`, escribe la pregunta al final de la respuesta, con las opciones marcadas con letras.

### Un ejemplo

Un servicio de reservas tiene un registro de decisiones que dice que los correos se envían dentro de la petición, sin cola de trabajos. Alguien escribe:

```
/grill Quiero que los miembros puedan cancelar una sola plaza de una reserva de grupo, y mandar los avisos de cancelación con una cola de trabajos usando BullMQ.
```

Claude lee el repositorio y contesta esto, aquí resumido:

> **Decisiones, en orden:** 1) cola BullMQ frente al envío síncrono actual · 2) quién puede liberar una plaza · 3) qué pasa con la plaza del dueño · …
>
> Empiezo por la cola, porque el plan va contra un registro de decisión: `docs/decisions/0001-reminders-in-request.md:5-6` descarta una cola de trabajos para menos de 200 correos al día.
>
> Tomo «miembro» como `Subscriber` (`src/members.js:4`), ya que un `Guest` no puede iniciar sesión, salvo que digas otra cosa.
>
> **Pregunta 1: ¿cómo se envían los avisos de cancelación de plaza?**
>
> - **A) (Recomendada)** Con el envío síncrono que ya existe. No añade dependencias y respeta el registro 0001.
> - **B)** Con BullMQ. Cuesta Redis, un proceso más y un registro nuevo que sustituya al 0001.
> - **C)** Con una cola en memoria. Los avisos pendientes se pierden si el proceso se reinicia.

Si en la respuesta afirmáis algo que el código no hace, por ejemplo que hoy cualquier ocupante puede cancelar la reserva entera, el turno siguiente lo señala con su archivo y su línea antes de seguir con la pregunta 2.

`/grill` parte de ideas de las skills `grill-me` y `domain-modeling` de [Matt Pocock](https://github.com/mattpocock/skills), publicadas con licencia MIT. El texto está reescrito y no depende de ninguna otra pieza.

## /adr y /adr-fold en un minuto

Un **registro de decisión** (ADR, de *architecture decision record*) es un archivo corto que guarda una decisión del proyecto y su motivo. Estos dos comandos los escriben para quien los va a leer después: una sesión nueva de Claude, que empieza sin saber nada. Sin el registro, esa sesión «arregla» el código que estaba así a propósito, o vuelve a proponer lo que ya se descartó.

- **[`/adr`](commands/adr.md)** guarda la decisión que acabáis de tomar en la sesión. Antes comprueba que merece un registro: que cueste deshacerla, que sorprenda a quien solo lea el código y que hubiera una alternativa real. Si no lo merece, os dice por qué y no escribe nada. Si la decisión vive en un solo punto del código, pone un comentario en ese punto en lugar de un registro.
- **[`/adr-fold`](commands/adr-fold.md)** repasa todos los registros y busca los que sobran o ya no son verdad: varios sobre el mismo tema, reglas que el código contradice, registros de archivos que ya no existen y citas a registros que no están. Os enseña el plan con la prueba de cada hallazgo y solo aplica lo que aprobéis.

Un registro es una lista de reglas. Cada regla (`Must`) lleva su motivo (`Why`), que tiene que ser un hecho o un incidente y no una palabra como «más limpio». Puede llevar además el cambio tentador que la rompería (`Tempting`), una comprobación de solo lectura que demuestra que se cumple (`Guard`) y la condición con la que dejaría de valer (`Reopen if`). Al final van las alternativas descartadas (`Rejected`), y la cabecera `paths:` dice a qué archivos afecta el registro.

Ninguno de los dos hace commit. Dejan los cambios en vuestra copia de trabajo para que los reviséis con `git status` y `git diff`.

### Qué necesitan

- Un repositorio git. Usan `git` para calcular el número del registro, comprobar los `paths:` y buscar las citas.
- Una carpeta para los registros. La toman de vuestro `CLAUDE.md`. Si no nombra ninguna, miran en `docs/adr/`, `docs/decisions/`, `doc/adr/` y `adr/`. Si no existe ninguna, `/adr` os pregunta dónde crearla.
- Una línea en vuestro `CLAUDE.md` que mande leer los registros antes de cambiar un archivo. Sin ella, una sesión futura no sabe que existen. `/adr` os la propone y la añade si decís que sí.
- Si la carpeta ya tiene registros con otro formato, `/adr` os pregunta cuál de los dos usar, y `/adr-fold` solo convierte los que aprobéis.

### Un ejemplo

En el servicio de reservas de antes, alguien escribe:

```
/adr Los correos se envían siempre dentro de la petición, sin cola de trabajos. Descartamos BullMQ: el servicio corre en un solo proceso sin Redis.
```

`/adr` deja un archivo `docs/adr/0001-email-sent-inside-the-request.md` como este, aquí recortado:

```markdown
---
paths: [src/mailer.js, src/bookings.js]
---
# Email is sent inside the request, with no job queue

Every email leaves through `send()` of `src/mailer.js`, called while the request is handled.

- Must: Add no queue, worker or cron for email, and no dependency on Redis or a job library.
  Why: a queue needs a consumer in another process and a store such as Redis, and the deployment is one process with neither.
  Guard: `git grep -niE "bullmq|redis|cron" -- package.json src` prints nothing.
- Rejected: BullMQ with a worker. It needs Redis and a second process.
```

Más adelante, con varios registros acumulados, `/adr-fold` contesta con un plan como este y espera vuestra respuesta:

> 1. **Los registros 0002, 0003 y 0004 tratan de lo mismo**, las plazas de una reserva. Acción: fusionarlos en el 0002 y corregir las dos citas del código que apuntan al 0003 y al 0004.
> 2. **El registro 0005 habla de `src/cache/**`, que ya no existe.** Acción: eliminarlo, porque el historial de git lo conserva.
>
> ¿Aplico todo, solo una parte o nada?

Los dos encajan con `/grill`: cuando `/grill` termina y os dice que una decisión merece un registro, `/adr` lo escribe. Las tres condiciones que comprueba `/adr` vienen de la misma skill `domain-modeling` de Matt Pocock.

## Autor

Soy Víctor Ruiz Salom y mantengo este repositorio. Si tenéis una duda, encontráis un fallo o queréis contarme cómo os ha ido con alguna pieza, escribidme:

- Correo: [victor.ruiz@bridge-wise.ai](mailto:victor.ruiz@bridge-wise.ai)
- LinkedIn: [linkedin.com/in/victorruizsalom](https://www.linkedin.com/in/victorruizsalom/)
