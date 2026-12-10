import json

from app.modules.module_1.base import AssetBase


# Varliklari bir listede saklayan depo sinifi
class AssetRepository:

    # Bos bir varlik listesi olusturur
    def __init__(self):
        self.assets = []

    # Listeye yeni varlik ekler, varlik degilse ya da ayni numara varsa hata verir
    def add(self, asset):
        if not isinstance(asset, AssetBase):
            raise TypeError("Depoya sadece varlik eklenebilir")
        if self.find_by_id(asset.asset_id) is not None:
            raise ValueError("Bu numarada varlik zaten var: " + str(asset.asset_id))
        self.assets.append(asset)

    # Numarasi verilen varligi listeden siler
    def remove(self, asset_id):
        asset = self.find_by_id(asset_id)
        if asset is None:
            raise ValueError("Silinecek varlik bulunamadi: " + str(asset_id))
        self.assets.remove(asset)

    # Numarasi verilen varligi bulur, yoksa None dondurur
    def find_by_id(self, asset_id):
        for asset in self.assets:
            if asset.asset_id == asset_id:
                return asset
        return None

    # IP adresi verilen adresle ayni olan varligi bulur, yoksa None dondurur
    def find_by_ip(self, ip_address):
        for asset in self.assets:
            if asset.ip_address == ip_address:
                return asset
        return None

    # Kritiklik seviyesi ayni olan varliklari dondurur
    def filter_by_criticality(self, criticality):
        result = []
        for asset in self.assets:
            if asset.criticality == criticality:
                result.append(asset)
        return result

    # Durumu ayni olan varliklari dondurur
    def filter_by_status(self, status):
        result = []
        for asset in self.assets:
            if asset.status == status:
                result.append(asset)
        return result

    # Butun varliklari dondurur
    def get_all(self):
        return self.assets

    # Kac tane varlik oldugunu dondurur
    def count(self):
        return len(self.assets)

    # Birimi ayni olan varliklari dondurur
    def filter_by_unit(self, owner_unit):
        result = []
        for asset in self.assets:
            if asset.owner_unit == owner_unit:
                result.append(asset)
        return result

    # len(depo) yazilinca varlik sayisini dondurur
    def __len__(self):
        return len(self.assets)

    # "numara in depo" yazilinca o numarada varlik var mi diye bakar
    def __contains__(self, asset_id):
        return self.find_by_id(asset_id) is not None

    # Adinda verilen kelime gecen varliklari dondurur, buyuk kucuk harf fark etmez
    def search_by_name(self, word):
        result = []
        for asset in self.assets:
            if word.lower() in asset.name.lower():
                result.append(asset)
        return result

    # Turu verilen turle ayni olan varliklari dondurur
    def filter_by_type(self, type_name):
        result = []
        for asset in self.assets:
            if asset.asset_type() == type_name:
                result.append(asset)
        return result

    # Butun varliklari sozluk listesi olarak JSON dosyasina yazar
    def save_to_json(self, file_name):
        data = []
        for asset in self.assets:
            data.append(asset.to_dict())
        with open(file_name, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
