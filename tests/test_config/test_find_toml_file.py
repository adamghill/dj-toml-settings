import sys

import pytest

from dj_toml_settings.config import configure_toml_settings


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project with settings in `project/config/settings.py`, run from an unrelated directory."""

    config = tmp_path / "project" / "config"
    config.mkdir(parents=True)
    (config / "settings.py").touch()

    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "manage.py").touch()
    monkeypatch.chdir(elsewhere)

    return tmp_path / "project"


def write(path, **settings):
    path.write_text("[tool.django]\n" + "".join(f'{key} = "{value}"\n' for key, value in settings.items()))


def configure(project, **kwargs):
    data = {"__file__": str(project / "config" / "settings.py")}
    configure_toml_settings(data=data, **kwargs)
    del data["__file__"]

    return data


@pytest.mark.parametrize("name", ["settings.toml", "django.toml", "pyproject.toml"])
def test_next_to_settings_module(project, name):
    write(project / "config" / name, A=name)

    assert configure(project) == {"A": name}


def test_next_to_settings_module_merges_every_file(project):
    write(project / "config" / "pyproject.toml", A="pyproject", B="pyproject", C="pyproject")
    write(project / "config" / "django.toml", B="django", C="django")
    write(project / "config" / "settings.toml", C="settings")

    assert configure(project) == {"A": "pyproject", "B": "django", "C": "settings"}


def test_next_to_settings_module_before_current_directory(project, monkeypatch):
    write(project / "config" / "settings.toml", A="config")
    write(project / "pyproject.toml", A="project", B="project")
    monkeypatch.chdir(project)

    assert configure(project) == {"A": "config"}


def test_settings_toml_of_another_tool_is_skipped(project, monkeypatch):
    (project / "config" / "settings.toml").write_text("[default]\nA = 1\n")
    write(project / "pyproject.toml", A="project")
    monkeypatch.chdir(project)

    assert configure(project) == {"A": "project"}


def test_current_directory_merges_every_file(project, monkeypatch):
    write(project / "pyproject.toml", A="pyproject", B="pyproject")
    write(project / "django.toml", B="django")
    monkeypatch.chdir(project)

    assert configure(project) == {"A": "pyproject", "B": "django"}


def test_parent_directory(project, monkeypatch):
    write(project / "pyproject.toml", A="project")
    (project / "app" / "sub").mkdir(parents=True)
    monkeypatch.chdir(project / "app" / "sub")

    assert configure(project) == {"A": "project"}


def test_parent_directory_stops_at_manage_py(project, monkeypatch):
    write(project / "pyproject.toml", A="project")
    (project / "backend" / "app").mkdir(parents=True)
    (project / "backend" / "manage.py").touch()
    monkeypatch.chdir(project / "backend" / "app")

    assert configure(project) == {}


def test_base_dir_turns_off_the_search(project):
    write(project / "config" / "settings.toml", A="config")
    write(project / "pyproject.toml", A="project")

    assert configure(project, base_dir=project) == {"A": "project"}


def test_toml_settings_files(project):
    write(project / "config" / "settings.toml", A="settings")
    write(project / "config" / "custom.toml", A="custom")

    assert configure(project, toml_settings_files=["custom.toml"]) == {"A": "custom"}


def test_data_without_a_file(project, monkeypatch):
    write(project / "pyproject.toml", A="project")
    monkeypatch.chdir(project)

    data = {}
    configure_toml_settings(data=data)

    assert data == {"A": "project"}


def test_settings_module_from_environment(project, monkeypatch):
    name = "find_toml_settings"
    (project / "config" / f"{name}.py").write_text(
        "from dj_toml_settings import configure_toml_settings\nconfigure_toml_settings()\n"
    )
    write(project / "config" / f"{name}.toml", A="config")
    monkeypatch.syspath_prepend(project / "config")
    monkeypatch.setenv("DJANGO_SETTINGS_MODULE", name)

    module = __import__(name)
    monkeypatch.delitem(sys.modules, name)

    assert module.A == "config"
