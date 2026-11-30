# Tramas de investigación · UBA

Visor de personas y colaboraciones construido a partir de los listados de proyectos
vigentes de la Universidad de Buenos Aires de **2021, 2022, 2023, 2024 y 2026**.

Destino de publicación: **https://bustosthl.github.io/grafo_investigacion/**.

La base actual contiene **16.959 personas, 119.769 conexiones y 3.225 proyectos**.
Las conexiones son no dirigidas. Cada proyecto distinto compartido aporta un punto
al peso de la conexión. El prestigio suma los puntajes de los roles por proyecto
distinto; los criterios y las limitaciones están en
[docs/criterios_grafo_ubacyt.md](docs/criterios_grafo_ubacyt.md).

## Visor

- Tamaño y color de cada nodo según su prestigio acumulado. Nombre completo como etiqueta.
- Grosor de las aristas según su peso; color para pesos 1, 2 y 3 o más.
- Distribuciones por colaboraciones (comunidades Louvain y ForceAtlas2 ponderado) y por centralidad de grado global.
- Filtros de selección múltiple por tipo de proyecto, cobertura, radicación y
  rol. Campos de integrante, código y título. OR dentro de cada desplegable, AND entre campos.
- Mínimos de conexiones y proyectos por persona, con cualquier entero del rango
  completo de la base (actualmente 0–75 colaboradores y 0–6 proyectos). Se aplican
  ambos mínimos sobre los totales acumulados; cero no restringe.
- Detalle de las personas, sus roles y proyectos; detalle de las conexiones al tocarlas.
- Diseño adaptable al celular. Los filtros se abren con el botón “Filtros”.

JavaScript, [Sigma.js](https://www.sigmajs.org/) y
[Graphology](https://graphology.github.io/) dibujan la red con WebGL 2.
Python prepara y verifica los datos. [Vite](https://vite.dev/) compila un sitio
estático: no requiere servidor de Python ni base de datos en producción.
Las posiciones se calculan antes de publicar y los filtros se procesan en un Web Worker.

## Ejecutar localmente

Requisitos: Python 3.12, Node 24 y pnpm 11.25.0.

```sh
python -m pip install openpyxl==3.1.5
npm install --global pnpm@11.25.0
cd web
pnpm install --frozen-lockfile --ignore-scripts
pnpm dev
```

Abrir la URL que imprime Vite, que termina en `/grafo_investigacion/`.
El visor puede abrirse con los datos y las posiciones incluidas en el repositorio.
La publicación utiliza el JSON del visor y los resultados del grafo.

## Actualizar las bases

1. Guardar el archivo original en `bases/raw/` y registrarlo en su `index.csv`.
2. Para incorporar la fuente, preparar y revisar manualmente un CSV en `bases/clean/`
   con el mismo nombre base que el original. Registrar la limpieza en
   `bases/clean/index.csv` y marcar la fuente como `incorporada` en `raw/index.csv`.
3. Instalar `requirements-grafos.txt` y ejecutar desde la raíz del proyecto:

```sh
python -m pip install -r requirements-grafos.txt
python scripts/actualizar_bases.py
```

El actualizador ejecuta [consolidar_bases.ipynb](notebooks/consolidar_bases.ipynb),
que une los CSV de `clean/` con una columna `id_fuente` y audita las copias exactas
dentro de cada fuente. Después ejecuta [armar_grafo.ipynb](notebooks/armar_grafo.ipynb),
que calcula los nodos y las conexiones.
También regenera los datos y las posiciones del visor, verifica la red, ejecuta las
pruebas y compila la página.

Para regenerar el visor con otro consolidado, usar `build_web_data.py --csv ruta/al/consolidado.csv`.
Si se usan equivalencias de personas en `ALIAS_PERSONAS`, pasarlas también mediante
`--aliases ruta/aliases.json` al regenerar el visor. Las unidades académicas nuevas requieren revisar sus
equivalencias. Para otros financiamientos, completar `Tipo de proyecto` en cada
fila, definir los multiplicadores de nodos y conexiones y agregarlos a los tipos
incluidos en la notebook. Esta edición usa multiplicador 1 para nodos y
conexiones en todos los tipos incorporados. La clave de proyecto es `(tipo, código)`.
El contrato para integrar otras bases está en [docs/modelo_datos.md](docs/modelo_datos.md).

El generador compara **cada nodo, su prestigio y cada arista con su peso** con los
CSV de la notebook. Ante una diferencia detiene la construcción. No descarta datos
para hacer coincidir los resultados.

## GitHub Pages y Actions

El workflow [.github/workflows/pages.yml](.github/workflows/pages.yml) coteja todos
los nodos, prestigios y conexiones del JSON con los CSV y las participaciones
procesadas, calcula el layout, ejecuta las pruebas y compila el sitio. En `main`
publica mediante GitHub Pages. En los pull requests solo valida y construye.

El repositorio debe llamarse `grafo_investigacion` dentro de la cuenta `bustosthl`.
En **Settings → Pages → Build and deployment → Source**, seleccionar **GitHub Actions**.
No se necesita un token personal ni secretos para el despliegue: el workflow usa
los permisos temporales de `GITHUB_TOKEN`. Si el repositorio es público, el sitio y
los datos versionados también lo son.

Para la primera publicación desde una sesión de GitHub CLI de **bustosthl**:

```sh
gh auth login --hostname github.com --git-protocol https --web --scopes workflow
python scripts/publish_github.py
```

El publicador comprueba la cuenta, la rama y el destino remoto; crea el repositorio
público si no existe, sube `main` sin forzar historial y activa Pages con Actions.
No cambia las credenciales globales de Git. Después de publicar hay que comprobar
que la ejecución del workflow haya terminado correctamente.

## Datos y documentación

- `bases/raw/` y `bases/clean/` guardan los originales, los CSV revisados y sus índices locales. Los índices indican programa, institución, año y procedencia.
- `bases/generadas/base_consolidada.csv` contiene la unión depurada de las fuentes incorporadas.
- `bases/generadas/auditoria_consolidacion/duplicados.csv` documenta las copias descartadas.
- [Nodos](bases/generadas/grafo/nodos.csv), [conexiones](bases/generadas/grafo/conexiones.csv)
  y [resumen de ejecución](bases/generadas/grafo/ultima_ejecucion.json) son los resultados versionados.
- [Criterios del grafo](docs/criterios_grafo_ubacyt.md) y [criterios del visor](docs/visor_web.md).

El visor enlaza las fuentes utilizadas. Los originales, los CSV por fuente, el
consolidado, las auditorías detalladas y los respaldos quedan en la copia local.

## Actualización con doble clic

Ver [accesos locales, ejecución de las notebooks y cobertura](docs/actualizacion_local.md).
