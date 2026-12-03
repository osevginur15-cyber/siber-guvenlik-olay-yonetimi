from abc import ABC, abstractmethod


# Tum varlik turleri icin ortak ana sinif
class AssetBase(ABC):

    # Varligin ortak bilgilerini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality):
        self.asset_id = asset_id
        self.name = name
        self.ip_address = ip_address
        self.owner_unit = owner_unit
        self.criticality = criticality
        self.status = "active"

    # Varligin turunu dondurur, her alt sinif kendisi yazar
    @abstractmethod
    def asset_type(self):
        pass

    # Varligin risk puanini hesaplar, her alt sinif kendisi yazar
    @abstractmethod
    def risk_score(self):
        pass

    # Kritiklik seviyesini sayiya cevirir
    def criticality_point(self):
        if self.criticality == "high":
            return 3
        elif self.criticality == "medium":
            return 2
        else:
            return 1

    # Varlik bilgilerini ekrana yazar
    def show_info(self):
        print(self.asset_id, "-", self.name, "-", self.asset_type(), "-", self.ip_address,
              "-", self.criticality, "- risk:", self.risk_score())
