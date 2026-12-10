from app.modules.module_1.base import AssetBase


# Sunucu turundeki varliklar
class ServerAsset(AssetBase):

    # Sunucu bilgilerini ve isletim sistemini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, os_name):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.os_name = os_name

    # Isletim sistemini dondurur
    @property
    def os_name(self):
        return self._os_name

    # Isletim sistemini kontrol edip kaydeder
    @os_name.setter
    def os_name(self, value):
        self._os_name = AssetBase.check_text(value, "Isletim sistemi")

    # Virgulle ayrilmis yazidan yeni sunucu olusturur
    @classmethod
    def from_text(cls, text):
        parts = text.split(",")
        return cls(int(parts[0]), parts[1], parts[2], parts[3], parts[4], parts[5])

    # Varlik turu olarak Sunucu dondurur
    def asset_type(self):
        return "Sunucu"

    # Sunucular onemli oldugu icin risk puani yuksek hesaplanir
    def risk_score(self):
        return self.criticality_point() * 10

    # Sunucunun isletim sistemini dondurur
    def extra_info(self):
        return "isletim sistemi: " + self.os_name

    # Ortak bilgilere isletim sistemini de ekler
    def to_dict(self):
        data = super().to_dict()
        data["os_name"] = self.os_name
        return data


# Calisan bilgisayarlari (is istasyonu)
class WorkstationAsset(AssetBase):

    # Bilgisayar bilgilerini ve kullanici adini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, username):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.username = username

    # Kullanici adini dondurur
    @property
    def username(self):
        return self._username

    # Kullanici adini kontrol edip kaydeder
    @username.setter
    def username(self, value):
        self._username = AssetBase.check_text(value, "Kullanici adi")

    # Varlik turu olarak Bilgisayar dondurur
    def asset_type(self):
        return "Bilgisayar"

    # Bilgisayarlarin risk puani daha dusuk hesaplanir
    def risk_score(self):
        return self.criticality_point() * 5

    # Bilgisayari kullanan kisiyi dondurur
    def extra_info(self):
        return "kullanici: " + self.username

    # Ortak bilgilere kullanici adini da ekler
    def to_dict(self):
        data = super().to_dict()
        data["username"] = self.username
        return data


# Modem, switch gibi ag cihazlari
class NetworkDeviceAsset(AssetBase):

    # Ag cihazi bilgilerini ve port sayisini kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, port_count):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.port_count = port_count

    # Port sayisini dondurur
    @property
    def port_count(self):
        return self._port_count

    # Port sayisini kontrol edip kaydeder
    @port_count.setter
    def port_count(self, value):
        self._port_count = AssetBase.check_positive_number(value, "Port sayisi")

    # Varlik turu olarak Ag Cihazi dondurur
    def asset_type(self):
        return "Ag Cihazi"

    # Ag cihazlarinda port sayisi arttikca risk de artar
    def risk_score(self):
        return self.criticality_point() * 8 + self.port_count // 10

    # Ag cihazinin port sayisini dondurur
    def extra_info(self):
        return "port sayisi: " + str(self.port_count)

    # Ortak bilgilere port sayisini da ekler
    def to_dict(self):
        data = super().to_dict()
        data["port_count"] = self.port_count
        return data


# Bulutta calisan sunucular
class CloudAsset(AssetBase):

    # Bulut sunucusu bilgilerini, saglayiciyi ve aylik ucreti kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, provider, monthly_cost):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.provider = provider
        self.monthly_cost = monthly_cost

    # Bulut saglayicisini dondurur
    @property
    def provider(self):
        return self._provider

    # Saglayici adini kontrol edip kaydeder
    @provider.setter
    def provider(self, value):
        self._provider = AssetBase.check_text(value, "Saglayici adi")

    # Aylik ucreti dondurur
    @property
    def monthly_cost(self):
        return self._monthly_cost

    # Aylik ucreti kontrol edip kaydeder, eksi olamaz
    @monthly_cost.setter
    def monthly_cost(self, value):
        if not isinstance(value, (int, float)) or value < 0:
            raise ValueError("Aylik ucret eksi olamaz")
        self._monthly_cost = value

    # Varlik turu olarak Bulut Sunucusu dondurur
    def asset_type(self):
        return "Bulut Sunucusu"

    # Bulut sunuculari internete acik oldugu icin risk biraz yuksek
    def risk_score(self):
        return self.criticality_point() * 7

    # Saglayiciyi ve aylik ucreti dondurur
    def extra_info(self):
        return "saglayici: " + self.provider + ", aylik ucret: " + str(self.monthly_cost) + " TL"

    # Yillik ucreti hesaplar
    def yearly_cost(self):
        return self.monthly_cost * 12

    # Ortak bilgilere saglayiciyi ve aylik ucreti de ekler
    def to_dict(self):
        data = super().to_dict()
        data["provider"] = self.provider
        data["monthly_cost"] = self.monthly_cost
        return data


# Kamera, sensor gibi akilli cihazlar
class IoTDeviceAsset(AssetBase):

    # Cihaz bilgilerini, cihaz cinsini ve sifre durumunu kaydeder
    def __init__(self, asset_id, name, ip_address, owner_unit, criticality, device_kind, has_default_password):
        super().__init__(asset_id, name, ip_address, owner_unit, criticality)
        self.device_kind = device_kind
        self.has_default_password = has_default_password

    # Cihazin cinsini dondurur
    @property
    def device_kind(self):
        return self._device_kind

    # Cihaz cinsini kontrol edip kaydeder
    @device_kind.setter
    def device_kind(self, value):
        self._device_kind = AssetBase.check_text(value, "Cihaz cinsi")

    # Fabrika sifresinin durumunu dondurur
    @property
    def has_default_password(self):
        return self._has_default_password

    # Sifre durumunu kontrol edip kaydeder, sadece True ya da False olabilir
    @has_default_password.setter
    def has_default_password(self, value):
        if not isinstance(value, bool):
            raise ValueError("Sifre durumu True ya da False olmali")
        self._has_default_password = value

    # Varlik turu olarak Akilli Cihaz dondurur
    def asset_type(self):
        return "Akilli Cihaz"

    # Fabrika sifresi degismediyse risk cok artar
    def risk_score(self):
        score = self.criticality_point() * 4
        if self.has_default_password:
            score = score + 10
        return score

    # Cihaz cinsini ve sifre durumunu dondurur
    def extra_info(self):
        if self.has_default_password:
            return "cihaz: " + self.device_kind + ", fabrika sifresi DEGISMEMIS"
        return "cihaz: " + self.device_kind + ", sifre degistirilmis"

    # Fabrika sifresini degistirir
    def change_password(self):
        self.has_default_password = False
        print(self.name, "cihazinin sifresi degistirildi")

    # Ortak bilgilere cihaz cinsini ve sifre durumunu da ekler
    def to_dict(self):
        data = super().to_dict()
        data["device_kind"] = self.device_kind
        data["has_default_password"] = self.has_default_password
        return data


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

    # Yeni varligi depoya ekler, ayni IP baska varlikta varsa hata verir
    def add_asset(self, asset):
        if self.repository.find_by_ip(asset.ip_address) is not None:
            raise ValueError("Bu IP adresi baska bir varlikta kullaniliyor: " + asset.ip_address)
        self.repository.add(asset)
        print(asset.name, "eklendi")

    # Varligin birimini ve kritikligini gunceller, kritiklik yanlissa hicbir sey degismez
    def update_asset(self, asset_id, owner_unit, criticality):
        asset = self.get_asset(asset_id)
        if not AssetBase.is_valid_criticality(criticality):
            raise ValueError("Kritiklik low, medium ya da high olmali: " + str(criticality))
        asset.owner_unit = owner_unit
        asset.criticality = criticality
        print(asset.name, "guncellendi")

    # Varligi agdan ayirir (izole eder)
    def isolate_asset(self, asset_id):
        asset = self.get_asset(asset_id)
        if asset.status == "retired":
            raise ValueError(asset.name + " kullanimdan kaldirilmis, izole edilemez")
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

    # Varligi kullanimdan kaldirir
    def retire_asset(self, asset_id):
        asset = self.get_asset(asset_id)
        if asset.status == "retired":
            raise ValueError(asset.name + " zaten kullanimdan kaldirilmis")
        asset.status = "retired"
        print(asset.name, "kullanimdan kaldirildi")

    # Birimi ayni olan varliklari dondurur
    def list_by_unit(self, owner_unit):
        return self.repository.filter_by_unit(owner_unit)

    # Kritikligi high olan varliklari dondurur
    def list_critical(self):
        return self.repository.filter_by_criticality("high")

    # Butun varliklarin risk puanlarini toplar
    def total_risk(self):
        total = 0
        for asset in self.repository.get_all():
            total = total + asset.risk_score()
        return total

    # Varligi depodan siler, sadece kullanimdan kaldirilmis varlik silinebilir
    def delete_asset(self, asset_id):
        asset = self.get_asset(asset_id)
        if asset.status != "retired":
            raise ValueError(asset.name + " once kullanimdan kaldirilmali")
        self.repository.remove(asset_id)
        print(asset.name, "silindi")

    # Risk puani en yuksek varligi dondurur, depo bossa None
    def most_risky_asset(self):
        assets = self.repository.get_all()
        if len(assets) == 0:
            return None
        best = assets[0]
        for asset in assets:
            if asset.risk_score() > best.risk_score():
                best = asset
        return best

    # Varliklari risk puanina gore buyukten kucuge siralar
    def sorted_by_risk(self):
        return sorted(self.repository.get_all(), reverse=True)

    # Her birimin toplam risk puanini sozlukte dondurur
    def risk_by_unit(self):
        result = {}
        for asset in self.repository.get_all():
            unit = asset.owner_unit
            if unit in result:
                result[unit] = result[unit] + asset.risk_score()
            else:
                result[unit] = asset.risk_score()
        return result

    # Her varlik turunden kac tane oldugunu sayar
    def count_by_type(self):
        result = {}
        for asset in self.repository.get_all():
            name = asset.asset_type()
            if name in result:
                result[name] = result[name] + 1
            else:
                result[name] = 1
        return result

    # Fabrika sifresi degismemis akilli cihazlari dondurur
    def devices_with_default_password(self):
        result = []
        for asset in self.repository.get_all():
            if isinstance(asset, IoTDeviceAsset) and asset.has_default_password:
                result.append(asset)
        return result

    # Risk seviyesi verilen seviyede olan varliklari dondurur
    def list_by_risk_level(self, level):
        result = []
        for asset in self.repository.get_all():
            if asset.risk_level() == level:
                result.append(asset)
        return result

    # Butun varliklari risk seviyeleriyle birlikte rapor olarak yazar
    def print_report(self):
        print("===== VARLIK RAPORU =====")
        for asset in self.sorted_by_risk():
            print(asset, "- risk:", asset.risk_score(), "-", asset.risk_level())
        print("Toplam varlik:", len(self.repository))
        print("Toplam risk puani:", self.total_risk())

    # Butun varliklarin ortalama risk puanini hesaplar, depo bossa 0
    def average_risk(self):
        count = len(self.repository)
        if count == 0:
            return 0
        return self.total_risk() / count

    # Durumu active olan varliklarin sayisini dondurur
    def count_active(self):
        return len(self.repository.filter_by_status("active"))

    # Butun varliklari JSON dosyasina kaydeder
    def export_assets(self, file_name):
        self.repository.save_to_json(file_name)
        print(len(self.repository), "varlik", file_name, "dosyasina kaydedildi")

    # Varligin IP adresini degistirir, yeni IP baska varlikta olmamali
    def change_ip(self, asset_id, new_ip):
        asset = self.get_asset(asset_id)
        other = self.repository.find_by_ip(new_ip)
        if other is not None and other.asset_id != asset_id:
            raise ValueError("Bu IP adresi baska bir varlikta kullaniliyor: " + new_ip)
        asset.ip_address = new_ip
        print(asset.name, "yeni IP adresi:", new_ip)

    # Bir birimdeki butun aktif varliklari izole eder, kac tane oldugunu dondurur
    def isolate_unit(self, owner_unit):
        count = 0
        for asset in self.repository.filter_by_unit(owner_unit):
            if asset.status == "active":
                asset.status = "isolated"
                count = count + 1
        print(owner_unit, "biriminde", count, "varlik izole edildi")
        return count

    # Butun bulut sunucularinin yillik toplam ucretini hesaplar
    def total_cloud_cost(self):
        total = 0
        for asset in self.repository.get_all():
            if isinstance(asset, CloudAsset):
                total = total + asset.yearly_cost()
        return total
