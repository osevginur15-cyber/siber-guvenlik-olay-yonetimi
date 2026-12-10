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
        self._closed_at = None
        self.opened_at = datetime.now()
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

    # Yazinin bos olmadigini kontrol eder, bossa hata verir
    @staticmethod
    def check_text(value, field_name):
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError(field_name + " bos olamaz")
        return value

    # Sayinin pozitif tam sayi oldugunu kontrol eder, degilse hata verir
    @staticmethod
    def check_positive_number(value, field_name):
        if not isinstance(value, int) or value <= 0:
            raise ValueError(field_name + " pozitif bir tam sayi olmali")
        return value

    # Olay numarasini dondurur
    @property
    def incident_id(self):
        return self._incident_id

    # Olay numarasini kontrol edip kaydeder
    @incident_id.setter
    def incident_id(self, value):
        self._incident_id = IncidentBase.check_positive_number(value, "Olay numarasi")

    # Olayin oldugu varligin numarasini dondurur
    @property
    def asset_id(self):
        return self._asset_id

    # Varlik numarasini kontrol edip kaydeder
    @asset_id.setter
    def asset_id(self, value):
        self._asset_id = IncidentBase.check_positive_number(value, "Varlik numarasi")

    # Olayin onceligini dondurur
    @property
    def priority(self):
        return self._priority

    # Onceligi kontrol edip kaydeder, 1 ile 5 arasinda olmali
    @priority.setter
    def priority(self, value):
        if not isinstance(value, int) or value < 1 or value > 5:
            raise ValueError("Oncelik 1 ile 5 arasinda olmali")
        self._priority = value

    # Olayin acilma zamanini dondurur
    @property
    def opened_at(self):
        return self._opened_at

    # Acilma zamanini kontrol edip kaydeder, kapanmadan sonra olamaz
    @opened_at.setter
    def opened_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Acilma zamani bir tarih olmali")
        if self._closed_at is not None and value > self._closed_at:
            raise ValueError("Acilma zamani kapanma zamanindan sonra olamaz")
        self._opened_at = value

    # Olayin kapanma zamanini dondurur, kapanmadiysa None
    @property
    def closed_at(self):
        return self._closed_at

    # Kapanma zamanini kontrol edip kaydeder, acilmadan once olamaz
    @closed_at.setter
    def closed_at(self, value):
        if not isinstance(value, datetime):
            raise ValueError("Kapanma zamani bir tarih olmali")
        if value < self._opened_at:
            raise ValueError("Kapanma zamani acilma zamanindan once olamaz")
        self._closed_at = value

    # Olayin aciklamasini dondurur
    @property
    def description(self):
        return self._description

    # Aciklamayi kontrol edip kaydeder, bos olamaz
    @description.setter
    def description(self, value):
        self._description = IncidentBase.check_text(value, "Olay aciklamasi")

    # Olayin durumunu dondurur
    @property
    def status(self):
        return self._status

    # Durumu kontrol edip kaydeder
    @status.setter
    def status(self, value):
        if not IncidentBase.is_valid_status(value):
            raise ValueError("Gecersiz durum: " + str(value))
        self._status = value

    # Olayin turunu dondurur, her alt sinif kendisi yazar
    @abstractmethod
    def incident_type(self):
        pass

    # Olay turune gore baslangic onceligini dondurur, her alt sinif kendisi yazar
    @abstractmethod
    def base_priority(self):
        pass

    # Olay yeni duruma gecebilir mi diye bakar, geriye donus yok
    def can_change_to(self, new_status):
        order = ["new", "investigating", "contained", "closed"]
        if not IncidentBase.is_valid_status(new_status):
            return False
        return order.index(new_status) > order.index(self.status)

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
        print(self.incident_id, "-", self.description, "-", self.incident_type(), "- oncelik:", self.priority, "-", self.status)
        if self.extra_info() != "":
            print("    ", self.extra_info())

    # Olay hala acik mi diye bakar
    def is_open(self):
        return self.status != "closed"

    # Olayin onceligini 1 artirir, en fazla 5 olabilir
    def raise_priority(self):
        if self.priority >= 5:
            raise ValueError("Oncelik zaten en yuksek seviyede")
        self.priority = self.priority + 1

    # Onceligi yazi olarak dondurur
    def priority_text(self):
        if self.priority >= 4:
            return "acil"
        elif self.priority == 3:
            return "yuksek"
        elif self.priority == 2:
            return "orta"
        else:
            return "dusuk"

    # print ile yazdirilinca olayin kisa bilgisini dondurur
    def __str__(self):
        return str(self.incident_id) + " - " + self.description + " (" + self.incident_type() + ", " + self.status + ")"

    # Iki olayin numarasi ayniysa ayni olay sayilir
    def __eq__(self, other):
        if not isinstance(other, IncidentBase):
            return False
        return self.incident_id == other.incident_id

    # Siralama icin oncelikleri karsilastirir
    def __lt__(self, other):
        return self.priority < other.priority

    # Tarihi okunur yaziya cevirir, tarih yoksa None dondurur
    @staticmethod
    def date_to_text(value):
        if value is None:
            return None
        return value.strftime("%d.%m.%Y %H:%M")

    # Olayin ortak bilgilerini sozluk olarak dondurur, alt siniflar ekleme yapar
    def to_dict(self):
        data = {"incident_id": self.incident_id, "type": self.incident_type(), "asset_id": self.asset_id}
        data["description"] = self.description
        data["priority"] = self.priority
        data["status"] = self.status
        data["opened_at"] = IncidentBase.date_to_text(self.opened_at)
        data["closed_at"] = IncidentBase.date_to_text(self.closed_at)
        return data
