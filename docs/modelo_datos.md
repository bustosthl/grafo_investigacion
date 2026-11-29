# Contrato para integrar financiamientos

Cada fila registra la participación de una persona en un proyecto según una
fuente. Los CSV de `bases/clean/` usan las siguientes once columnas, en este orden.
La notebook de consolidación agrega `id_fuente` como duodécima columna.

| Columna | Criterio |
| --- | --- |
| Año del listado | Año entero del corte o fuente. Para un período histórico, usar el año de inicio y conservar el período en `Convocatoria`. |
| Código proyecto | Texto completo; conservar ceros iniciales. |
| Convocatoria | Denominación original, si está informada. |
| Integrante | Nombre completo de la persona. |
| Rol integrante | Rol informado por la fuente; no inventar un rol faltante. |
| Título del proyecto | Título original. |
| Unidad académica | Denominación informada, con equivalencias revisadas para el visor. |
| Página PDF | Número de página en el original. Usar `0` si no corresponde. |
| Fila en página | Fila de origen en la página o en el Excel original. Usar `0` si no se conoce. |
| Tipo de proyecto | Código explícito del financiamiento: `UBACYT`, `PIP`, `PICT`, `PRII`, etc. |
| fuente_completa | `completa` si la fuente enumera integrantes, o `sólo dirección y codirección` si lista esos roles. |

La clave de un proyecto es **`(tipo de proyecto, código)`**. El mismo código en
PIP y UBACyT corresponde a dos proyectos. La identidad de las personas se comparte
entre financiamientos, con el mismo criterio de nombres y alias revisados.

En intercambios procesados, la columna equivalente se denomina `tipo_proyecto`.
La auditoría de participaciones de la notebook ya utiliza ese nombre. Los otros
campos deben adaptarse al contrato de los CSV antes de incorporarlos.

## Procedencia y limpieza

`bases/raw/index.csv` registra `id_fuente`, `archivo`, `descripcion`,
`fecha_incorporacion`, `url`, `tipo_fecha`, `fecha_fuente`, `estado` y `sha256`.
`id_fuente` coincide con el nombre del original sin extensión. `tipo_fecha`
indica qué representa la fecha de la fuente, como corte de un listado,
inicio de programación u otorgamiento. `estado` indica si la fuente está
`catalogada` o `incorporada`. El catálogo inicial también registra
`url_extraccion`, `nivel` y `cobertura`. `url_extraccion` conserva la dirección
de descarga, que puede ser una copia archivada de la URL original. `sha256`
corresponde al archivo indicado en ese índice. Si se registra la huella del
original, la consolidación la verifica al incorporar la fuente.

`bases/clean/index.csv` usa las mismas columnas y agrega `observaciones`,
`filas_entrada`, `filas_salida` y `filas_descartadas`. Para cada fuente
incorporada, registrar el CSV con el mismo `id_fuente` y nombre base que
el original. Las observaciones documentan cambios de formato, homologaciones,
correcciones y descartes. Los recuentos deben referirse a las unidades indicadas
en las observaciones, especialmente si cada fila del original produce varias
participaciones en el CSV. Si se informa `filas_salida`, debe coincidir con
la cantidad de filas del CSV.

`notebooks/consolidar_bases.ipynb` valida los índices y los CSV homologados.
Escribe `bases/generadas/base_consolidada.csv` e identifica el original con
`id_fuente`. Conserva la primera aparición de las filas que coinciden en toda
la información salvo página y fila de origen, dentro de la misma fuente. La
auditoría `bases/generadas/auditoria_consolidacion/duplicados.csv` registra cada
copia descartada junto con las referencias de la fila conservada. Las filas de
`clean/` se preservan. `fuente_completa` describe cobertura
y puede tener el mismo valor para muchas fuentes. La pareja `id_fuente` y las
referencias de página y fila permiten volver al registro original.

## Incorporación de nuevos tipos

1. Informar el tipo en cada fila. No inferir PIP, PICT o PRII por la forma del código.
2. Guardar el original en `bases/raw/` y preparar su CSV en `bases/clean/`.
3. Definir los multiplicadores de **nodos** y **conexiones** para ese tipo en
   `PESOS_TIPO_PROYECTO` y agregarlo a `TIPOS_INCLUIDOS` en la notebook.
4. Revisar los roles nuevos: deben tener puntaje explícito antes de procesar.
5. Registrar la fuente en los índices y marcarla como `incorporada`.
6. Ejecutar las notebooks de consolidación y grafo, seguidas del generador web,
   el validador y las pruebas. El actualizador local reúne estos pasos.

Por ahora solo UBACyT está incluido y sus multiplicadores son 1 para nodos y 1
para conexiones. **No se asignan ponderaciones automáticas a PIP, PICT o PRII.**
Un tipo incluido sin ponderación detiene el proceso. Los tipos que aún no se
incluyen permanecen en la base y en la auditoría de exclusiones.

## Base histórica

La migración inicial separó las 46.919 participaciones del Excel por fuente y
mantuvo las once columnas existentes. Se incorporaron luego el Excel de junio
de 2021, la cartelera de Sociología de 2024 y las fichas de PDTS de la programación
2014–2017. El grafo se calcula con UBACyT. Los registros de PDE, PIUBAS, PDTS y
PRI-FSOC figuran en el consolidado y en la auditoría de exclusiones.
El Excel anterior y sus respaldos se
conservan en `local/respaldos/estructura_anterior_20261128/`.

## Esquema web 2

Cada registro de `projects` agrega al final su tipo explícito:
`[código, títulos, unidades, miembros, años, unidades originales, tipo]`.
`types` contiene los tipos presentes y `meta.projectTypeWeights` guarda sus
multiplicadores de nodos y conexiones. No se fusionan grupos por código solo.

Los filtros de tipo, unidad y rol aceptan cualquiera de las opciones marcadas
en un mismo campo y exigen que se cumplan todos los campos activos. Los mínimos
de actividad se calculan sobre toda la base del visor.

## Cobertura y esquema web 3

El JSON incluye las coberturas en `project[7]` y las observaciones de cada
integrante, `[año, cobertura, rol]`, en `member[3]`. Los filtros de cobertura y
rol se aplican a la misma observación. Los recuentos y rangos se calculan al
cargar el visor. [Detalles del flujo local](actualizacion_local.md).
