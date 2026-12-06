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

    # IP adresini dondurur
    @property
    def ip_address(self):
        return self._ip_address

    # IP adresini kontrol edip kaydeder
    @ip_address.setter
    def ip_address(self, value):
        parts = value.split(".")
        if len(parts) != 4:
            raise ValueError("IP adresi 4 parcadan olusmali: " + value)
        for part in parts:
            if not part.isdigit():
                raise ValueError("IP adresinde sadece sayi olmali: " + value)
            if int(part) > 255:
                raise ValueError("IP adresindeki sayilar 0-255 arasinda olmali: " + value)
        self._ip_address = value

    # Kritiklik seviyesini dondurur
    @property
    def criticality(self):
        return self._criticality

    # Kritiklik seviyesini kontrol edip kaydeder
    @criticality.setter
    def criticality(self, value):
        if value != "low" and value != "medium" and value != "high":
            raise ValueError("Kritiklik low, medium ya da high olmali: " + value)
        self._criticality = value

    # Varligin durumunu dondurur
    @property
    def status(self):
        return self._status

    # Durumu kontrol edip kaydeder
    @status.setter
    def status(self, value):
        if value not in ["active", "isolated", "retired"]:
            raise ValueError("Durum active, isolated ya da retired olmali: " + value)
        self._status = value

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
