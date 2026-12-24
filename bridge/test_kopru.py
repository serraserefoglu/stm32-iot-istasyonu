import pytest
from kopru import satir_coz


# Geçerli satırlar: sözlük dönmeli
@pytest.mark.parametrize("satir", [
    # sensör sağlam
    '{"cihaz":"nucleo-1","sicaklik":29.8,"ivme":{"x":21,"y":-12,"z":1036}}',
    # sensör hatası (GER-2)
    '{"cihaz":"nucleo-1","sicaklik":29.8,"hata":"mpu6050"}',
])
def test_gecerli_satir_sozluk_doner(satir):
    sonuc = satir_coz(satir)
    assert sonuc is not None
    assert "cihaz" in sonuc


# Geçersiz satırlar: None dönmeli (GER-3)
@pytest.mark.parametrize("satir", [
    # reset sonrası gelen JSON olmayan satır
    "WHO_AM_I: 0x72  durum: 0",
    # yarım kesilmiş satır
    '{"cihaz":"nucleo-1","sicak',
    # bozuk bayt (decode sonrası � işareti)
    '{"cihaz":"nuc\ufffdleo-1"',
])
def test_gecersiz_satir_none_doner(satir):
    assert satir_coz(satir) is None