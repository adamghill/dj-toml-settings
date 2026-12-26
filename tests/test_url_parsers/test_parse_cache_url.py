import pytest

from dj_toml_settings.url_parsers import parse_cache_url


def test_parse_cache_dummy():
    url = "dummycache://"
    config = parse_cache_url(url)
    assert config == {
        "BACKEND": "django.core.cache.backends.dummy.DummyCache",
        "LOCATION": "dummy",
    }


def test_parse_cache_file():
    url = "filecache:///tmp/django_cache"
    config = parse_cache_url(url)
    assert config == {
        "BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
        "LOCATION": "/tmp/django_cache",  # noqa: S108
    }


def test_parse_cache_db():
    url = "dbcache://my_cache_table"
    config = parse_cache_url(url)
    assert config == {
        "BACKEND": "django.core.cache.backends.db.DatabaseCache",
        "LOCATION": "my_cache_table",
    }


def test_parse_cache_locmem():
    url = "locmemcache://my-snowflake"
    config = parse_cache_url(url)
    assert config == {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "my-snowflake",
    }


def test_parse_cache_redis():
    url = "redis://127.0.0.1:6379/1"
    config = parse_cache_url(url)
    assert config == {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
    }


def test_parse_cache_redis_options():
    url = "redis://127.0.0.1:6379/1?ignore_exceptions=True"
    config = parse_cache_url(url)
    expected = {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
    }
    expected["OPTIONS"] = {"ignore_exceptions": "True"}
    assert config == expected


def test_parse_cache_memcached():
    url = "memcache://127.0.0.1:11211"
    config = parse_cache_url(url)
    assert config == {
        "BACKEND": "django.core.cache.backends.memcached.MemcachedCache",
        "LOCATION": "127.0.0.1:11211",
    }


def test_parse_cache_memcached_multiple():
    url = "memcache://127.0.0.1:11211,127.0.0.1:11212"
    config = parse_cache_url(url)
    assert config == {
        "BACKEND": "django.core.cache.backends.memcached.MemcachedCache",
        "LOCATION": ["127.0.0.1:11211", "127.0.0.1:11212"],
    }


def test_parse_cache_url_empty():
    with pytest.raises(AssertionError, match="URL is required"):
        parse_cache_url("")

    with pytest.raises(AssertionError, match="URL is required"):
        parse_cache_url("   ")

    with pytest.raises(AssertionError, match="URL is required"):
        parse_cache_url(None)  # type: ignore
