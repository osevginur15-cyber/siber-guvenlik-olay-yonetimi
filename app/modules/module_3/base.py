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
