from app.modules.module_3.implementations import MalwareIncident, PhishingIncident, UnauthorizedAccessIncident, IncidentService
from app.modules.module_3.implementations import DDoSIncident, DataLeakIncident
from app.modules.module_3.repository import IncidentRepository
from app.modules.module_3.base import IncidentBase
from datetime import datetime

# Ornek olaylar olusturuluyor
malware = MalwareIncident(1, 1, "Sunucuda virus bulundu", "a1b2c3")
phishing = PhishingIncident(2, 2, "Sahte banka maili", "banka@sahte.com")
access = UnauthorizedAccessIncident(3, 1, "Gece yarisi izinsiz giris", "10.0.0.99")

# Hepsi ayni listede, her biri kendi turunu ve onceligini veriyor
incidents = [malware, phishing, access]
for incident in incidents:
    incident.show_info()

# Olayi incelemeye aliyoruz
print("--- durum degisti ---")
malware.status = "investigating"
malware.show_info()

# Bir olayi kapatip tekrar bakiyoruz
phishing.close()
phishing.show_info()

# Yanlis durum denemesi
print("--- hatali deneme ---")
try:
    access.status = "bitti"
except ValueError as hata:
    print("Hata:", hata)

# Bos aciklama denemesi
try:
    bos = MalwareIncident(4, 2, "", "x9y8")
except ValueError as hata:
    print("Hata:", hata)

# Olaylari depoya ekliyoruz
print("--- depo ---")
repo = IncidentRepository()
repo.add(malware)
repo.add(phishing)
repo.add(access)
print("Depodaki olay sayisi:", repo.count())

# Numara ile olay arama
found = repo.find_by_id(1)
print("1 numarali olay:", found.description)

# Henuz yeni olan olaylar
print("Durumu new olanlar:")
for incident in repo.filter_by_status("new"):
    print("  ", incident.description)

# Onceligi 3 olan olaylar
print("Onceligi 3 olanlar:")
for incident in repo.filter_by_priority(3):
    print("  ", incident.description)

# Olmayan bir olayi silme denemesi
try:
    repo.remove(10)
except ValueError as hata:
    print("Hata:", hata)

# Bir olayi silip sayiya tekrar bakiyoruz
repo.remove(2)
print("Silme sonrasi olay sayisi:", repo.count())

# Servis ile islemler yapiyoruz
print("--- servis ---")
service = IncidentService(repo)
service.create_incident(phishing)
service.update_status(3, "investigating")
service.update_status(1, "contained")

# Kapanmis olayin durumunu degistirme denemesi
try:
    service.update_status(2, "new")
except ValueError as hata:
    print("Hata:", hata)

# Varligin kritikligine gore oncelik hesabi
print("1 numarali olay (varlik high):", service.calculate_priority(1, "high"))
print("3 numarali olay (varlik low):", service.calculate_priority(3, "low"))

# Acik olaylar
print("Acik olaylar:")
for incident in service.list_open():
    print("  ", incident.description, "-", incident.status)

# Olay turlerine gore sayilar
print("Olay istatistigi:")
stats = service.type_statistics()
for name in stats:
    print("  ", name, ":", stats[name])

# Yazidan yeni oltalama olayi olusturma (classmethod)
print("--- class ve static metotlar ---")
cargo = PhishingIncident.from_text("4,2,Sahte kargo maili,kargo@sahte.com")
service.create_incident(cargo)
cargo.show_info()

# Simdiye kadar olusturulan olay sayisi (classmethod)
print("Olusturulan olay sayisi:", IncidentBase.get_incident_count())

# Durum kontrolu (staticmethod)
print("contained dogru mu?", IncidentBase.is_valid_status("contained"))
print("bitti dogru mu?", IncidentBase.is_valid_status("bitti"))

# Ornek olsun diye acilma ve kapanma saatlerini elle veriyoruz
service.update_status(1, "closed")
malware.opened_at = datetime(2026, 12, 7, 9, 0)
malware.closed_at = datetime(2026, 12, 7, 13, 0)
phishing.opened_at = datetime(2026, 12, 7, 10, 0)
phishing.closed_at = datetime(2026, 12, 7, 12, 0)
print("Virus olayi", malware.close_hours(), "saatte kapandi")
print("Oltalama olayi", phishing.close_hours(), "saatte kapandi")
print("Ortalama kapanma suresi:", service.average_close_time(), "saat")

# Yeni olay turleri
print("--- yeni olay turleri ---")
ddos = DDoSIncident(5, 1, "Web sitesine asiri istek", 250000)
leak = DataLeakIncident(6, 3, "Musteri bilgileri sizdi", 5000)
service.create_incident(ddos)
service.create_incident(leak)
ddos.show_info()
leak.show_info()
print("Buyuk saldiri mi?", ddos.is_large_attack())
print("Yetkililere bildirilmeli mi?", leak.needs_report())

# Butun olaylar, her biri kendi bilgisini yaziyor (cok bicimlilik)
print("--- tum olaylar ---")
for incident in repo.get_all():
    incident.show_info()

# Yeni turlerle birlikte istatistik
print("Olay istatistigi:")
stats = service.type_statistics()
for name in stats:
    print("  ", name, ":", stats[name])

# Ozel (dunder) metotlar
print("--- dunder metotlar ---")
print(malware)
print("Depoda kac olay var:", len(repo))
print("3 numarali olay depoda mi?", 3 in repo)
print("9 numarali olay depoda mi?", 9 in repo)
print("Depodaki 1 numara ile virus olayi ayni mi?", repo.find_by_id(1) == malware)
print("DDoS olayi sizintidan daha az oncelikli mi?", ddos < leak)

# Onceligi yukseltme
service.escalate(5)
try:
    service.escalate(1)
except ValueError as hata:
    print("Hata:", hata)

# Raporlar ve ozetler
print("--- raporlar ---")
print("1 numarali varliktaki olaylar:")
for incident in service.incidents_by_asset(1):
    print("  ", incident)
print("En acil acik olay:", service.most_urgent_open())
print("En uzun suren olay:", service.longest_incident())
print("Durumlara gore olay sayisi:")
summary = service.status_summary()
for status in summary:
    print("  ", status, ":", summary[status])

# Acik olay silinemez, sadece kapanmis olay silinir
try:
    service.delete_incident(4)
except ValueError as hata:
    print("Hata:", hata)
service.delete_incident(2)

# Son rapor
service.print_report()

# Arama, ture gore filtre ve ortalama oncelik
print("--- arama ve ozet ---")
print("Aciklamasinda 'sahte' gecenler:")
for incident in repo.search_by_description("sahte"):
    print("  ", incident)
print("Veri sizintisi olaylari:")
for incident in repo.filter_by_type("Veri Sizintisi"):
    print("  ", incident)
print("Ortalama oncelik:", round(service.average_priority(), 2))
service.escalate(6)
print("Acil (oncelik 4-5) acik olaylar:")
for incident in service.list_urgent():
    print("  ", incident)

# Her olay turu sozluge kendi ozel bilgisini de ekliyor (cok bicimlilik)
print("--- sozluk hali ---")
print(malware.to_dict())
print(leak.to_dict())

# Butun olaylari JSON dosyasina kaydetme
service.export_incidents("olaylar.json")
