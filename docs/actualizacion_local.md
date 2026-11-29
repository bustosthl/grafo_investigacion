# Actualización local y cobertura de las fuentes

## Doble clic

En la raíz del proyecto hay dos accesos propios de esta computadora, ignorados
por Git junto con la carpeta `local/`:

- `ACTUALIZAR_BASES.local.cmd` ejecuta las notebooks de consolidación y grafo en
  ese orden. Reconstruye los datos web y las posiciones, coteja cada nodo y arista,
  ejecuta las pruebas y compila la página localmente.
- `PUBLICAR_GITHUB.local.cmd`: comprueba cuenta bustosthl, rama main y remoto,
  valida los datos, prueba y compila, confirma los cambios de archivos ya
  versionados y hace push sin forzar. GitHub Actions despliega la página.
  Los archivos nuevos deben revisarse y agregarse a Git explícitamente.

La primera vez, ejecutar `local/CONFIGURAR_GITHUB.cmd` e iniciar sesión como
**bustosthl**. La autorización queda en GitHub CLI, no en el repositorio.
Si el remoto avanzó o una verificación falla, la publicación se detiene con un
mensaje. Los resultados públicos son los CSV del grafo, su resumen y los datos del visor.

Si el consolidado CSV está abierto en Excel, cerrarlo antes de actualizar para
que Windows permita reemplazarlo. Cada ventana muestra errores y queda
abierta al terminar. Los procesos se ejecutan en orden y se detienen si fallan.
Los accesos utilizan el Python disponible en esta computadora; para portarlos,
adaptar su intérprete y preparar Python 3.12 con `requirements-grafos.txt`,
Node 24 y las dependencias de `web`. El proceso portable también se ejecuta con
`python scripts/actualizar_bases.py`.

## Agregar y revisar fuentes

1. Guardar el archivo original en `bases/raw/`. Agregar una fila a `raw/index.csv`
   con su `id_fuente`, nombre, descripción, fecha de incorporación, URL, fecha de la
   fuente y tipo de fecha. Completar `tipo_proyecto`, `institucion` y `anio_base`.
   Registrar en `observaciones` el origen del archivo, incluido el scraping cuando corresponda.
   Usar el estado `catalogada` mientras sólo se conserve el original.
2. Preparar manualmente el CSV homologado en `bases/clean/` cuando se apruebe la fuente.
   Mantener el nombre base del original y las once columnas del [contrato](modelo_datos.md).
   Guardar como CSV UTF-8, con coma como separador. Tratar los códigos como texto
   al abrirlos o exportarlos en Excel para conservar los ceros iniciales.
3. Registrar el CSV en `clean/index.csv` con el mismo `id_fuente`. Anotar qué se
   corrigió o descartó, con recuentos y referencias cuando estén disponibles.
   Marcar la fuente como `incorporada` en ambos índices.
4. Ejecutar el actualizador. `consolidar_bases.ipynb` une las fuentes limpias,
   conserva su `id_fuente` y verifica duplicados. `armar_grafo.ipynb` lee el
   consolidado y genera los resultados en `bases/generadas/grafo/`.

`bases/generadas/base_consolidada.csv` se reconstruye a partir de `clean/` cada vez
que se actualizan las bases. Las correcciones permanentes se hacen en el CSV
de la fuente y se anotan en su índice. Para reproducir una versión anterior,
conservar una copia del conjunto de CSV e índices de esa versión.

`bases/generadas/grafo/ultima_ejecucion.json` guarda los parámetros y recuentos
de la corrida más reciente, las huellas SHA-256 de sus archivos y el resumen de
las validaciones. `grafo/auditoria/` conserva el detalle local por ejecución de
participaciones, roles, registros excluidos y control de duplicados.
La auditoría de la consolidación se actualiza en
`bases/generadas/auditoria_consolidacion/duplicados.csv`.

## Qué significa fuente_completa

La columna `fuente_completa` describe qué integrantes enumera la fuente:

- `completa` identifica una nómina de integrantes. Algunas nóminas incluyen el rol.
- `sólo dirección y codirección` identifica listados limitados a esos roles y
  fichas con dirección solamente.
- `parcial` identifica otros subconjuntos de integrantes. El índice documenta
  qué informa cada fuente.

“Completa” describe el alcance publicado por la fuente. Los CSV conservan las
personas efectivamente observadas en cada corte. `fuente_completa` forma parte
de la comparación de registros, al igual que el año y `id_fuente`.

En la extracción histórica de los dos Excel, se separaron las codirecciones
por punto y coma y se conservaron las comas apellido/nombre. En las filas que
provienen de Excel, `Página PDF` vale 0 y `Fila en página` indica la fila real
del archivo original, incluida su cabecera.

El filtro de cobertura selecciona observaciones persona/proyecto/rol de esa
fuente. Si una persona sólo figura como integrante en una fuente completa,
no aparece por ese motivo al seleccionar sólo dirección y codirección. La red
filtrada recalcula conexiones; el prestigio y los mínimos siguen siendo globales.
Las fuentes parciales producen equipos y colaboraciones incompletos: la ausencia
de una persona no demuestra que haya abandonado un proyecto.

El JSON web versión 3 conserva tipo y coberturas por proyecto, y añade a cada
miembro observaciones `[año, cobertura, índice de rol]`. Esto permite combinar
cobertura y rol sobre la misma observación, sin cruzar roles de distintas fuentes.

## Migración del Excel anterior

El consolidado anterior tenía 46.919 filas de los cortes 2021, 2022, 2023, 2024 y
2026. Sus filas se separaron en cinco CSV según su fuente, conservando los
valores y las referencias originales. El Excel anterior, sus respaldos y el
catálogo histórico `fuentes-ubacyt.json` se conservan en
`local/respaldos/estructura_anterior_20261128/`.
