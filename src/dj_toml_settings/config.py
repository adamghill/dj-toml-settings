import importlib
import logging
import os
from pathlib import Path
from typing import Any

from typeguard import typechecked

from dj_toml_settings.toml_parser import Parser

logger = logging.getLogger(__name__)

TOML_SETTINGS_FILES = [
    "pyproject.toml",
    "django.toml",
]


def _has_settings(path: Path) -> bool:
    """Whether a TOML file has a `[tool.django]` section. Other tools use `pyproject.toml` and `settings.toml`, too."""

    return path.is_file() and bool(Parser(path).get_data())


def _find_toml_files(settings_file: str | None, file_names: list[str] | None = None) -> tuple[Path, list[str]]:
    """Find the directory to load TOML files from, and the names of the files to load from it.

    The first directory which has a file with a `[tool.django]` section is used:
    1. The directory of the settings module, where `settings.toml` can be used for `settings.py`
    2. The current directory, and then its parents up to the directory with `manage.py`

    Args:
        settings_file: The `__file__` of the settings module
        file_names: The names of the files to look for; defaults to `TOML_SETTINGS_FILES`
    """

    names = file_names or TOML_SETTINGS_FILES

    if settings_file:
        settings_path = Path(settings_file).resolve()
        module_names = names if file_names else [*names, f"{settings_path.stem}.toml"]

        if any(_has_settings(settings_path.parent / name) for name in module_names):
            return settings_path.parent, module_names

    cwd = Path.cwd()

    for directory in [cwd, *cwd.parents]:
        if any(_has_settings(directory / name) for name in names):
            return directory, names

        if (directory / "manage.py").exists():
            break

    return Path("."), names


@typechecked
def configure_toml_settings(
    data: dict | None = None, base_dir: Path | None = None, toml_settings_files: list[str] | None = None
) -> None:
    """Configures Django settings from TOML files.

    Examples:
        >>> configure_toml_settings()  # uses module defined in `DJANGO_SETTINGS_MODULE`
        >>> configure_toml_settings(data=globals())
        >>> configure_toml_settings(data=globals(), base_dir=Path("/path/to/project"))
        >>> configure_toml_settings(data=globals(), base_dir=Path("."), toml_settings_files=["example.toml"])

    Args:
        data: Dictionary to update with settings from TOML files; uses module defined in `DJANGO_SETTINGS_MODULE` if not
            provided
        base_dir: Directory to look for TOML files; if not provided, looks next to the settings module, then in the
            current directory and its parents
        toml_settings_files: List of TOML files to look for; defaults to `["pyproject.toml","django.toml"]`
    """

    module = None

    if data is None:
        if django_settings_module := os.getenv("DJANGO_SETTINGS_MODULE"):
            module = importlib.import_module(django_settings_module)
        else:
            raise RuntimeError("No DJANGO_SETTINGS_MODULE environment variable configured")

    if base_dir is None:
        # `data` is usually the `globals()` of the settings module, which includes `__file__`
        settings_file = getattr(module, "__file__", None) if data is None else data.get("__file__")
        base_dir, toml_settings_files = _find_toml_files(settings_file, toml_settings_files)
        logger.debug(f"Look for {toml_settings_files} in '{base_dir}'")

    toml_settings = get_toml_settings(data=data, base_dir=base_dir, toml_settings_files=toml_settings_files)

    if data is not None:
        data.update(toml_settings)
    else:
        for k, v in toml_settings.items():
            setattr(module, k, v)


@typechecked
def get_toml_settings(
    data: dict | None = None, base_dir: Path = Path("."), toml_settings_files: list[str] | None = None
) -> dict[str, Any]:
    """Parses TOML files and returns a dictionary of settings in the `tool.django` namespace. All TOML settings files
    are parsed and merged into the passed-in `data` dictionary.

    If keys are found in multiple files, the last file's value will be used, i.e. by default `django.toml` will override
    any settings found in `pyproject.toml` which overrides any settings passed into `data`.

    Args:
        data: Dictionary to update with settings from TOML files; uses module defined in `DJANGO_SETTINGS_MODULE` if not
            provided
        base_dir: Base directory to look for TOML files; defaults to current directory
        toml_settings_files: List of TOML files to look for; defaults to `['pyproject.toml','django.toml']`

    Returns:
        The updated dictionary with settings from TOML files
    """

    toml_settings_files = toml_settings_files or TOML_SETTINGS_FILES
    data = data or {}

    for settings_file_name in toml_settings_files:
        settings_path = base_dir / settings_file_name

        if settings_path.exists():
            file_data = Parser(settings_path, data=data.copy()).parse_file()
            data.update(file_data)

    return data
