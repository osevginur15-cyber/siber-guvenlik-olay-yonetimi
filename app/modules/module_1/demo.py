from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset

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
