import json
import os
import unittest
from datetime import datetime

from app.modules.module_3.base import IncidentBase
from app.modules.module_3.implementations import MalwareIncident, PhishingIncident, UnauthorizedAccessIncident
from app.modules.module_3.implementations import DDoSIncident, DataLeakIncident, IncidentService
from app.modules.module_3.repository import IncidentRepository
from app.modules.module_3.menu import IncidentMenu


# Olay olusturma testleri
class TestIncidentCreation(unittest.TestCase):

    # Zararli yazilim olayi dogru bilgilerle olusuyor mu
    def test_create_malware(self):
        malware = MalwareIncident(1, 1, "Sunucuda virus bulundu", "a1b2c3")
        self.assertEqual(malware.incident_id, 1)
        self.assertEqual(malware.file_hash, "a1b2c3")
        self.assertEqual(malware.incident_type(), "Zararli Yazilim")

    # Yeni olayin durumu new ve kapanma zamani bos mu
    def test_new_incident_status(self):
        phishing = PhishingIncident(2, 2, "Sahte banka maili", "banka@sahte.com")
        self.assertEqual(phishing.status, "new")
        self.assertIsNone(phishing.closed_at)

    # Ana sinif dogrudan olusturulamiyor mu
    def test_base_class_cannot_be_created(self):
        with self.assertRaises(TypeError):
            IncidentBase(1, 1, "Deneme")

    # Bos aciklama hata veriyor mu
    def test_empty_description(self):
        with self.assertRaises(ValueError):
            MalwareIncident(1, 1, "   ", "a1b2c3")

    # Eksi olay numarasi hata veriyor mu
    def test_negative_id(self):
        with self.assertRaises(ValueError):
            MalwareIncident(-1, 1, "Virus", "a1b2c3")

    # @ isareti olmayan e-posta hata veriyor mu
    def test_invalid_email(self):
        with self.assertRaises(ValueError):
            PhishingIncident(2, 2, "Sahte mail", "bankasahte.com")

    # Yanlis kaynak IP hata veriyor mu
    def test_invalid_source_ip(self):
        with self.assertRaises(ValueError):
            UnauthorizedAccessIncident(3, 1, "Izinsiz giris", "10.0.99")

    # Sifir istek sayisi hata veriyor mu
    def test_zero_request_count(self):
        with self.assertRaises(ValueError):
            DDoSIncident(4, 1, "Asiri istek", 0)

    # Yeni olay turlerinin ozel metotlari dogru calisiyor mu
    def test_new_types(self):
        ddos = DDoSIncident(5, 1, "Asiri istek", 250000)
        leak = DataLeakIncident(6, 3, "Bilgi sizdi", 500)
        self.assertTrue(ddos.is_large_attack())
        self.assertFalse(leak.needs_report())


# Durum gecisi testleri
class TestStatusChange(unittest.TestCase):

    # Her testten once depo, servis ve bir olay hazirlar
    def setUp(self):
        self.repo = IncidentRepository()
        self.service = IncidentService(self.repo)
        self.malware = MalwareIncident(1, 1, "Sunucuda virus bulundu", "a1b2c3")
        self.service.create_incident(self.malware)

    # Olay sirayla ilerleyebiliyor mu
    def test_forward_change(self):
        self.service.update_status(1, "investigating")
        self.assertEqual(self.malware.status, "investigating")
        self.service.update_status(1, "contained")
        self.assertEqual(self.malware.status, "contained")

    # Olay geriye alinamiyor mu
    def test_backward_change(self):
        self.service.update_status(1, "contained")
        with self.assertRaises(ValueError):
            self.service.update_status(1, "investigating")

    # Kapanan olayin kapanma zamani kaydediliyor mu
    def test_close_sets_time(self):
        self.service.update_status(1, "closed")
        self.assertEqual(self.malware.status, "closed")
        self.assertIsNotNone(self.malware.closed_at)

    # Kapanmis olayin durumu degistirilemiyor mu
    def test_closed_cannot_change(self):
        self.service.update_status(1, "closed")
        with self.assertRaises(ValueError):
            self.service.update_status(1, "investigating")

    # Gecersiz durum adi hata veriyor mu
    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            self.malware.status = "bitti"

    # Gecis kontrol metodu dogru sonuc veriyor mu
    def test_can_change_to(self):
        self.assertTrue(self.malware.can_change_to("investigating"))
        self.assertFalse(self.malware.can_change_to("new"))
        self.assertFalse(self.malware.can_change_to("bitti"))


# Oncelik hesabi testleri
class TestPriority(unittest.TestCase):

    # Her testten once servis ve iki olay hazirlar
    def setUp(self):
        self.repo = IncidentRepository()
        self.service = IncidentService(self.repo)
        self.service.create_incident(MalwareIncident(1, 1, "Virus", "a1b2c3"))
        self.service.create_incident(PhishingIncident(2, 2, "Sahte mail", "banka@sahte.com"))

    # Her olay turu kendi baslangic onceligini veriyor mu
    def test_base_priority(self):
        self.assertEqual(self.repo.find_by_id(1).priority, 3)
        self.assertEqual(self.repo.find_by_id(2).priority, 2)

    # Kritikligi high olan varlikta oncelik 2 artiyor mu
    def test_priority_high_asset(self):
        self.assertEqual(self.service.calculate_priority(1, "high"), 5)

    # Kritikligi medium olan varlikta oncelik 1 artiyor mu
    def test_priority_medium_asset(self):
        self.assertEqual(self.service.calculate_priority(2, "medium"), 3)

    # Kritikligi low olan varlikta oncelik degismiyor mu
    def test_priority_low_asset(self):
        self.assertEqual(self.service.calculate_priority(2, "low"), 2)

    # Yanlis kritiklik yazilinca hata veriyor mu
    def test_priority_wrong_criticality(self):
        with self.assertRaises(ValueError):
            self.service.calculate_priority(1, "cok yuksek")

    # Kapanmis olayin onceligi yeniden hesaplanamiyor mu
    def test_priority_closed_incident(self):
        self.service.update_status(1, "closed")
        with self.assertRaises(ValueError):
            self.service.calculate_priority(1, "high")

    # 1-5 disindaki oncelik reddediliyor mu
    def test_invalid_priority(self):
        with self.assertRaises(ValueError):
            self.repo.find_by_id(1).priority = 9


# Depo (repository) testleri
class TestRepository(unittest.TestCase):

    # Her testten once uc olayli bir depo hazirlar
    def setUp(self):
        self.repo = IncidentRepository()
        self.malware = MalwareIncident(1, 1, "Virus", "a1b2c3")
        self.phishing = PhishingIncident(2, 2, "Sahte mail", "banka@sahte.com")
        self.access = UnauthorizedAccessIncident(3, 1, "Izinsiz giris", "10.0.0.99")
        self.repo.add(self.malware)
        self.repo.add(self.phishing)
        self.repo.add(self.access)

    # Ekleme sonrasi sayi dogru mu
    def test_add(self):
        self.assertEqual(self.repo.count(), 3)

    # Ayni numara ile ekleme hata veriyor mu
    def test_add_same_id(self):
        with self.assertRaises(ValueError):
            self.repo.add(self.malware)

    # Olay olmayan bir sey eklenince hata veriyor mu
    def test_add_wrong_type(self):
        with self.assertRaises(TypeError):
            self.repo.add("virus")

    # Silme sonrasi olay bulunamiyor mu
    def test_remove(self):
        self.repo.remove(1)
        self.assertEqual(self.repo.count(), 2)
        self.assertIsNone(self.repo.find_by_id(1))

    # Olmayan olayi silmek hata veriyor mu
    def test_remove_missing(self):
        with self.assertRaises(ValueError):
            self.repo.remove(40)

    # Numara ile dogru olay bulunuyor mu
    def test_find_by_id(self):
        self.assertEqual(self.repo.find_by_id(2).description, "Sahte mail")

    # Duruma gore filtre dogru calisiyor mu
    def test_filter_by_status(self):
        self.phishing.close()
        self.assertEqual(len(self.repo.filter_by_status("closed")), 1)
        self.assertEqual(len(self.repo.filter_by_status("new")), 2)

    # Oncelige gore filtre dogru calisiyor mu
    def test_filter_by_priority(self):
        self.assertEqual(len(self.repo.filter_by_priority(3)), 2)
        self.assertEqual(len(self.repo.filter_by_priority(2)), 1)


# Istatistik ve kapanma suresi testleri
class TestStatistics(unittest.TestCase):

    # Her testten once servis ve olaylari hazirlar
    def setUp(self):
        self.repo = IncidentRepository()
        self.service = IncidentService(self.repo)
        self.malware = MalwareIncident(1, 1, "Virus", "a1b2c3")
        self.phishing = PhishingIncident(2, 2, "Sahte mail", "banka@sahte.com")
        self.phishing2 = PhishingIncident(3, 2, "Sahte kargo maili", "kargo@sahte.com")
        self.service.create_incident(self.malware)
        self.service.create_incident(self.phishing)
        self.service.create_incident(self.phishing2)

    # Turlere gore sayilar dogru mu
    def test_type_statistics(self):
        stats = self.service.type_statistics()
        self.assertEqual(stats["Oltalama"], 2)
        self.assertEqual(stats["Zararli Yazilim"], 1)

    # Acik olaylar dogru listeleniyor mu
    def test_list_open(self):
        self.service.update_status(2, "closed")
        self.assertEqual(len(self.service.list_open()), 2)

    # Ortalama kapanma suresi dogru hesaplaniyor mu
    def test_average_close_time(self):
        self.malware.opened_at = datetime(2026, 12, 1, 9, 0)
        self.malware.closed_at = datetime(2026, 12, 1, 13, 0)
        self.phishing.opened_at = datetime(2026, 12, 1, 10, 0)
        self.phishing.closed_at = datetime(2026, 12, 1, 12, 0)
        self.assertEqual(self.service.average_close_time(), 3.0)

    # Hic kapanan olay yoksa ortalama 0 mi
    def test_average_with_no_closed(self):
        self.assertEqual(self.service.average_close_time(), 0)

    # Kapanma zamani acilmadan once olamiyor mu
    def test_close_before_open(self):
        self.malware.opened_at = datetime(2026, 12, 1, 9, 0)
        with self.assertRaises(ValueError):
            self.malware.closed_at = datetime(2026, 11, 30, 9, 0)


# Sinif ve statik metot testleri
class TestClassAndStaticMethods(unittest.TestCase):

    # Yazidan oltalama olayi olusturma dogru calisiyor mu
    def test_from_text(self):
        cargo = PhishingIncident.from_text("4,2,Sahte kargo maili,kargo@sahte.com")
        self.assertEqual(cargo.incident_id, 4)
        self.assertEqual(cargo.sender_email, "kargo@sahte.com")

    # Olay sayaci her yeni olayda artiyor mu
    def test_incident_count(self):
        before = IncidentBase.get_incident_count()
        DataLeakIncident(9, 1, "Bilgi sizdi", 100)
        self.assertEqual(IncidentBase.get_incident_count(), before + 1)

    # Iki tarih arasindaki saat dogru hesaplaniyor mu
    def test_hours_between(self):
        start = datetime(2026, 12, 1, 8, 0)
        end = datetime(2026, 12, 1, 14, 30)
        self.assertEqual(IncidentBase.hours_between(start, end), 6.5)


# Ozel (dunder) metot testleri
class TestDunderMethods(unittest.TestCase):

    # Her testten once iki olayli bir depo hazirlar
    def setUp(self):
        self.repo = IncidentRepository()
        self.malware = MalwareIncident(1, 1, "Virus", "a1b2c3")
        self.phishing = PhishingIncident(2, 2, "Sahte mail", "banka@sahte.com")
        self.repo.add(self.malware)
        self.repo.add(self.phishing)

    # str ile olay dogru yaziya donusuyor mu
    def test_str(self):
        self.assertEqual(str(self.malware), "1 - Virus (Zararli Yazilim, new)")

    # Numarasi ayni olan olaylar esit sayiliyor mu
    def test_equal(self):
        other = MalwareIncident(1, 5, "Baska virus", "zzz")
        self.assertTrue(self.malware == other)
        self.assertFalse(self.malware == self.phishing)

    # Olay baska bir seyle karsilastirilinca esit cikmiyor mu
    def test_equal_other_type(self):
        self.assertFalse(self.malware == "virus")

    # Onceligi dusuk olan olay kucuk sayiliyor mu
    def test_less_than(self):
        self.assertTrue(self.phishing < self.malware)
        self.assertFalse(self.malware < self.phishing)

    # len depodaki olay sayisini veriyor mu
    def test_len(self):
        self.assertEqual(len(self.repo), 2)

    # in ile olay numarasi aranabiliyor mu
    def test_contains(self):
        self.assertTrue(2 in self.repo)
        self.assertFalse(7 in self.repo)


# Rapor ve yeni servis metodu testleri
class TestReports(unittest.TestCase):

    # Her testten once servis ve farkli turde olaylar hazirlar
    def setUp(self):
        self.repo = IncidentRepository()
        self.service = IncidentService(self.repo)
        self.malware = MalwareIncident(1, 1, "Virus", "a1b2c3")
        self.phishing = PhishingIncident(2, 2, "Sahte mail", "banka@sahte.com")
        self.ddos = DDoSIncident(3, 1, "Asiri istek", 5000)
        self.service.create_incident(self.malware)
        self.service.create_incident(self.phishing)
        self.service.create_incident(self.ddos)

    # Oncelik yazisi dogru veriliyor mu
    def test_priority_text(self):
        self.assertEqual(self.malware.priority_text(), "yuksek")
        self.assertEqual(self.phishing.priority_text(), "orta")
        self.malware.priority = 5
        self.assertEqual(self.malware.priority_text(), "acil")

    # Oncelik yukseltme 1 artiriyor mu
    def test_escalate(self):
        self.service.escalate(2)
        self.assertEqual(self.phishing.priority, 3)

    # Oncelik 5'ten yukari cikamiyor mu
    def test_escalate_max(self):
        self.malware.priority = 5
        with self.assertRaises(ValueError):
            self.service.escalate(1)

    # Kapanmis olayin onceligi yukseltilemiyor mu
    def test_escalate_closed(self):
        self.service.update_status(2, "closed")
        with self.assertRaises(ValueError):
            self.service.escalate(2)

    # Varliga gore olaylar dogru listeleniyor mu
    def test_incidents_by_asset(self):
        self.assertEqual(len(self.service.incidents_by_asset(1)), 2)
        self.assertEqual(len(self.service.incidents_by_asset(2)), 1)

    # Oncelik siralamasi buyukten kucuge mi
    def test_sorted_by_priority(self):
        result = self.service.sorted_by_priority()
        self.assertEqual(result[0].incident_id, 1)

    # En acil acik olay dogru bulunuyor mu
    def test_most_urgent_open(self):
        self.assertEqual(self.service.most_urgent_open().incident_id, 1)
        self.service.update_status(1, "closed")
        self.assertNotEqual(self.service.most_urgent_open().incident_id, 1)

    # Acik olay yoksa en acil olay None mi
    def test_most_urgent_empty(self):
        empty_service = IncidentService(IncidentRepository())
        self.assertIsNone(empty_service.most_urgent_open())

    # En uzun suren olay dogru bulunuyor mu
    def test_longest_incident(self):
        self.malware.opened_at = datetime(2026, 12, 1, 9, 0)
        self.malware.closed_at = datetime(2026, 12, 1, 19, 0)
        self.phishing.opened_at = datetime(2026, 12, 1, 9, 0)
        self.phishing.closed_at = datetime(2026, 12, 1, 10, 0)
        self.assertEqual(self.service.longest_incident().incident_id, 1)

    # Hic kapanan olay yoksa en uzun olay None mi
    def test_longest_none(self):
        self.assertIsNone(self.service.longest_incident())

    # Durumlara gore sayim dogru mu
    def test_status_summary(self):
        self.service.update_status(3, "investigating")
        result = self.service.status_summary()
        self.assertEqual(result["new"], 2)
        self.assertEqual(result["investigating"], 1)
        self.assertEqual(result["closed"], 0)

    # Acik olay silinemiyor mu
    def test_delete_open_incident(self):
        with self.assertRaises(ValueError):
            self.service.delete_incident(1)

    # Kapanmis olay silinebiliyor mu
    def test_delete_closed_incident(self):
        self.service.update_status(2, "closed")
        self.service.delete_incident(2)
        self.assertFalse(2 in self.repo)


# Arama, sozluk ve dosyaya kaydetme testleri
class TestSearchAndExport(unittest.TestCase):

    # Her testten once servis ve olaylari hazirlar
    def setUp(self):
        self.repo = IncidentRepository()
        self.service = IncidentService(self.repo)
        self.malware = MalwareIncident(1, 1, "Sunucuda virus bulundu", "a1b2c3")
        self.phishing = PhishingIncident(2, 2, "Sahte banka maili", "banka@sahte.com")
        self.leak = DataLeakIncident(3, 1, "Musteri bilgileri sizdi", 5000)
        self.service.create_incident(self.malware)
        self.service.create_incident(self.phishing)
        self.service.create_incident(self.leak)

    # Aciklama icinde arama buyuk kucuk harfe bakmadan calisiyor mu
    def test_search_by_description(self):
        self.assertEqual(len(self.repo.search_by_description("VIRUS")), 1)
        self.assertEqual(len(self.repo.search_by_description("sahte")), 1)
        self.assertEqual(len(self.repo.search_by_description("yangin")), 0)

    # Ture gore filtre dogru calisiyor mu
    def test_filter_by_type(self):
        self.assertEqual(len(self.repo.filter_by_type("Veri Sizintisi")), 1)
        self.assertEqual(len(self.repo.filter_by_type("Servis Engelleme")), 0)

    # Varliga gore depo filtresi dogru calisiyor mu
    def test_filter_by_asset(self):
        self.assertEqual(len(self.repo.filter_by_asset(1)), 2)

    # Ortalama oncelik dogru hesaplaniyor mu, (3 + 2 + 3) / 3
    def test_average_priority(self):
        self.assertEqual(round(self.service.average_priority(), 2), 2.67)

    # Depo bossa ortalama oncelik 0 mi
    def test_average_priority_empty(self):
        self.assertEqual(IncidentService(IncidentRepository()).average_priority(), 0)

    # Acil olaylar listesi dogru mu
    def test_list_urgent(self):
        self.assertEqual(len(self.service.list_urgent()), 0)
        self.service.escalate(3)
        self.assertEqual(len(self.service.list_urgent()), 1)

    # Zararli yazilim sozlugunde ortak bilgiler ve dosya ozeti var mi
    def test_malware_to_dict(self):
        data = self.malware.to_dict()
        self.assertEqual(data["type"], "Zararli Yazilim")
        self.assertEqual(data["file_hash"], "a1b2c3")
        self.assertIsNone(data["closed_at"])

    # Kapanan olayin sozlugunde kapanma zamani yaziyor mu
    def test_closed_to_dict(self):
        self.malware.opened_at = datetime(2026, 12, 1, 9, 0)
        self.malware.closed_at = datetime(2026, 12, 1, 13, 30)
        self.assertEqual(self.malware.to_dict()["closed_at"], "01.12.2026 13:30")

    # Her tur sozluge farkli bilgi ekliyor mu
    def test_to_dict_is_different(self):
        self.assertTrue("sender_email" in self.phishing.to_dict())
        self.assertFalse("sender_email" in self.leak.to_dict())

    # Tarih yazisi dogru olusuyor mu
    def test_date_to_text(self):
        self.assertEqual(IncidentBase.date_to_text(datetime(2026, 12, 10, 8, 5)), "10.12.2026 08:05")
        self.assertIsNone(IncidentBase.date_to_text(None))

    # JSON dosyasina butun olaylar yaziliyor mu
    def test_save_to_json(self):
        file_name = "test_olaylar.json"
        self.repo.save_to_json(file_name)
        with open(file_name, encoding="utf-8") as file:
            data = json.load(file)
        os.remove(file_name)
        self.assertEqual(len(data), 3)
        self.assertEqual(data[1]["sender_email"], "banka@sahte.com")


# Menudeki olay olusturma testleri
class TestMenu(unittest.TestCase):

    # Her testten once bos bir menu hazirlar
    def setUp(self):
        self.menu = IncidentMenu(IncidentService(IncidentRepository()))

    # 1 secilince zararli yazilim olayi olusuyor mu
    def test_build_malware(self):
        incident = self.menu.build_incident(1, 1, 1, "Virus", "abc")
        self.assertEqual(incident.incident_type(), "Zararli Yazilim")

    # 2 secilince oltalama olayi olusuyor mu
    def test_build_phishing(self):
        incident = self.menu.build_incident(2, 2, 1, "Sahte mail", "a@b.com")
        self.assertEqual(incident.sender_email, "a@b.com")

    # 3 secilince izinsiz giris olayi olusuyor mu
    def test_build_access(self):
        incident = self.menu.build_incident(3, 3, 1, "Izinsiz giris", "10.0.0.9")
        self.assertEqual(incident.source_ip, "10.0.0.9")

    # 4 secilince servis engelleme olayi olusuyor mu
    def test_build_ddos(self):
        incident = self.menu.build_incident(4, 4, 1, "Asiri istek", 200000)
        self.assertTrue(incident.is_large_attack())

    # 5 secilince veri sizintisi olayi olusuyor mu
    def test_build_leak(self):
        incident = self.menu.build_incident(5, 5, 1, "Sizinti", 10)
        self.assertEqual(incident.priority, 3)

    # Olmayan tur secilince hata veriyor mu
    def test_build_wrong_choice(self):
        with self.assertRaises(ValueError):
            self.menu.build_incident(8, 6, 1, "Deneme", "x")

    # Cikis secilince menu False donduruyor mu
    def test_exit_choice(self):
        self.assertFalse(self.menu.handle_choice(0))

    # Gecersiz secimde menu calismaya devam ediyor mu
    def test_wrong_menu_choice(self):
        self.assertTrue(self.menu.handle_choice(42))


if __name__ == "__main__":
    unittest.main()
