from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset, AssetService
from app.modules.module_1.implementations import CloudAsset, IoTDeviceAsset
from app.modules.module_1.repository import AssetRepository
from app.modules.module_1.base import AssetBase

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

# Yazidan yeni sunucu olusturma (classmethod)
print("--- class ve static metotlar ---")
db = ServerAsset.from_text("4,Veritabani Sunucusu,192.168.1.20,Bilgi Islem,high,Windows")
service.add_asset(db)
db.show_info()

# Simdiye kadar olusturulan varlik sayisi (classmethod)
print("Olusturulan varlik sayisi:", AssetBase.get_asset_count())

# IP ve kritiklik kontrolu (staticmethod)
print("10.0.0.5 dogru mu?", AssetBase.is_valid_ip("10.0.0.5"))
print("10.0.5 dogru mu?", AssetBase.is_valid_ip("10.0.5"))
print("medium dogru mu?", AssetBase.is_valid_criticality("medium"))
print("orta dogru mu?", AssetBase.is_valid_criticality("orta"))

# Yeni varlik turleri
print("--- yeni varlik turleri ---")
cloud = CloudAsset(5, "Yedekleme Sunucusu", "172.16.0.4", "Bilgi Islem", "medium", "BulutA", 1500)
camera = IoTDeviceAsset(6, "Giris Kamerasi", "192.168.1.50", "Guvenlik", "low", "kamera", True)
service.add_asset(cloud)
service.add_asset(camera)
cloud.show_info()
camera.show_info()
print("Bulut sunucusunun yillik ucreti:", cloud.yearly_cost(), "TL")

# Kameranin sifresi degisince risk dusuyor
camera.change_password()
camera.show_info()

# Butun varliklar, her biri kendi bilgisini yaziyor (cok bicimlilik)
print("--- tum varliklar ---")
for asset in repo.get_all():
    asset.show_info()
print("Toplam risk puani:", service.total_risk())

# Ozel (dunder) metotlar
print("--- dunder metotlar ---")
print(server)
print("Depoda kac varlik var:", len(repo))
print("4 numarali varlik depoda mi?", 4 in repo)
print("9 numarali varlik depoda mi?", 9 in repo)
print("Depodaki 1 numara ile sunucu ayni mi?", repo.find_by_id(1) == server)
print("Kamera sunucudan daha az riskli mi?", camera < server)

# Yeni bir akilli cihaz, fabrika sifresi degismemis
sensor = IoTDeviceAsset(7, "Sicaklik Sensoru", "192.168.1.60", "Bilgi Islem", "medium", "sensor", True)
service.add_asset(sensor)

# Raporlar ve ozetler
print("--- raporlar ---")
print("En riskli varlik:", service.most_risky_asset())
print("Birimlere gore toplam risk:")
units = service.risk_by_unit()
for unit in units:
    print("  ", unit, ":", units[unit])
print("Turlere gore varlik sayisi:")
types = service.count_by_type()
for name in types:
    print("  ", name, ":", types[name])
print("Riski yuksek olanlar:")
for asset in service.list_by_risk_level("yuksek"):
    print("  ", asset)
print("Fabrika sifresi degismemis cihazlar:")
for asset in service.devices_with_default_password():
    print("  ", asset)

# Aktif varlik silinemez, once kullanimdan kaldirilmali
try:
    service.delete_asset(2)
except ValueError as hata:
    print("Hata:", hata)
service.retire_asset(2)
service.delete_asset(2)

# Son rapor
service.print_report()

# Arama, ture gore filtre ve ortalama risk
print("--- arama ve ozet ---")
print("Adinda 'sunucu' gecenler:")
for asset in repo.search_by_name("sunucu"):
    print("  ", asset)
print("Akilli cihazlar:")
for asset in repo.filter_by_type("Akilli Cihaz"):
    print("  ", asset)
print("Ortalama risk puani:", round(service.average_risk(), 2))
print("Aktif varlik sayisi:", service.count_active())

# Her varlik turu sozluge kendi ozel bilgisini de ekliyor (cok bicimlilik)
print("--- sozluk hali ---")
print(server.to_dict())
print(cloud.to_dict())

# Butun varliklari JSON dosyasina kaydetme
service.export_assets("varliklar.json")

# Ayni IP adresi iki varlikta kullanilamaz
print("--- IP kontrolu ve toplu izolasyon ---")
try:
    service.add_asset(WorkstationAsset(8, "Yeni PC", "192.168.1.10", "Muhasebe", "low", "ali"))
except ValueError as hata:
    print("Hata:", hata)
service.change_ip(6, "192.168.1.51")

# Guvenlik biriminde saldiri var, birimdeki butun aktif varliklar izole ediliyor
service.isolate_unit("Guvenlik")
print("Bulut sunucularinin yillik toplam ucreti:", service.total_cloud_cost(), "TL")
