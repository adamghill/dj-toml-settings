import pytest

from dj_toml_settings.url_parsers import parse_database_url


def test_parse_postgres():
    url = "postgres://user:password@localhost:5432/dbname"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "dbname",
        "USER": "user",
        "PASSWORD": "password",
        "HOST": "localhost",
        "PORT": 5432,
    }


def test_parse_postgres_no_port():
    url = "postgres://user:password@localhost/dbname"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "dbname",
        "USER": "user",
        "PASSWORD": "password",
        "HOST": "localhost",
    }


def test_parse_mysql():
    url = "mysql://user:password@127.0.0.1:3306/dbname"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "dbname",
        "USER": "user",
        "PASSWORD": "password",
        "HOST": "127.0.0.1",
        "PORT": 3306,
    }


def test_parse_sqlite_memory():
    url = "sqlite://:memory:"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }


def test_parse_sqlite_file():
    url = "sqlite:///path/to/db.sqlite3"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": "path/to/db.sqlite3",
    }


def test_parse_sqlite_absolute_file():
    url = "sqlite:////absolute/path/to/db.sqlite3"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": "/absolute/path/to/db.sqlite3",
    }


def test_parse_oracle():
    url = "oracle://user:password@localhost:1521/xe"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.oracle",
        "NAME": "xe",
        "USER": "user",
        "PASSWORD": "password",
        "HOST": "localhost",
        "PORT": 1521,
    }


def test_parse_unsupported_scheme():
    url = "unsupported://user:password@localhost/dbname"
    with pytest.raises(ValueError, match="Unsupported database scheme: unsupported"):
        parse_database_url(url)


def test_parse_options():
    url = "postgres://user:password@localhost/dbname?conn_max_age=600&atomic_requests=True"
    config = parse_database_url(url)

    assert config == {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "dbname",
        "USER": "user",
        "PASSWORD": "password",
        "HOST": "localhost",
        "OPTIONS": {
            "conn_max_age": 600,
            "atomic_requests": "True",
        },
    }


def test_parse_ipv6():
    # IPv6 addresses in URLs are enclosed in brackets
    url = "postgres://user:password@[::1]:5432/dbname"
    config = parse_database_url(url)
    assert config == {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "dbname",
        "USER": "user",
        "PASSWORD": "password",
        "HOST": "::1",
        "PORT": 5432,
    }


def test_parse_database_url_empty():
    with pytest.raises(AssertionError, match="URL is required"):
        parse_database_url("")

    with pytest.raises(AssertionError, match="URL is required"):
        parse_database_url("   ")

    with pytest.raises(AssertionError, match="URL is required"):
        parse_database_url(None)  # type: ignore
