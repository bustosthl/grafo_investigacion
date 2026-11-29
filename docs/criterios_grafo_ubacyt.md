# Criterios del grafo de proyectos de investigación

## Base y duplicados

La entrada es `bases/generadas/base_consolidada.csv`, que reúne los CSV de
`bases/clean/` y agrega `id_fuente`. La consolidación descarta las copias que
coinciden exactamente en fuente, año del listado, código
de proyecto, convocatoria, integrante, rol, título, unidad académica,
`Tipo de proyecto` y `fuente_completa`. La comparación omite `Página PDF` y
`Fila en página`.

Se conserva la primera aparición con sus referencias originales. La comparación
usa espacios, mayúsculas y saltos de línea tal como aparecen en la base.
`auditoria_consolidacion/duplicados.csv` guarda las copias y las referencias
conservadas. Los registros de distintas fuentes o años conservan su procedencia.
La notebook del grafo vuelve a comprobar la misma clave y lee el consolidado
sin modificarlo.

El grafo incluye las participaciones de los programas presentes. Las fichas de
proyectos con integrante vacío se conservan en el consolidado y se registran en
`filas_sin_integrante.csv` en la auditoría del grafo.

## Personas y proyectos

- Cada nodo representa un nombre completo normalizado: Unicode NFC, mayúsculas
  y espacios consecutivos o saltos de línea reducidos a un espacio.
- Se conservan tildes y puntuación. No se aplican coincidencias aproximadas.
  Por ejemplo, un nombre con y sin tilde puede seguir representado por dos nodos.
- Los nombres no contienen un identificador personal oficial. Los homónimos
  y las variantes de escritura requieren revisión. `ALIAS_PERSONAS` permite
  registrar equivalencias revisadas manualmente.
- `Id` se deriva del nombre normalizado mediante SHA-256. Es estable entre
  ejecuciones y se comprueba que no haya colisiones.
- Un grupo es un proyecto identificado por `(tipo de proyecto, código)`.
  Su aparición en varios años no crea grupos nuevos.
- El grafo es acumulado: reúne a todas las personas observadas en un proyecto
  en los años seleccionados. No exige que dos integrantes estén registrados
  en el mismo corte anual. No representa una prueba de colaboración simultánea.
- `ANIOS_INCLUIDOS = None` utiliza todos los años disponibles. Puede indicarse
  una lista explícita de años para restringir el grafo, sin borrar otros años
  de la base.

## Prestigio de los nodos

Puntajes definidos por el usuario:

| Rol | Puntos |
| --- | ---: |
| Estudiante de grado | 1 |
| Estudiante | 1 |
| Investigador en formación | 2 |
| Investigador tesista | 2 |
| Investigador de apoyo | 2 |
| Investigador asesor | 3 |
| Investigador formado | 3 |
| Codirector | 5 |
| Director | 6 |
| Sin rol informado | 1 |

Se equiparan las variantes de género y escritura de los roles, como
`INVESTIGADOR/A FORMADO/A`, `CO-DIRECTOR` y `CODIRECTOR`. La variante tipográfica
de origen `DIRECTOR/A/A` se interpreta como director. Las tildes se omiten solo
para comparar los nombres de los roles, no los de las personas.

Cada persona-proyecto aporta una sola vez. Si el mismo vínculo tiene varios
roles o cambia de rol entre años, se utiliza el **mayor puntaje observado**.
Todos los roles y años observados quedan en la tabla de participaciones de la
auditoría. No se suman varios roles del mismo proyecto ni se multiplica por
la cantidad de años. Las celdas vacías de la base siguen vacías; su participación
aporta 1 punto cuando no hay un rol de mayor puntaje para esa persona-proyecto.

`prestigio(persona) = suma por proyecto distinto de
máximo puntaje de rol observado × multiplicador de nodos del tipo de proyecto`.

Los roles adicionales incorporados tienen 1 punto provisional. Sus etiquetas
y sus puntajes están en la notebook y en el filtro del visor. La notebook
se detiene y muestra los roles nuevos que requieran un puntaje.

## Conexiones y peso

El grafo es **no dirigido**, sin autoenlaces. Cada par de personas aparece una
sola vez en el CSV. Hay una conexión cuando comparten al menos un proyecto.

`peso(persona A, persona B) = suma de los multiplicadores de conexiones de los
proyectos distintos que comparten`.

Con la configuración actual, cada proyecto compartido suma **1**.
Compartir el mismo proyecto en dos o tres años sigue sumando 1. La cantidad de
roles o de filas de una persona dentro del proyecto tampoco aumenta ese peso.
El atributo `peso` pertenece a la conexión. Se conservan también los nodos
aislados, aunque no aparezcan en el archivo de conexiones.

## Otros tipos de proyecto

En `PESOS_TIPO_PROYECTO`, los tipos de esta edición tienen multiplicadores
`nodos = 1` y `conexiones = 1`. Esta ponderación puede ajustarse por tipo.

Para incorporar otros tipos:

1. Informar `Tipo de proyecto` explícitamente en cada fila (`PIP`, `PICT`, `PRII`, etc.).
2. Definir explícitamente sus multiplicadores de nodos y conexiones.
3. Usar `TIPOS_INCLUIDOS = None` para procesar los tipos presentes, o agregar el
   tipo a una selección explícita.
4. Asignar puntaje a los roles nuevos que la notebook señale.

El valor explícito de `Tipo de proyecto` identifica el financiamiento. La
identidad compuesta impide mezclar dos financiamientos que usen el mismo código.
Un tipo incluido sin multiplicadores genera un error visible. Si cambia la
estructura de los CSV, hay que actualizar el contrato de columnas y la clave
de duplicados. [Modelo de datos](modelo_datos.md).

## Archivos y reproducción

- `notebooks/consolidar_bases.ipynb` reúne los CSV incorporados.
- `notebooks/armar_grafo.ipynb` genera y verifica los resultados del grafo.
- `bases/generadas/grafo/nodos.csv` contiene `Id`, `Label` y `prestigio`.
- `bases/generadas/grafo/conexiones.csv` contiene `Source`, `Target`, `Type` y
  `peso`. `Type` vale `Undirected`.
- `bases/generadas/grafo/auditoria/<ejecución>/` guarda las filas descartadas
  del cálculo, las participaciones y su contribución, los roles detectados,
  los registros excluidos, las huellas de los archivos y las validaciones.
- `bases/generadas/grafo/ultima_ejecucion.json` guarda los parámetros, recuentos
  y huellas de los archivos de la corrida más reciente.

Los CSV usan coma como separador y UTF-8 con BOM. Las comas incluidas en los
nombres se conservan entre comillas de CSV. Para que una aplicación utilice
el peso de las conexiones, seleccionar la columna `peso` como atributo de peso.

Instalar `requirements-grafos.txt` en el entorno Python elegido y seleccionar
ese entorno en Jupyter o en el editor de notebooks. Ejecutar primero la
consolidación y luego la notebook del grafo. El actualizador local corre las
notebooks en ese orden. [Pasos de actualización](actualizacion_local.md).

Antes de exportar se comprueban la deduplicación idempotente, la unicidad de
las participaciones y los nodos, la ausencia de autoenlaces, la coherencia de
los identificadores y el peso de **cada conexión** mediante la intersección
de los proyectos de sus extremos. Se verifica que duplicar un corte anual no
infle el grafo y se ejecutan casos pequeños con resultados conocidos. Después
de exportar se releen los CSV de nodos y conexiones para verificar los datos guardados.

## Cobertura de las fuentes

Ver [actualización local y cobertura](actualizacion_local.md). La columna `fuente_completa` distingue nóminas completas y fuentes con dirección/codirección. El grafo acumula solamente personas observadas, sin imputar equipos de años anteriores.
