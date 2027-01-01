# Changelog
 
## Unreleased

- Add `$required` for `$env`, which raises `ImproperlyConfigured` when the variable is missing or empty.
- Remove the `typeguard` dependency, so that Django starts faster and uses less memory.

### Breaking changes

- A TOML file with a syntax error raises `ImproperlyConfigured`. It used to be logged, and its settings were missing.

## 0.8.0

- Fix `$cache` and the `cache` type, which raised an `AttributeError` when Django used the cache.
- Remove the `dj-typed-settings` dependency. `load_env` and the parsers for database and cache URLs are now part of this library.

### Breaking changes

- Remove `fix_types`. Import it from `dj_typed_settings` instead.
- Database and cache URLs are converted to a `dict` with only the values in the URL. Django uses its defaults for the rest.

## 0.7.0

- `configure_toml_settings` can be called without `data`. It then updates the module in the `DJANGO_SETTINGS_MODULE` environment variable.
- `configure_toml_settings` finds TOML files next to the settings module, or in the current directory and its parents, when `base_dir` is not passed in.

## 0.6.0

- Support integer access for lists using numeric sub-keys (e.g. `[tool.django.TEMPLATES.0]`).
- Add internal URL parsing support for database and cache settings.
  - New `$type` values: `database` and `cache`.
- Improved deep dictionary parsing to handle nested settings and special operators like `$insert` at any depth.
- Support for "path" casting for `$type`.

## 0.5.0

- Move from `toml` to `tomli` for TOML parsing to allow using `tomllib` in standard library for Python > 3.11.

### Breaking changes

- Remove custom prefix or suffixes for special operators. Everything should start with "$" to reduce code and unnecessary complications.

## 0.4.0

- Add `$value` operator.
- Add `$type` operator with support for `bool`, `int`, `str`, `float`, `decimal`, `datetime`, `date`, `time`, `timedelta`, `url`.

## 0.3.1

- Fix `$index`.

## 0.3.0

- Handle `datetime`, `int`, `float`, `list`, `dict`, `datetime`, and `Callable` as variables.
- Handle appending to a variable for `Path`.
- Add `$none` special operator.

### Breaking changes

- Start special operations with "$" to reduce key conflicts. Can be configured as "" to replicate 0.2.0.

## 0.2.0

- Better support for using variables which are a `Path`.

## 0.1.0

- Load `pyproject.toml` and `django.toml` files and parse them.
- Load settings from `tool.django.apps.*` sections.
- Load settings from `tool.django.envs.*` sections if it matches `ENVIRONMENT` environment variable.
- Retrieve value from environment variable, e.g. `{ env = "ENVIRONMENT_VARIABLE_NAME" }`.
- Retrieve value from previous settings, e.g. `VARIABLE_NAME = ${PREVIOUS_VARIABLE_NAME}`.
- Parse strings into a `Path` object, e.g. `{ path = "." }`.
- Insert value into arrays, e.g. `ALLOWED_HOSTS = { insert = "127.0.0.1" }`.
- Integrations for Django, `nanodjango`, `coltrane`.
