import unittest

from app.modules.module_1.base import AssetBase
from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset
from app.modules.module_1.implementations import CloudAsset, IoTDeviceAsset, AssetService
from app.modules.module_1.repository import AssetRepository


# Varlik olusturma testleri
class TestAssetCreation(unittest.TestCase):

    # Sunucu dogru bilgilerle olusuyor mu
    def test_create_server(self):
        server = ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu")
        self.assertEqual(server.asset_id, 1)
        self.assertEqual(server.name, "Web Sunucusu")
        self.assertEqual(server.os_name, "Ubuntu")
        self.assertEqual(server.asset_type(), "Sunucu")

    # Yeni olusan varligin durumu active mi
    def test_new_asset_is_active(self):
        pc = WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet")
        self.assertEqual(pc.status, "active")

    # Ana sinif dogrudan olusturulamiyor mu
    def test_base_class_cannot_be_created(self):
        with self.assertRaises(TypeError):
            AssetBase(1, "Deneme", "10.0.0.1", "Bilgi Islem", "low")

    # Bos ad verilince hata veriyor mu
    def test_empty_name(self):
        with self.assertRaises(ValueError):
            ServerAsset(1, "", "10.0.0.1", "Bilgi Islem", "low", "Ubuntu")

    # Gecersiz kritiklik verilince hata veriyor mu
    def test_invalid_criticality(self):
        with self.assertRaises(ValueError):
            ServerAsset(1, "Sunucu", "10.0.0.1", "Bilgi Islem", "cok yuksek", "Ubuntu")

    # Eksi numara verilince hata veriyor mu
    def test_negative_id(self):
        with self.assertRaises(ValueError):
            ServerAsset(-5, "Sunucu", "10.0.0.1", "Bilgi Islem", "low", "Ubuntu")

    # Port sayisi sifir olunca hata veriyor mu
    def test_zero_port_count(self):
        with self.assertRaises(ValueError):
            NetworkDeviceAsset(3, "Switch", "10.0.0.2", "Bilgi Islem", "medium", 0)

    # Aylik ucret eksi olunca hata veriyor mu
    def test_negative_monthly_cost(self):
        with self.assertRaises(ValueError):
            CloudAsset(4, "Bulut", "10.0.0.3", "Bilgi Islem", "low", "BulutA", -100)

    # Sifre durumu True ya da False degilse hata veriyor mu
    def test_invalid_password_flag(self):
        with self.assertRaises(ValueError):
            IoTDeviceAsset(5, "Kamera", "10.0.0.4", "Guvenlik", "low", "kamera", "evet")


# Gecersiz IP bicimi testleri
class TestInvalidIP(unittest.TestCase):

    # 3 parcali IP reddediliyor mu
    def test_ip_with_three_parts(self):
        with self.assertRaises(ValueError):
            ServerAsset(1, "Sunucu", "192.168.1", "Bilgi Islem", "low", "Ubuntu")

    # 255'ten buyuk sayi iceren IP reddediliyor mu
    def test_ip_with_big_number(self):
        with self.assertRaises(ValueError):
            ServerAsset(1, "Sunucu", "300.1.1.1", "Bilgi Islem", "low", "Ubuntu")

    # Harf iceren IP reddediliyor mu
    def test_ip_with_letters(self):
        with self.assertRaises(ValueError):
            ServerAsset(1, "Sunucu", "192.168.a.1", "Bilgi Islem", "low", "Ubuntu")

    # Sonradan yanlis IP verilince eski IP korunuyor mu
    def test_wrong_ip_keeps_old_value(self):
        server = ServerAsset(1, "Sunucu", "10.0.0.1", "Bilgi Islem", "low", "Ubuntu")
        with self.assertRaises(ValueError):
            server.ip_address = "abc"
        self.assertEqual(server.ip_address, "10.0.0.1")

    # Statik IP kontrol metodu dogru sonuc veriyor mu
    def test_is_valid_ip(self):
        self.assertTrue(AssetBase.is_valid_ip("8.8.8.8"))
        self.assertFalse(AssetBase.is_valid_ip("8.8.8"))
        self.assertFalse(AssetBase.is_valid_ip("8.8.8.256"))


# Izolasyon durumu testleri
class TestIsolation(unittest.TestCase):

    # Her testten once depo, servis ve bir sunucu hazirlar
    def setUp(self):
        self.repo = AssetRepository()
        self.service = AssetService(self.repo)
        self.server = ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu")
        self.service.add_asset(self.server)

    # Izole edilen varligin durumu isolated oluyor mu
    def test_isolate(self):
        self.service.isolate_asset(1)
        self.assertEqual(self.server.status, "isolated")

    # Geri alinan varlik tekrar active oluyor mu
    def test_restore(self):
        self.service.isolate_asset(1)
        self.service.restore_asset(1)
        self.assertEqual(self.server.status, "active")

    # Iki kez izole etmek hata veriyor mu
    def test_isolate_twice(self):
        self.service.isolate_asset(1)
        with self.assertRaises(ValueError):
            self.service.isolate_asset(1)

    # Izole olmayan varlik geri alinamiyor mu
    def test_restore_active_asset(self):
        with self.assertRaises(ValueError):
            self.service.restore_asset(1)

    # Kullanimdan kaldirilan varlik izole edilemiyor mu
    def test_isolate_retired_asset(self):
        self.service.retire_asset(1)
        with self.assertRaises(ValueError):
            self.service.isolate_asset(1)

    # Olmayan varligi izole etmek hata veriyor mu
    def test_isolate_missing_asset(self):
        with self.assertRaises(ValueError):
            self.service.isolate_asset(99)


# Depo (repository) testleri
class TestRepository(unittest.TestCase):

    # Her testten once uc varlikli bir depo hazirlar
    def setUp(self):
        self.repo = AssetRepository()
        self.server = ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu")
        self.pc = WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet")
        self.switch = NetworkDeviceAsset(3, "Ana Switch", "192.168.1.1", "Bilgi Islem", "medium", 24)
        self.repo.add(self.server)
        self.repo.add(self.pc)
        self.repo.add(self.switch)

    # Ekleme sonrasi sayi dogru mu
    def test_add(self):
        self.assertEqual(self.repo.count(), 3)

    # Ayni numara ile ekleme hata veriyor mu
    def test_add_same_id(self):
        with self.assertRaises(ValueError):
            self.repo.add(self.server)

    # Varlik olmayan bir sey eklenince hata veriyor mu
    def test_add_wrong_type(self):
        with self.assertRaises(TypeError):
            self.repo.add("sunucu")

    # Silme sonrasi varlik bulunamiyor mu
    def test_remove(self):
        self.repo.remove(2)
        self.assertEqual(self.repo.count(), 2)
        self.assertIsNone(self.repo.find_by_id(2))

    # Olmayan varligi silmek hata veriyor mu
    def test_remove_missing(self):
        with self.assertRaises(ValueError):
            self.repo.remove(50)

    # Numara ile dogru varlik bulunuyor mu
    def test_find_by_id(self):
        self.assertEqual(self.repo.find_by_id(3).name, "Ana Switch")

    # Kritiklige gore filtre dogru calisiyor mu
    def test_filter_by_criticality(self):
        result = self.repo.filter_by_criticality("high")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].name, "Web Sunucusu")

    # Duruma gore filtre dogru calisiyor mu
    def test_filter_by_status(self):
        self.server.status = "isolated"
        self.assertEqual(len(self.repo.filter_by_status("isolated")), 1)
        self.assertEqual(len(self.repo.filter_by_status("active")), 2)


# Servis ve risk puani testleri
class TestService(unittest.TestCase):

    # Her testten once servis ve varliklari hazirlar
    def setUp(self):
        self.repo = AssetRepository()
        self.service = AssetService(self.repo)
        self.service.add_asset(ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu"))
        self.service.add_asset(WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet"))
        self.service.add_asset(NetworkDeviceAsset(3, "Ana Switch", "192.168.1.1", "Bilgi Islem", "medium", 24))

    # Her varlik turu risk puanini kendine gore hesapliyor mu
    def test_risk_scores(self):
        self.assertEqual(self.repo.find_by_id(1).risk_score(), 30)
        self.assertEqual(self.repo.find_by_id(2).risk_score(), 5)
        self.assertEqual(self.repo.find_by_id(3).risk_score(), 18)

    # Toplam risk puani dogru mu
    def test_total_risk(self):
        self.assertEqual(self.service.total_risk(), 53)

    # Fabrika sifresi degisince akilli cihazin riski dusuyor mu
    def test_iot_risk_after_password_change(self):
        camera = IoTDeviceAsset(4, "Kamera", "192.168.1.50", "Guvenlik", "low", "kamera", True)
        self.assertEqual(camera.risk_score(), 14)
        camera.change_password()
        self.assertEqual(camera.risk_score(), 4)

    # Guncelleme sonrasi birim ve kritiklik degisiyor mu
    def test_update_asset(self):
        self.service.update_asset(2, "Insan Kaynaklari", "medium")
        pc = self.repo.find_by_id(2)
        self.assertEqual(pc.owner_unit, "Insan Kaynaklari")
        self.assertEqual(pc.risk_score(), 10)

    # Birime gore listeleme dogru mu
    def test_list_by_unit(self):
        self.assertEqual(len(self.service.list_by_unit("Bilgi Islem")), 2)
        self.assertEqual(len(self.service.list_by_unit("Muhasebe")), 1)

    # Kritik varliklar dogru listeleniyor mu
    def test_list_critical(self):
        result = self.service.list_critical()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].asset_id, 1)


# Sinif ve statik metot testleri
class TestClassAndStaticMethods(unittest.TestCase):

    # Yazidan sunucu olusturma dogru calisiyor mu
    def test_from_text(self):
        db = ServerAsset.from_text("7,DB Sunucusu,10.0.0.7,Bilgi Islem,high,Windows")
        self.assertEqual(db.asset_id, 7)
        self.assertEqual(db.os_name, "Windows")

    # Varlik sayaci her yeni varlikta artiyor mu
    def test_asset_count(self):
        before = AssetBase.get_asset_count()
        WorkstationAsset(8, "Deneme PC", "10.0.0.8", "Muhasebe", "low", "ayse")
        self.assertEqual(AssetBase.get_asset_count(), before + 1)

    # Kritiklik kontrol metodu dogru sonuc veriyor mu
    def test_is_valid_criticality(self):
        self.assertTrue(AssetBase.is_valid_criticality("medium"))
        self.assertFalse(AssetBase.is_valid_criticality("orta"))


if __name__ == "__main__":
    unittest.main()
