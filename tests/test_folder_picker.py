"""Pruebas para src.ui.folder_picker."""

import pytest

from src.drive.folder_tree import FolderTreeModel
from src.ui import folder_picker
from src.ui.folder_picker import FolderPickerDialog


@pytest.fixture
def model():
    return FolderTreeModel([], root_id="raiz")


def test_folder_picker_aplica_el_icono_de_la_app(tk_root, monkeypatch, model):
    llamadas = []
    monkeypatch.setattr(
        folder_picker,
        "apply_window_icon",
        lambda window: llamadas.append(window) or True,
    )

    dialog = FolderPickerDialog(tk_root, model)

    try:
        assert llamadas == [dialog]
    finally:
        dialog.destroy()
