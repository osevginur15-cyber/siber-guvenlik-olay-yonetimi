from app.modules.module_3.implementations import MalwareIncident, PhishingIncident, UnauthorizedAccessIncident, IncidentService
from app.modules.module_3.repository import IncidentRepository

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
