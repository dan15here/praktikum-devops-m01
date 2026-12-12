# Simulasi kegagalan koneksi Redis menggunakan unittest.mock (pola Arrange-Act-Assert)
from unittest import mock

import redis

from app import app


def test_redis_tidak_tersedia_503(client):
    # Arrange: siapkan mock klien Redis yang melempar ConnectionError saat incr() dipanggil
    rusak = mock.Mock()
    rusak.incr.side_effect = redis.exceptions.ConnectionError("ditolak")
    app.config["REDIS_KLIEN"] = rusak

    # Act: kirim request POST ke endpoint kunjungan
    r = client.post("/kunjungan/beranda")

    # Assert: pastikan respons HTTP 503 dan pemanggilan incr() tepat sekali
    assert r.status_code == 503
    assert r.get_json()["error"] == "penyimpanan tidak tersedia"
    rusak.incr.assert_called_once_with("sentra:kunjungan:beranda")
