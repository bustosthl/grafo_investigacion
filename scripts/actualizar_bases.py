"""Consolida las fuentes limpias, ejecuta el grafo y verifica el visor local."""

import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = ('consolidar_bases.ipynb', 'ubacyt_grafo.ipynb')


def ejecutar_notebooks():
    fallback = ROOT / 'tmp/grafos_runtime'
    if fallback.is_dir():
        sys.path.insert(0, str(fallback))

    import nbformat
    from nbclient import NotebookClient

    if sys.platform == 'win32' and sys.version_info < (3, 16):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    tmp = ROOT / 'tmp'
    tmp.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='actualizar_bases_', dir=tmp) as work:
        work = Path(work)
        kernel = work / 'data/kernels/grafo-local'
        kernel.mkdir(parents=True)
        (work / 'runtime').mkdir()
        env = {'GRAFO_UBACYT_RAIZ': str(ROOT)}
        if fallback.is_dir():
            env['PYTHONPATH'] = os.pathsep.join(filter(None, [str(fallback), os.environ.get('PYTHONPATH', '')]))
        spec = {'argv': [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'],
                'display_name': 'Grafo local', 'language': 'python', 'env': env}
        (kernel / 'kernel.json').write_text(json.dumps(spec), encoding='utf-8')
        os.environ['JUPYTER_PATH'] = str(work / 'data')
        os.environ['JUPYTER_RUNTIME_DIR'] = str(work / 'runtime')

        for name in NOTEBOOKS:
            path = ROOT / 'notebooks' / name
            print(f'Ejecutando {name}', flush=True)
            book = nbformat.read(path, as_version=4)
            NotebookClient(book, timeout=900, kernel_name='grafo-local', allow_errors=False,
                           record_timing=False, resources={'metadata': {'path': str(ROOT)}}).execute()
            nbformat.validate(book)
            pending = work / name
            nbformat.write(book, pending)
            os.replace(pending, path)


def main():
    node = shutil.which('node')
    vite = ROOT / 'web/node_modules/vite/bin/vite.js'
    if not node or not vite.is_file():
        raise SystemExit('Hace falta Node.js y las dependencias de web. Ver README.md.')

    ejecutar_notebooks()
    comandos = [
        ([sys.executable, 'scripts/build_web_data.py'], ROOT),
        ([node, 'web/scripts/layout.mjs'], ROOT),
        ([sys.executable, 'scripts/validate_web_data.py'], ROOT),
        ([node, '--test', 'tests/filters.test.mjs'], ROOT / 'web'),
        ([node, str(vite), 'build', '--base=/grafo_investigacion/'], ROOT / 'web'),
    ]
    for args, cwd in comandos:
        subprocess.run(args, cwd=cwd, check=True)
    print('Base consolidada, grafo y visor local actualizados y verificados.')


if __name__ == '__main__':
    main()
