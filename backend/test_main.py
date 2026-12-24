import sqlite3
import pytest
import main


@pytest.fixture
def bos_vt(tmp_path, monkeypatch):
    """Her test için boş, geçici bir veritabanı."""
    yol = str(tmp_path / "test.db")
    monkeypatch.setattr(main, "VT_DOSYA", yol)
    main.tablo_olustur()
    return yol


def satirlari_oku(yol):
    with sqlite3.connect(yol) as vt:
        return vt.execute(
            "SELECT cihaz, sicaklik, ivme_x, ivme_y, ivme_z, hata FROM olcum"
        ).fetchall()


def test_saglam_satir_ivme_ile_yazilir(bos_vt):
    satir = '{"cihaz":"nucleo-1","sicaklik":29.8,"ivme":{"x":21,"y":-12,"z":1036}}'
    assert main.olcum_kaydet(satir) is True
    assert satirlari_oku(bos_vt) == [("nucleo-1", 29.8, 21, -12, 1036, None)]


def test_hata_satiri_ivmesiz_yazilir(bos_vt):
    satir = '{"cihaz":"nucleo-1","sicaklik":29.8,"hata":"mpu6050"}'
    assert main.olcum_kaydet(satir) is True
    assert satirlari_oku(bos_vt) == [("nucleo-1", 29.8, None, None, None, "mpu6050")]


def test_bozuk_satir_yazilmaz(bos_vt):
    assert main.olcum_kaydet('{"cihaz":"nuc') is False
    assert satirlari_oku(bos_vt) == []