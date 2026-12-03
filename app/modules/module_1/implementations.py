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
