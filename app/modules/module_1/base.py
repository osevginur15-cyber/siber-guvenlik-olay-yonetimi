from abc import ABC, abstractmethod


# Tum varlik turleri icin ortak ana sinif
class AssetBase(ABC):

    # Simdiye kadar kac varlik olusturuldugunu tutar
    asset_count = 0

    # Varligin ortak bilgilerini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality):
        self.asset_id = asset_id
        self.name = name
        self.ip_address = ip_address
        self.owner_unit = owner_unit
        self.criticality = criticality
        self.status = "active"
        AssetBase.asset_count = AssetBase.asset_count + 1

    # Olusturulan varlik sayisini dondurur
    @classmethod
    def get_asset_count(cls):
        return cls.asset_count

    # Verilen IP adresi dogru mu diye bakar
    @staticmethod
    def is_valid_ip(ip):
        if not isinstance(ip, str):
            return False
        parts = ip.split(".")
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit():
                return False
            if int(part) > 255:
                return False
        return True

    # Verilen kritiklik seviyesi dogru mu diye bakar
    @staticmethod
    def is_valid_criticality(value):
        return value in ["low", "medium", "high"]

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

    # Varlik numarasini dondurur
    @property
    def asset_id(self):
        return self._asset_id

    # Varlik numarasini kontrol edip kaydeder
    @asset_id.setter
    def asset_id(self, value):
        self._asset_id = AssetBase.check_positive_number(value, "Varlik numarasi")

    # Varligin adini dondurur
    @property
    def name(self):
        return self._name

    # Varligin adini kontrol edip kaydeder
    @name.setter
    def name(self, value):
        self._name = AssetBase.check_text(value, "Varlik adi")

    # Varligin bagli oldugu birimi dondurur
    @property
    def owner_unit(self):
        return self._owner_unit

    # Birimi kontrol edip kaydeder
    @owner_unit.setter
    def owner_unit(self, value):
        self._owner_unit = AssetBase.check_text(value, "Birim adi")

    # IP adresini dondurur
    @property
    def ip_address(self):
        return self._ip_address

    # IP adresini kontrol edip kaydeder
    @ip_address.setter
    def ip_address(self, value):
        if not AssetBase.is_valid_ip(value):
            raise ValueError("Gecersiz IP adresi: " + str(value))
        self._ip_address = value

    # Kritiklik seviyesini dondurur
    @property
    def criticality(self):
        return self._criticality

    # Kritiklik seviyesini kontrol edip kaydeder
    @criticality.setter
    def criticality(self, value):
        if not AssetBase.is_valid_criticality(value):
            raise ValueError("Kritiklik low, medium ya da high olmali: " + str(value))
        self._criticality = value

    # Varligin durumunu dondurur
    @property
    def status(self):
        return self._status

    # Durumu kontrol edip kaydeder
    @status.setter
    def status(self, value):
        if value not in ["active", "isolated", "retired"]:
            raise ValueError("Durum active, isolated ya da retired olmali: " + str(value))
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

    # Alt sinifa ozel ek bilgiyi dondurur, alt siniflar degistirebilir
    def extra_info(self):
        return ""

    # Varlik bilgilerini ekrana yazar
    def show_info(self):
        print(self.asset_id, "-", self.name, "-", self.asset_type(), "-", self.ip_address, "-", self.criticality, "- risk:", self.risk_score())
        if self.extra_info() != "":
            print("    ", self.extra_info())

    # Risk puanina gore risk seviyesini yazi olarak dondurur
    def risk_level(self):
        score = self.risk_score()
        if score >= 20:
            return "yuksek"
        elif score >= 10:
            return "orta"
        else:
            return "dusuk"

    # Varlik aktif mi diye bakar
    def is_active(self):
        return self.status == "active"

    # print ile yazdirilinca varligin kisa bilgisini dondurur
    def __str__(self):
        return str(self.asset_id) + " - " + self.name + " (" + self.asset_type() + ", " + self.status + ")"

    # Iki varligin numarasi ayniysa ayni varlik sayilir
    def __eq__(self, other):
        if not isinstance(other, AssetBase):
            return False
        return self.asset_id == other.asset_id

    # Siralama icin risk puanlarini karsilastirir
    def __lt__(self, other):
        return self.risk_score() < other.risk_score()

    # Varligin ortak bilgilerini sozluk olarak dondurur, alt siniflar ekleme yapar
    def to_dict(self):
        data = {"asset_id": self.asset_id, "type": self.asset_type(), "name": self.name}
        data["ip_address"] = self.ip_address
        data["owner_unit"] = self.owner_unit
        data["criticality"] = self.criticality
        data["status"] = self.status
        data["risk"] = self.risk_score()
        return data
