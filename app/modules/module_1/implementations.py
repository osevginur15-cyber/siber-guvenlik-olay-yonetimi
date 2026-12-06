from app.modules.module_1.base import AssetBase


# Sunucu turundeki varliklar
class ServerAsset(AssetBase):

    # Sunucu bilgilerini ve isletim sistemini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, os_name):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.os_name = os_name

    # Varlik turu olarak Sunucu dondurur
    def asset_type(self):
        return "Sunucu"

    # Sunucular onemli oldugu icin risk puani yuksek hesaplanir
    def risk_score(self):
        return self.criticality_point() * 10


# Calisan bilgisayarlari (is istasyonu)
class WorkstationAsset(AssetBase):

    # Bilgisayar bilgilerini ve kullanici adini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, username):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.username = username

    # Varlik turu olarak Bilgisayar dondurur
    def asset_type(self):
        return "Bilgisayar"

    # Bilgisayarlarin risk puani daha dusuk hesaplanir
    def risk_score(self):
        return self.criticality_point() * 5


# Modem, switch gibi ag cihazlari
class NetworkDeviceAsset(AssetBase):

    # Ag cihazi bilgilerini ve port sayisini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, port_count):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.port_count = port_count

    # Varlik turu olarak Ag Cihazi dondurur
    def asset_type(self):
        return "Ag Cihazi"

    # Ag cihazlarinda port sayisi arttikca risk de artar
    def risk_score(self):
        return self.criticality_point() * 8 + self.port_count // 10


# Varliklar uzerinde islem yapan servis sinifi
class AssetService:

    # Islemleri yapacagi depoyu kaydeder
    def __init__(self, repository):
        self.repository = repository

    # Numarasi verilen varligi getirir, yoksa hata verir
    def get_asset(self, asset_id):
        asset = self.repository.find_by_id(asset_id)
        if asset is None:
            raise ValueError("Varlik bulunamadi: " + str(asset_id))
        return asset

    # Yeni varligi depoya ekler
    def add_asset(self, asset):
        self.repository.add(asset)
        print(asset.name, "eklendi")

    # Varligin birimini ve kritikligini gunceller
    def update_asset(self, asset_id, owner_unit, criticality):
        asset = self.get_asset(asset_id)
        asset.owner_unit = owner_unit
        asset.criticality = criticality
        print(asset.name, "guncellendi")

    # Varligi agdan ayirir (izole eder)
    def isolate_asset(self, asset_id):
        asset = self.get_asset(asset_id)
        if asset.status == "isolated":
            raise ValueError(asset.name + " zaten izole edilmis")
        asset.status = "isolated"
        print(asset.name, "izole edildi")

    # Izole edilen varligi tekrar aktif yapar
    def restore_asset(self, asset_id):
        asset = self.get_asset(asset_id)
        if asset.status != "isolated":
            raise ValueError(asset.name + " izole degil, geri alinamaz")
        asset.status = "active"
        print(asset.name, "tekrar aktif")

    # Birimi ayni olan varliklari dondurur
    def list_by_unit(self, owner_unit):
        result = []
        for asset in self.repository.get_all():
            if asset.owner_unit == owner_unit:
                result.append(asset)
        return result

    # Kritikligi high olan varliklari dondurur
    def list_critical(self):
        return self.repository.filter_by_criticality("high")

    # Butun varliklarin risk puanlarini toplar
    def total_risk(self):
        total = 0
        for asset in self.repository.get_all():
            total = total + asset.risk_score()
        return total
