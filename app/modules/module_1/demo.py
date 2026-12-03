from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset

# Ornek varliklar olusturuluyor
server = ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu")
pc = WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet")
switch = NetworkDeviceAsset(3, "Ana Switch", "192.168.1.1", "Bilgi Islem", "medium", 24)

# Hepsi ayni listede, her biri kendi turunu ve riskini hesapliyor
assets = [server, pc, switch]
for asset in assets:
    asset.show_info()
