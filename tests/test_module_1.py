import json
import os
import unittest

from app.modules.module_1.base import AssetBase
from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset
from app.modules.module_1.implementations import CloudAsset, IoTDeviceAsset, AssetService
from app.modules.module_1.repository import AssetRepository
from app.modules.module_1.menu import AssetMenu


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
        self.assertFalse(AssetBase.is_valid_ip(12345))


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

    # Yanlis kritiklikle guncellemede birim de degismeden kaliyor mu
    def test_update_with_wrong_criticality(self):
        with self.assertRaises(ValueError):
            self.service.update_asset(2, "Insan Kaynaklari", "orta")
        self.assertEqual(self.repo.find_by_id(2).owner_unit, "Muhasebe")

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


# Ozel (dunder) metot testleri
class TestDunderMethods(unittest.TestCase):

    # Her testten once iki varlikli bir depo hazirlar
    def setUp(self):
        self.repo = AssetRepository()
        self.server = ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu")
        self.pc = WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet")
        self.repo.add(self.server)
        self.repo.add(self.pc)

    # str ile varlik dogru yaziya donusuyor mu
    def test_str(self):
        self.assertEqual(str(self.server), "1 - Web Sunucusu (Sunucu, active)")

    # Numarasi ayni olan varliklar esit sayiliyor mu
    def test_equal(self):
        other = ServerAsset(1, "Baska Ad", "10.0.0.1", "Muhasebe", "low", "Windows")
        self.assertTrue(self.server == other)
        self.assertFalse(self.server == self.pc)

    # Varlik baska bir seyle karsilastirilinca esit cikmiyor mu
    def test_equal_other_type(self):
        self.assertFalse(self.server == "sunucu")

    # Riski az olan varlik kucuk sayiliyor mu
    def test_less_than(self):
        self.assertTrue(self.pc < self.server)
        self.assertFalse(self.server < self.pc)

    # len depodaki varlik sayisini veriyor mu
    def test_len(self):
        self.assertEqual(len(self.repo), 2)

    # in ile varlik numarasi aranabiliyor mu
    def test_contains(self):
        self.assertTrue(1 in self.repo)
        self.assertFalse(5 in self.repo)


# Rapor ve yeni servis metodu testleri
class TestReports(unittest.TestCase):

    # Her testten once servis ve farkli turde varliklar hazirlar
    def setUp(self):
        self.repo = AssetRepository()
        self.service = AssetService(self.repo)
        self.service.add_asset(ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu"))
        self.service.add_asset(WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet"))
        self.service.add_asset(NetworkDeviceAsset(3, "Ana Switch", "192.168.1.1", "Bilgi Islem", "medium", 24))
        self.service.add_asset(IoTDeviceAsset(4, "Kamera", "192.168.1.50", "Guvenlik", "low", "kamera", True))

    # Risk seviyeleri puana gore dogru veriliyor mu
    def test_risk_level(self):
        self.assertEqual(self.repo.find_by_id(1).risk_level(), "yuksek")
        self.assertEqual(self.repo.find_by_id(3).risk_level(), "orta")
        self.assertEqual(self.repo.find_by_id(2).risk_level(), "dusuk")

    # En riskli varlik dogru bulunuyor mu
    def test_most_risky_asset(self):
        self.assertEqual(self.service.most_risky_asset().asset_id, 1)

    # Depo bossa en riskli varlik None mi
    def test_most_risky_empty(self):
        empty_service = AssetService(AssetRepository())
        self.assertIsNone(empty_service.most_risky_asset())

    # Risk siralamasi buyukten kucuge mi
    def test_sorted_by_risk(self):
        result = self.service.sorted_by_risk()
        self.assertEqual(result[0].asset_id, 1)
        self.assertEqual(result[-1].asset_id, 2)

    # Birimlere gore risk toplami dogru mu
    def test_risk_by_unit(self):
        result = self.service.risk_by_unit()
        self.assertEqual(result["Bilgi Islem"], 48)
        self.assertEqual(result["Muhasebe"], 5)

    # Turlere gore sayim dogru mu
    def test_count_by_type(self):
        result = self.service.count_by_type()
        self.assertEqual(result["Sunucu"], 1)
        self.assertEqual(result["Akilli Cihaz"], 1)

    # Fabrika sifreli cihazlar dogru listeleniyor mu
    def test_devices_with_default_password(self):
        self.assertEqual(len(self.service.devices_with_default_password()), 1)
        self.repo.find_by_id(4).change_password()
        self.assertEqual(len(self.service.devices_with_default_password()), 0)

    # Risk seviyesine gore listeleme dogru mu
    def test_list_by_risk_level(self):
        self.assertEqual(len(self.service.list_by_risk_level("yuksek")), 1)
        self.assertEqual(len(self.service.list_by_risk_level("orta")), 2)

    # Aktif varlik silinemiyor mu
    def test_delete_active_asset(self):
        with self.assertRaises(ValueError):
            self.service.delete_asset(2)

    # Kullanimdan kaldirilan varlik silinebiliyor mu
    def test_delete_retired_asset(self):
        self.service.retire_asset(2)
        self.service.delete_asset(2)
        self.assertFalse(2 in self.repo)

    # Aktiflik kontrolu dogru calisiyor mu
    def test_is_active(self):
        self.assertTrue(self.repo.find_by_id(1).is_active())
        self.service.isolate_asset(1)
        self.assertFalse(self.repo.find_by_id(1).is_active())


# Arama, sozluk ve dosyaya kaydetme testleri
class TestSearchAndExport(unittest.TestCase):

    # Her testten once servis ve varliklari hazirlar
    def setUp(self):
        self.repo = AssetRepository()
        self.service = AssetService(self.repo)
        self.server = ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu")
        self.cloud = CloudAsset(2, "Yedek Sunucusu", "172.16.0.4", "Bilgi Islem", "medium", "BulutA", 1500)
        self.pc = WorkstationAsset(3, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet")
        self.service.add_asset(self.server)
        self.service.add_asset(self.cloud)
        self.service.add_asset(self.pc)

    # Ad icinde arama buyuk kucuk harfe bakmadan calisiyor mu
    def test_search_by_name(self):
        self.assertEqual(len(self.repo.search_by_name("sunucu")), 2)
        self.assertEqual(len(self.repo.search_by_name("PC")), 1)
        self.assertEqual(len(self.repo.search_by_name("yazici")), 0)

    # Ture gore filtre dogru calisiyor mu
    def test_filter_by_type(self):
        self.assertEqual(len(self.repo.filter_by_type("Bulut Sunucusu")), 1)
        self.assertEqual(len(self.repo.filter_by_type("Ag Cihazi")), 0)

    # Birime gore depo filtresi dogru calisiyor mu
    def test_filter_by_unit(self):
        self.assertEqual(len(self.repo.filter_by_unit("Bilgi Islem")), 2)

    # Ortalama risk dogru hesaplaniyor mu, (30 + 14 + 5) / 3
    def test_average_risk(self):
        self.assertEqual(round(self.service.average_risk(), 2), 16.33)

    # Depo bossa ortalama risk 0 mi
    def test_average_risk_empty(self):
        self.assertEqual(AssetService(AssetRepository()).average_risk(), 0)

    # Aktif varlik sayisi dogru mu
    def test_count_active(self):
        self.service.isolate_asset(1)
        self.assertEqual(self.service.count_active(), 2)

    # Sunucu sozlugunde ortak bilgiler ve isletim sistemi var mi
    def test_server_to_dict(self):
        data = self.server.to_dict()
        self.assertEqual(data["name"], "Web Sunucusu")
        self.assertEqual(data["os_name"], "Ubuntu")
        self.assertEqual(data["risk"], 30)

    # Bulut sunucusu sozlugunde kendi bilgileri var mi
    def test_cloud_to_dict(self):
        data = self.cloud.to_dict()
        self.assertEqual(data["provider"], "BulutA")
        self.assertEqual(data["monthly_cost"], 1500)

    # Her tur sozluge farkli bilgi ekliyor mu
    def test_to_dict_is_different(self):
        self.assertTrue("username" in self.pc.to_dict())
        self.assertFalse("username" in self.server.to_dict())

    # JSON dosyasina butun varliklar yaziliyor mu
    def test_save_to_json(self):
        file_name = "test_varliklar.json"
        self.repo.save_to_json(file_name)
        with open(file_name, encoding="utf-8") as file:
            data = json.load(file)
        os.remove(file_name)
        self.assertEqual(len(data), 3)
        self.assertEqual(data[0]["type"], "Sunucu")


# Menudeki varlik olusturma testleri
class TestMenu(unittest.TestCase):

    # Her testten once bos bir menu hazirlar
    def setUp(self):
        self.menu = AssetMenu(AssetService(AssetRepository()))

    # 1 secilince sunucu olusuyor mu
    def test_build_server(self):
        asset = self.menu.build_asset(1, 1, "Sunucu", "10.0.0.1", "Bilgi Islem", "high", "Ubuntu")
        self.assertEqual(asset.asset_type(), "Sunucu")

    # 2 secilince bilgisayar olusuyor mu
    def test_build_workstation(self):
        asset = self.menu.build_asset(2, 2, "PC", "10.0.0.2", "Muhasebe", "low", "ayse")
        self.assertEqual(asset.username, "ayse")

    # 3 secilince ag cihazi olusuyor mu
    def test_build_network_device(self):
        asset = self.menu.build_asset(3, 3, "Switch", "10.0.0.3", "Bilgi Islem", "medium", 48)
        self.assertEqual(asset.port_count, 48)

    # 4 secilince bulut sunucusu olusuyor mu
    def test_build_cloud(self):
        asset = self.menu.build_asset(4, 4, "Bulut", "10.0.0.4", "Bilgi Islem", "low", "BulutB", 900)
        self.assertEqual(asset.yearly_cost(), 10800)

    # 5 secilince akilli cihaz olusuyor mu
    def test_build_iot(self):
        asset = self.menu.build_asset(5, 5, "Kamera", "10.0.0.5", "Guvenlik", "low", "kamera", False)
        self.assertEqual(asset.risk_score(), 4)

    # Olmayan tur secilince hata veriyor mu
    def test_build_wrong_choice(self):
        with self.assertRaises(ValueError):
            self.menu.build_asset(9, 6, "Deneme", "10.0.0.6", "Bilgi Islem", "low", "x")

    # Cikis secilince menu False donduruyor mu
    def test_exit_choice(self):
        self.assertFalse(self.menu.handle_choice(0))

    # Gecersiz secimde menu calismaya devam ediyor mu
    def test_wrong_menu_choice(self):
        self.assertTrue(self.menu.handle_choice(42))


# IP tekrari, toplu izolasyon ve maliyet testleri
class TestIpAndUnitRules(unittest.TestCase):

    # Her testten once servis ve varliklari hazirlar
    def setUp(self):
        self.repo = AssetRepository()
        self.service = AssetService(self.repo)
        self.service.add_asset(ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu"))
        self.service.add_asset(WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet"))
        self.service.add_asset(WorkstationAsset(3, "Muhasebe PC 2", "192.168.1.26", "Muhasebe", "low", "ayse"))
        self.service.add_asset(CloudAsset(4, "Bulut", "172.16.0.4", "Bilgi Islem", "low", "BulutA", 1000))

    # IP ile varlik bulunabiliyor mu
    def test_find_by_ip(self):
        self.assertEqual(self.repo.find_by_ip("192.168.1.25").asset_id, 2)
        self.assertIsNone(self.repo.find_by_ip("1.1.1.1"))

    # Ayni IP ile ikinci varlik eklenemiyor mu
    def test_same_ip_not_allowed(self):
        with self.assertRaises(ValueError):
            self.service.add_asset(ServerAsset(5, "Baska", "192.168.1.10", "Bilgi Islem", "low", "Ubuntu"))

    # IP degistirme calisiyor mu
    def test_change_ip(self):
        self.service.change_ip(2, "192.168.1.99")
        self.assertEqual(self.repo.find_by_id(2).ip_address, "192.168.1.99")

    # Baska varligin IP adresine gecilemiyor mu
    def test_change_ip_to_used_ip(self):
        with self.assertRaises(ValueError):
            self.service.change_ip(2, "192.168.1.26")

    # Birimdeki aktif varliklarin hepsi izole ediliyor mu
    def test_isolate_unit(self):
        self.assertEqual(self.service.isolate_unit("Muhasebe"), 2)
        self.assertEqual(self.repo.find_by_id(3).status, "isolated")
        self.assertEqual(self.repo.find_by_id(1).status, "active")

    # Bulut sunucularinin yillik ucreti dogru toplaniyor mu
    def test_total_cloud_cost(self):
        self.assertEqual(self.service.total_cloud_cost(), 12000)


if __name__ == "__main__":
    unittest.main()
