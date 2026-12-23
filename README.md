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

Después, en una sesión nueva de Claude Code: `/eval-flujo` o `/issue 123`.

Para tenerlas en todos vuestros repositorios, copiadlas a `~/.claude/` en lugar de a `.claude/`.

### 2. Instalarlo como plugin

Dentro de Claude Code:

```
/plugin marketplace add Vicrru-Git/claude-skills
```

```
/plugin install vicrru-skills@vicrru
```

Instalado así, los nombres llevan el prefijo del plugin: `/vicrru-skills:eval-flujo` y `/vicrru-skills:issue 123`.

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
