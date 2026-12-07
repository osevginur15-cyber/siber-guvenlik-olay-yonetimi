from abc import ABC, abstractmethod
from datetime import datetime


# Tum guvenlik olaylari icin ortak ana sinif
class IncidentBase(ABC):

    # Simdiye kadar kac olay olusturuldugunu tutar
    incident_count = 0

    # Olayin ortak bilgilerini kaydeder
    def __init__(self, incident_id, asset_id, description):
        self.incident_id = incident_id
        self.asset_id = asset_id  # olayin oldugu varligin numarasi
        self.description = description
        self.status = "new"
        self.priority = self.base_priority()
        self.opened_at = datetime.now()
        self.closed_at = None
        IncidentBase.incident_count = IncidentBase.incident_count + 1

    # Olusturulan olay sayisini dondurur
    @classmethod
    def get_incident_count(cls):
        return cls.incident_count

    # Verilen durum dogru mu diye bakar
    @staticmethod
    def is_valid_status(value):
        return value in ["new", "investigating", "contained", "closed"]

    # Iki tarih arasinda kac saat gectigini hesaplar
    @staticmethod
    def hours_between(start, end):
        difference = end - start
        return difference.total_seconds() / 3600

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
        if not IncidentBase.is_valid_status(value):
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

    # Olayi kapatir ve kapanma zamanini kaydeder
    def close(self):
        self.status = "closed"
        self.closed_at = datetime.now()

    # Olayin kac saatte kapandigini dondurur, kapanmadiysa None
    def close_hours(self):
        if self.closed_at is None:
            return None
        return IncidentBase.hours_between(self.opened_at, self.closed_at)

    # Alt sinifa ozel ek bilgiyi dondurur, alt siniflar degistirebilir
    def extra_info(self):
        return ""

    # Olay bilgilerini ekrana yazar
    def show_info(self):
        print(self.incident_id, "-", self.description, "-", self.incident_type(),
              "- oncelik:", self.priority, "-", self.status)
        if self.extra_info() != "":
            print("    ", self.extra_info())
