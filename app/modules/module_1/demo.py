from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset, AssetService
from app.modules.module_1.repository import AssetRepository

# Ornek varliklar olusturuluyor
server = ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu")
pc = WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet")
switch = NetworkDeviceAsset(3, "Ana Switch", "192.168.1.1", "Bilgi Islem", "medium", 24)

# Hepsi ayni listede, her biri kendi turunu ve riskini hesapliyor
assets = [server, pc, switch]
for asset in assets:
    asset.show_info()

# Kritikligi degistirince risk puani da degisiyor
print("--- kritiklik degisti ---")
pc.criticality = "high"
pc.show_info()

# Yanlis IP adresi denemesi
print("--- hatali deneme ---")
try:
    yanlis = ServerAsset(4, "Test Sunucu", "300.1.1.1", "Bilgi Islem", "low", "Windows")
except ValueError as hata:
    print("Hata:", hata)

# Yanlis kritiklik denemesi
try:
    server.criticality = "cok yuksek"
except ValueError as hata:
    print("Hata:", hata)

# Varliklari depoya ekliyoruz
print("--- depo ---")
repo = AssetRepository()
repo.add(server)
repo.add(pc)
repo.add(switch)
print("Depodaki varlik sayisi:", repo.count())

# Numara ile varlik arama
found = repo.find_by_id(3)
print("3 numarali varlik:", found.name)

# Kritikligi yuksek olan varliklar
print("Kritikligi high olanlar:")
for asset in repo.filter_by_criticality("high"):
    print("  ", asset.name)

# Aktif durumdaki varliklar
print("Aktif olanlar:")
for asset in repo.filter_by_status("active"):
    print("  ", asset.name)

# Ayni numarayla tekrar ekleme denemesi
try:
    repo.add(server)
except ValueError as hata:
    print("Hata:", hata)

# Bir varligi silip sayiya tekrar bakiyoruz
repo.remove(2)
print("Silme sonrasi varlik sayisi:", repo.count())

# Servis ile islemler yapiyoruz
print("--- servis ---")
service = AssetService(repo)
service.add_asset(pc)
service.update_asset(2, "Insan Kaynaklari", "medium")
pc.show_info()

# Sunucuyu izole edip geri aliyoruz
service.isolate_asset(1)
print("Sunucunun durumu:", server.status)
service.restore_asset(1)

# Ayni varligi iki kez izole etme denemesi
service.isolate_asset(3)
try:
    service.isolate_asset(3)
except ValueError as hata:
    print("Hata:", hata)

# Bilgi Islem birimine ait varliklar
print("Bilgi Islem birimindekiler:")
for asset in service.list_by_unit("Bilgi Islem"):
    print("  ", asset.name)

# Kritik varliklar ve toplam risk
print("Kritik varliklar:")
for asset in service.list_critical():
    print("  ", asset.name)
print("Toplam risk puani:", service.total_risk())
