# Fixture integration test dengan pengaman indeks DB 15 dan fail-fast saat Redis mati
import os

import pytest
import redis

from app import app, buat_klien


@pytest.fixture
def redis_nyata():
    # Pengaman 1: cegah FLUSHDB berjalan selain pada database khusus uji (DB 15)
    if os.getenv("REDIS_DB") != "15":
        pytest.fail("integration test wajib memakai REDIS_DB=15")
    r = buat_klien()
    try:
        r.ping()
    except redis.exceptions.ConnectionError as e:
        # Pengaman 2: gagalkan secara eksplisit (bukan skip) untuk mencegah false green
        pytest.fail(f"Redis tidak dapat dihubungi: {e}")
    r.flushdb()
    yield r
    r.flushdb()
    r.close()


@pytest.fixture
def client_nyata(redis_nyata):
    app.config["TESTING"] = True
    app.config["REDIS_KLIEN"] = redis_nyata
    yield app.test_client()
    app.config["REDIS_KLIEN"] = None
