"""Punto de entrada de la aplicación.

Uso:
    python -m src.main
"""


def main() -> None:
    """Abre la interfaz gráfica."""
    from src.ui.app import run_app

    run_app()


if __name__ == "__main__":
    main()
