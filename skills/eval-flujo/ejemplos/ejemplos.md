# Ejemplos para el paso 1

## Un eval real, resumido

**La pregunta:** una skill que audita la configuración de Claude Code de un repositorio, ¿encuentra más problemas que una sesión normal a la que se le pide lo mismo?

- **Forma A:** la sesión con la skill. **Forma B:** una sesión normal, con la misma petición. Lo único que cambia es la skill.
- **La tarea:** auditar un repositorio real. Dos ejecuciones por forma.
- **La comprobación:** el dueño del repositorio marcó cada problema encontrado como «lo arreglaría» o «lo ignoraría», sin saber qué ejecución lo había encontrado. Se contó cuántos de los que arreglaría encontró cada ejecución.
- **La regla, escrita antes:** «Me quedo con la skill solo si encuentra más problemas de los que arreglaría que la sesión normal, gastando como mucho un 50 % más».

| Ejecución | Problemas que arreglaría, encontrados (de 10) | Tokens |
|---|---|---|
| Con skill, 1 | 2 | 139.742 |
| Con skill, 2 | 3 | 125.275 |
| Sin skill, 1 | 8 | 130.177 |
| Sin skill, 2 | 5 | 133.666 |

**Veredicto:** la skill pierde. La peor ejecución sin skill (5) supera a la mejor con skill (3), al mismo coste.

**Por qué, visto en las notas:** la skill traía una lista de tipos de problema, y el modelo buscó solo esos. La sesión normal leyó el repositorio y encontró los problemas propios de ese repositorio. La skill, escrita para ayudar, estaba limitando al modelo.

**Lo que se aprendió:** antes del eval, las respuestas de la skill parecían buenas. Una buena respuesta de una sesión con skill no demuestra que el mérito sea de la skill: hace falta la misma petición sin ella.

## Comparaciones típicas

Las tres primeras caben en subagentes, que es lo que la skill lanza por defecto.

**1. Una skill contra una sesión limpia.**
- Pregunta: «¿La skill que convierte criterios de aceptación en casos de prueba lo hace mejor que pedírselo a Claude sin ella?»
- Comprobaciones posibles: «¿el CSV pasa el script de validación?»; «¿hay al menos un caso por cada criterio?»; «¿dejó sin inventar criterios que el ticket no traía?».
- Si el resultado es igual sin la skill, la skill sobra.

**2. Una skill contra la misma skill con un cambio.**
- Pregunta: «La skill de alta de tareas explica cómo implementar, y solo queremos el problema. Si le añadimos esa instrucción, ¿lo cumple sin perder nada?»
- Comprobaciones posibles: «¿la tarea describe el problema sin decir cómo implementarlo?»; «¿ocupa menos de 15 líneas?»; «¿conserva todos los datos del correo original?».
- La última comprobación vigila que el cambio no estropee lo que ya funcionaba.

**3. Una skill contra un agente que hace lo mismo.**
- Pregunta: «¿El trabajo de backend sale mejor con una skill que Claude lee, o con un agente aparte?»
- Comprobaciones posibles: las de resultado, más «¿solo cambiaron archivos que la tarea pedía?». Aquí importan los tokens y los minutos.

Las dos siguientes van a mano, en sesiones nuevas, porque el flujo lanza sus propios agentes o porque se pregunta si Claude carga una pieza por sí solo.

**4. El flujo entero contra una sesión normal.**
- Pregunta: «¿Nuestro comando que lanza analista, desarrollador y revisor da mejor resultado que pegar el ticket en una sesión normal?»
- Comprobaciones posibles: las dos cosas que tienen que verse en la pantalla; «¿solo cambiaron archivos que el ticket pedía?»; «¿los tests pasan?».

**5. El flujo con una pieza contra el flujo sin ella.**
- Pregunta: «Si quitamos el agente de pruebas, ¿empeora algo?» o «Si reescribimos la descripción de la skill de backend, ¿se carga más veces?»
- Comprobaciones posibles: «¿se lanzó la pieza?» (se mira con `scripts/leer_sesion.py`) y las de resultado. Si el resultado es igual sin la pieza, la pieza sobra.
