from abc import ABC, abstractmethod


# Tum guvenlik olaylari icin ortak ana sinif
class IncidentBase(ABC):

    # Olayin ortak bilgilerini kaydeder
    def __init__(self, incident_id, asset_id, description):
        self.incident_id = incident_id
        self.asset_id = asset_id  # olayin oldugu varligin numarasi
        self.description = description
        self.status = "new"
        self.priority = self.base_priority()

    # Olayin aciklamasini dondurur
    @property
    def description(self):
        return self._description

    # Aciklamayi kontrol edip kaydeder, bos olamaz
    @description.setter
    def description(self, value):
        if value.strip() == "":
            raise ValueError("Olay aciklamasi bos olamaz")
        self._description = value

    # Olayin durumunu dondurur
    @property
    def status(self):
        return self._status

    # Durumu kontrol edip kaydeder
    @status.setter
    def status(self, value):
        if value not in ["new", "investigating", "contained", "closed"]:
            raise ValueError("Gecersiz durum: " + value)
        self._status = value

    # Olayin turunu dondurur, her alt sinif kendisi yazar
    @abstractmethod
    def incident_type(self):
        pass

    # Olay turune gore baslangic onceligini dondurur, her alt sinif kendisi yazar
    @abstractmethod
    def base_priority(self):
        pass

    # Olayi kapatir
    def close(self):
        self.status = "closed"

    # Olay bilgilerini ekrana yazar
    def show_info(self):
        print(self.incident_id, "-", self.description, "-", self.incident_type(),
              "- oncelik:", self.priority, "-", self.status)
