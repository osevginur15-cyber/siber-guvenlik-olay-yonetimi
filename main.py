from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset, AssetService
from app.modules.module_1.repository import AssetRepository
from app.modules.module_3.implementations import MalwareIncident, PhishingIncident, UnauthorizedAccessIncident
from app.modules.module_3.implementations import IncidentService
from app.modules.module_3.repository import IncidentRepository


# 1. adim (Zeynep): varliklar envantere eklenir
def add_assets(asset_service):
    print("===== 1. ADIM: Varliklar envantere ekleniyor =====")
    asset_service.add_asset(ServerAsset(1, "Web Sunucusu", "192.168.1.10", "Bilgi Islem", "high", "Ubuntu"))
    asset_service.add_asset(WorkstationAsset(2, "Muhasebe PC", "192.168.1.25", "Muhasebe", "low", "ahmet"))
    asset_service.add_asset(NetworkDeviceAsset(3, "Ana Switch", "192.168.1.1", "Bilgi Islem", "medium", 24))
    for asset in asset_service.repository.get_all():
        asset.show_info()


# 2. adim (Sevgi): olay kaydedilir, onceligi varligin kritikligine gore hesaplanir
def open_incident(asset_service, incident_service, incident):
    asset = asset_service.repository.find_by_id(incident.asset_id)
    if asset is None:
        raise ValueError("Olmayan varliga olay kaydi acilamaz: " + str(incident.asset_id))
    incident_service.create_incident(incident)
    priority = incident_service.calculate_priority(incident.incident_id, asset.criticality)
    print("  Varlik:", asset.name, "- kritiklik:", asset.criticality, "-> olay onceligi:", priority)


# 3. adim (Zeynep): onceligi 5 olan olaylarin varliklari izole edilir
def isolate_urgent_assets(asset_service, incident_service):
    print("===== 3. ADIM: Acil olaylarin varliklari izole ediliyor =====")
    for incident in incident_service.list_open():
        if incident.priority == 5:
            asset = asset_service.get_asset(incident.asset_id)
            if asset.status == "active":
                asset_service.isolate_asset(asset.asset_id)


# 4. adim (Sevgi): olaylar ilerletilip kapatilir, raporlar yazilir
def close_incidents(incident_service):
    print("===== 4. ADIM: Olaylar inceleniyor ve kapatiliyor =====")
    incident_service.update_status(1, "investigating")
    incident_service.update_status(1, "contained")
    incident_service.update_status(1, "closed")
    incident_service.update_status(2, "closed")
    incident_service.print_report()


# Butun entegrasyon senaryosunu sirayla calistirir
def run_scenario():
    asset_service = AssetService(AssetRepository())
    incident_service = IncidentService(IncidentRepository())

    add_assets(asset_service)

    print("===== 2. ADIM: Olaylar kaydediliyor, oncelik varliga gore hesaplaniyor =====")
    open_incident(asset_service, incident_service, MalwareIncident(1, 1, "Sunucuda virus bulundu", "a1b2c3"))
    open_incident(asset_service, incident_service, PhishingIncident(2, 2, "Sahte banka maili", "banka@sahte.com"))
    open_incident(asset_service, incident_service, UnauthorizedAccessIncident(3, 3, "Switch'e izinsiz giris", "10.0.0.99"))
    try:
        open_incident(asset_service, incident_service, MalwareIncident(4, 99, "Olmayan cihazda virus", "x1y2"))
    except ValueError as error:
        print("Hata:", error)

    isolate_urgent_assets(asset_service, incident_service)
    close_incidents(incident_service)

    print("===== SON DURUM =====")
    asset_service.print_report()


# Dosya calistirilinca senaryoyu baslatir
if __name__ == "__main__":
    run_scenario()
