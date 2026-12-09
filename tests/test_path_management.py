"""Pruebas para src.utils.path_management."""

from src.utils import path_management


def test_is_frozen_false_en_desarrollo(monkeypatch):
    monkeypatch.delattr(path_management.sys, "frozen", raising=False)

    assert path_management.is_frozen() is False


def test_is_frozen_true_con_atributo(monkeypatch):
    monkeypatch.setattr(path_management.sys, "frozen", True, raising=False)

    assert path_management.is_frozen() is True


def test_resource_path_en_desarrollo():
    path = path_management.resource_path("assets", "icono.ico")

    assert path == path_management.SOURCE_ROOT / "assets" / "icono.ico"


def test_resource_path_usa_meipass_si_esta_empaquetada(monkeypatch, tmp_path):
    monkeypatch.setattr(path_management.sys, "frozen", True, raising=False)
    monkeypatch.setattr(path_management.sys, "_MEIPASS", str(tmp_path), raising=False)

    path = path_management.resource_path("assets", "icono.ico")

    assert path == tmp_path / "assets" / "icono.ico"


def test_resource_path_empaquetada_sin_meipass_usa_la_raiz(monkeypatch):
    monkeypatch.setattr(path_management.sys, "frozen", True, raising=False)
    monkeypatch.delattr(path_management.sys, "_MEIPASS", raising=False)

    path = path_management.resource_path("assets")

    assert path == path_management.SOURCE_ROOT / "assets"


def test_application_directory_en_desarrollo(monkeypatch):
    monkeypatch.delattr(path_management.sys, "frozen", raising=False)

    assert path_management.application_directory() == path_management.SOURCE_ROOT


def test_application_directory_empaquetada(monkeypatch, tmp_path):
    executable = tmp_path / "Programs" / "DriveOrganizer.exe"
    monkeypatch.setattr(path_management.sys, "frozen", True, raising=False)
    monkeypatch.setattr(path_management.sys, "executable", str(executable))

    assert path_management.application_directory() == executable.parent


def test_user_data_directory_en_desarrollo(monkeypatch):
    monkeypatch.delattr(path_management.sys, "frozen", raising=False)
    monkeypatch.delenv(path_management.DATA_DIRECTORY_ENV, raising=False)

    assert path_management.user_data_directory() == path_management.SOURCE_ROOT / "data"


def test_user_data_directory_respeta_la_variable_de_entorno(
    monkeypatch, tmp_path
):
    custom = tmp_path / "datos-personalizados"
    monkeypatch.setenv(path_management.DATA_DIRECTORY_ENV, str(custom))

    assert path_management.user_data_directory() == custom


def test_user_data_directory_empaquetada_usa_localappdata(
    monkeypatch, tmp_path
):
    app_dir = tmp_path / "Programs" / "DriveOrganizer"
    local_app_data = tmp_path / "LocalAppData"
    monkeypatch.delenv(path_management.DATA_DIRECTORY_ENV, raising=False)
    monkeypatch.setattr(path_management.sys, "frozen", True, raising=False)
    monkeypatch.setattr(
        path_management.sys, "executable", str(app_dir / "DriveOrganizer.exe")
    )
    monkeypatch.setenv("LOCALAPPDATA", str(local_app_data))

    expected = local_app_data / path_management.APP_DIRECTORY_NAME
    assert path_management.user_data_directory() == expected


def test_user_data_directory_modo_portable_usa_la_carpeta_del_exe(
    monkeypatch, tmp_path
):
    app_dir = tmp_path / "Portable"
    app_dir.mkdir()
    (app_dir / path_management.PORTABLE_MARKER).write_text("", encoding="utf-8")
    monkeypatch.delenv(path_management.DATA_DIRECTORY_ENV, raising=False)
    monkeypatch.setattr(path_management.sys, "frozen", True, raising=False)
    monkeypatch.setattr(
        path_management.sys, "executable", str(app_dir / "DriveOrganizer.exe")
    )

    assert path_management.user_data_directory() == app_dir / "data"
