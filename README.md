# claude-skills

Skills para Claude Code. Una skill es una carpeta con un archivo `SKILL.md` que le explica a Claude cómo hacer un tipo de tarea; Claude la carga cuando la tarea lo pide, o cuando la persona la invoca con `/nombre`.

## Skills

| Skill | Para qué sirve |
|---|---|
| [`eval-flujo`](skills/eval-flujo/SKILL.md) | Comparar dos formas de hacer la misma tarea con Claude Code (por ejemplo, un flujo de agentes contra una sesión normal) y decidir con datos cuál os quedáis. |

## Instalación

Hay dos maneras. La primera es la más simple y no depende de nada más.

### 1. Copiar la carpeta a vuestro repositorio

```bash
git clone https://github.com/Vicrru-Git/claude-skills
```

```bash
mkdir -p .claude/skills && cp -r claude-skills/skills/eval-flujo .claude/skills/
```

El segundo comando se ejecuta desde la raíz de vuestro repositorio, con la ruta al clon que corresponda. Después, en una sesión nueva de Claude Code: `/eval-flujo`.

Para tenerla en todos vuestros repositorios, copiadla a `~/.claude/skills/` en lugar de a `.claude/skills/`.

### 2. Instalarla como plugin

Dentro de Claude Code:

```
/plugin marketplace add Vicrru-Git/claude-skills
```

```
/plugin install vicrru-skills@vicrru
```

Instalada así, la skill se invoca con `/vicrru-skills:eval-flujo`.

## eval-flujo en un minuto

Un eval (evaluación) es pasar la misma tarea por dos formas de trabajar, varias veces, y medir todas las ejecuciones con las mismas preguntas de sí o no. La skill os guía por cinco pasos:

1. **Plan:** la pregunta, las dos formas, la tarea, las comprobaciones y la regla de decisión, escrita antes de ejecutar.
2. **Ejecuciones:** dos por forma, cada una en una sesión nueva y en una rama nueva desde el mismo commit.
3. **Notas:** una frase por ejecución con lo primero que salió mal.
4. **Grupos:** las notas agrupadas y contadas; el grupo mayor da una comprobación nueva.
5. **Tabla y veredicto:** una fila por ejecución, y la regla aplicada tal como se escribió.

Deja tres documentos en `docs/evals/<nombre>/`: `plan.md`, `notas.md` y `resultados.md`. Trae un script, `scripts/leer_sesion.py`, que lee el archivo de una sesión de Claude Code y lista qué skills y subagentes se lanzaron y cuántos tokens gastó.

En [`ejemplos/ejemplos.md`](skills/eval-flujo/ejemplos/ejemplos.md) hay un eval real resumido y tres comparaciones típicas.
