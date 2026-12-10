"""Ejecuta el notebook y guarda las salidas cuando termina correctamente."""
from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient

RAIZ = Path(__file__).resolve().parents[1]
NOTEBOOK = RAIZ / "notebooks" / "Manzanas_UNet_SanPedro_Palpala.ipynb"


def informar_celda(cell, cell_index):
    if cell.cell_type == "markdown" and cell.source.startswith("## "):
        print(cell.source.splitlines()[0].removeprefix("## "), flush=True)


with TemporaryDirectory(dir=NOTEBOOK.parent) as temporal:
    borrador = Path(temporal) / NOTEBOOK.name
    cuaderno = nbformat.read(NOTEBOOK, as_version=4)
    NotebookClient(
        cuaderno, timeout=None, kernel_name="python3",
        resources={"metadata": {"path": str(RAIZ)}}, on_cell_start=informar_celda,
    ).execute()
    nbformat.write(cuaderno, borrador)
    borrador.replace(NOTEBOOK)
