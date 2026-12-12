# Unit test fitur penghitung kunjungan: validasi kunci (parametrize) dan endpoint via FakeRedis
import pytest

from app import kunci_kunjungan


@pytest.mark.parametrize("halaman", ["beranda", "produk-01", "a", "x" * 32])
def test_kunci_untuk_nama_valid(halaman):
    # Menguji kelas valid termasuk batas minimum (1 karakter) dan maksimum (32 karakter)
    assert kunci_kunjungan(halaman) == f"sentra:kunjungan:{halaman}"


@pytest.mark.parametrize("halaman", [
    "",                  # batas bawah ditolak (0 karakter)
    "Beranda",           # mengandung huruf kapital
    "a b",               # mengandung spasi
    "x" * 33,            # batas atas ditolak (33 karakter)
    "beranda;FLUSHALL",  # potensi injeksi / karakter simbol terlarang
])
def test_kunci_untuk_nama_tidak_valid_ditolak(halaman):
    with pytest.raises(ValueError):
        kunci_kunjungan(halaman)


def test_post_menambah_satu(client):
    assert client.post("/kunjungan/beranda").get_json()["total"] == 1
    assert client.post("/kunjungan/beranda").get_json()["total"] == 2


def test_get_halaman_baru_bernilai_nol(client):
    r = client.get("/kunjungan/produk")
    assert r.status_code == 200
    assert r.get_json() == {"halaman": "produk", "total": 0}


def test_nama_halaman_tidak_valid_400(client):
    assert client.post("/kunjungan/Beranda").status_code == 400
