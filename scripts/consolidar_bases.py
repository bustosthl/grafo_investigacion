"""Une las fuentes homologadas y registra su procedencia en el consolidado."""

import csv
import hashlib
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory


COLUMNAS_CLEAN = [
    "Año del listado", "Código proyecto", "Convocatoria", "Integrante",
    "Rol integrante", "Título del proyecto", "Unidad académica",
    "Página PDF", "Fila en página", "Tipo de proyecto", "fuente_completa",
]
COLUMNA_FUENTE = "id_fuente"
COLUMNAS_CONSOLIDADAS = COLUMNAS_CLEAN + [COLUMNA_FUENTE]
CLAVE_DUPLICADOS = [
    columna for columna in COLUMNAS_CONSOLIDADAS
    if columna not in {"Página PDF", "Fila en página"}
]
COLUMNAS_AUDITORIA = COLUMNAS_CONSOLIDADAS + [
    "Página PDF conservada", "Fila en página conservada",
]
COLUMNAS_INDICE_RAW = [
    COLUMNA_FUENTE, "archivo", "descripcion", "fecha_incorporacion",
    "url", "tipo_fecha", "fecha_fuente", "estado", "sha256",
]
COLUMNAS_INDICE_CLEAN = COLUMNAS_INDICE_RAW + [
    "observaciones", "filas_entrada", "filas_salida", "filas_descartadas",
]
COBERTURAS = {"completa", "sólo dirección y codirección"}


def leer_csv(ruta, columnas, *, encabezado_exacto):
    """Lee filas de ancho uniforme y conserva las cadenas originales."""
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.reader(archivo, strict=True)
        encabezado = next(lector, [])
        if encabezado_exacto:
            if encabezado != columnas:
                raise ValueError(f"{ruta}: el encabezado debe ser {columnas}")
        elif len(encabezado) != len(set(encabezado)) or not set(columnas) <= set(encabezado):
            raise ValueError(f"{ruta}: faltan columnas del índice o hay encabezados repetidos. Requeridas: {columnas}")
        for valores in lector:
            if not valores:
                continue
            if len(valores) != len(encabezado):
                raise ValueError(f"{ruta}, línea {lector.line_num}: se esperaban {len(encabezado)} columnas")
            yield lector.line_num, dict(zip(encabezado, valores))


def leer_indice(carpeta, columnas, estados):
    ruta = carpeta / "index.csv"
    fuentes = {}
    ids_vistos = set()
    archivos_vistos = set()
    for numero, fila in leer_csv(ruta, columnas, encabezado_exacto=False):
        lugar = f"{ruta}, línea {numero}"
        identificador, nombre = fila[COLUMNA_FUENTE], fila["archivo"]
        if (
            not nombre or nombre != nombre.strip()
            or re.search(r'[<>:"/\\|?*]', nombre)
            or nombre in {".", ".."} or nombre.casefold() == "index.csv"
        ):
            raise ValueError(f"{lugar}: archivo debe ser un nombre dentro de {carpeta.name}/")
        if identificador != Path(nombre).stem:
            raise ValueError(f"{lugar}: id_fuente debe coincidir con el nombre sin extensión")
        if identificador.casefold() in ids_vistos or nombre.casefold() in archivos_vistos:
            raise ValueError(f"{lugar}: id_fuente o archivo repetido")
        if fila["estado"] not in estados:
            raise ValueError(f"{lugar}: estado inválido: {fila['estado']!r}")
        fuente = carpeta / nombre
        if not fuente.is_file() or fuente.resolve().parent != carpeta.resolve():
            raise ValueError(f"{lugar}: falta el archivo {nombre} dentro de {carpeta.name}/")
        huella = fila["sha256"]
        if huella and re.fullmatch(r"[0-9a-fA-F]{64}", huella) is None:
            raise ValueError(f"{lugar}: sha256 inválido")
        ids_vistos.add(identificador.casefold())
        archivos_vistos.add(nombre.casefold())
        fuentes[identificador] = fila
    return fuentes


def validar_catalogos(raw, clean):
    catalogo = leer_indice(raw, COLUMNAS_INDICE_RAW, {"catalogada", "incorporada"})
    limpias = leer_indice(clean, COLUMNAS_INDICE_CLEAN, {"incorporada"})
    incorporadas = {identificador for identificador, fila in catalogo.items() if fila["estado"] == "incorporada"}
    faltantes = sorted(incorporadas - limpias.keys())
    sobrantes = sorted(limpias.keys() - incorporadas)
    if faltantes or sobrantes:
        raise ValueError(
            f"Los índices no coinciden. Incorporadas sin CSV: {faltantes}. "
            f"CSV sin fuente incorporada: {sobrantes}."
        )
    if not limpias:
        raise ValueError("No hay fuentes incorporadas para consolidar.")
    archivos_indexados = {fila["archivo"] for fila in limpias.values()}
    archivos_csv = {
        ruta.name for ruta in clean.iterdir()
        if ruta.is_file() and ruta.suffix.casefold() == ".csv" and ruta.name != "index.csv"
    }
    if archivos_indexados != archivos_csv:
        raise ValueError(
            f"Revisá {clean / 'index.csv'}. CSV sin índice: {sorted(archivos_csv - archivos_indexados)}. "
            f"Otras extensiones indexadas: {sorted(archivos_indexados - archivos_csv)}."
        )
    for identificador in limpias:
        original = catalogo[identificador]
        huella = original["sha256"]
        if huella:
            with (raw / original["archivo"]).open("rb") as archivo:
                encontrada = hashlib.file_digest(archivo, "sha256").hexdigest()
            if encontrada != huella.lower():
                raise ValueError(f"La huella SHA-256 del original {original['archivo']} no coincide con raw/index.csv.")
    return limpias


def validar_fila(fila, lugar):
    for columna in ("Código proyecto", "Integrante", "Tipo de proyecto"):
        if not fila[columna].strip():
            raise ValueError(f"{lugar}: falta {columna}")
    if fila["fuente_completa"] not in COBERTURAS:
        raise ValueError(f"{lugar}: valor inválido en fuente_completa: {fila['fuente_completa']!r}")
    for columna, minimo in (("Año del listado", 1), ("Página PDF", 0), ("Fila en página", 0)):
        valor = fila[columna]
        if re.fullmatch(r"[0-9]+", valor) is None or int(valor) < minimo:
            raise ValueError(f"{lugar}: {columna} requiere un entero mayor o igual que {minimo}")


def consolidar_bases(raiz: Path):
    """Consolida los CSV y registra las copias exactas descartadas por fuente."""
    bases = raiz / "bases"
    clean = bases / "clean"
    fuentes = validar_catalogos(bases / "raw", clean)
    destino = bases / "generadas" / "base_consolidada.csv"
    auditoria = destino.parent / "auditoria_consolidacion" / "duplicados.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    auditoria.parent.mkdir(exist_ok=True)
    conteos = {}
    with TemporaryDirectory(prefix="consolidacion.", dir=destino.parent) as carpeta_temporal:
        base_temporal = Path(carpeta_temporal) / destino.name
        reporte_temporal = Path(carpeta_temporal) / auditoria.name
        with (
            base_temporal.open("w", encoding="utf-8-sig", newline="") as archivo,
            reporte_temporal.open("w", encoding="utf-8-sig", newline="") as reporte,
        ):
            escritor = csv.DictWriter(archivo, COLUMNAS_CONSOLIDADAS)
            duplicados = csv.DictWriter(reporte, COLUMNAS_AUDITORIA)
            escritor.writeheader()
            duplicados.writeheader()
            for identificador, fuente in fuentes.items():
                ruta = clean / fuente["archivo"]
                cantidad = 0
                vistas = {}
                for numero, fila in leer_csv(ruta, COLUMNAS_CLEAN, encabezado_exacto=True):
                    validar_fila(fila, f"{ruta}, línea {numero}")
                    cantidad += 1
                    fila[COLUMNA_FUENTE] = identificador
                    clave = tuple(fila[columna] for columna in CLAVE_DUPLICADOS)
                    conservada = vistas.get(clave)
                    if conservada is None:
                        vistas[clave] = (fila["Página PDF"], fila["Fila en página"])
                        escritor.writerow(fila)
                    else:
                        pagina, posicion = conservada
                        duplicados.writerow({
                            **fila,
                            "Página PDF conservada": pagina,
                            "Fila en página conservada": posicion,
                        })
                esperadas = fuente["filas_salida"].strip()
                if esperadas and (not esperadas.isdecimal() or cantidad != int(esperadas)):
                    raise ValueError(f"{ruta}: se leyeron {cantidad} filas; clean/index.csv indica {esperadas!r}.")
                conteos[identificador] = {
                    "leidas": cantidad,
                    "conservadas": len(vistas),
                    "duplicadas": cantidad - len(vistas),
                }
        total = sum(fuente["conservadas"] for fuente in conteos.values())
        if not total:
            raise ValueError("Las fuentes incorporadas no contienen filas.")
        os.replace(base_temporal, destino)
        os.replace(reporte_temporal, auditoria)
    return {
        "archivo": destino,
        "auditoria": auditoria,
        "total_filas": total,
        "total_duplicadas": sum(fuente["duplicadas"] for fuente in conteos.values()),
        "fuentes": conteos,
    }


def imprimir_resumen(resumen):
    for identificador, conteo in resumen["fuentes"].items():
        print(f"{identificador}: {conteo['leidas']} leídas, "
              f"{conteo['conservadas']} conservadas, {conteo['duplicadas']} duplicadas")
    print(f"Total consolidado: {resumen['total_filas']} filas de {len(resumen['fuentes'])} fuentes")
    print(f"Copias exactas descartadas: {resumen['total_duplicadas']}")
    print(f"Auditoría de duplicados: {resumen['auditoria']}")
    print(f"Archivo: {resumen['archivo']}")


if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    try:
        imprimir_resumen(consolidar_bases(raiz))
    except (OSError, ValueError, csv.Error) as error:
        raise SystemExit(f"Error al consolidar: {error}") from None
