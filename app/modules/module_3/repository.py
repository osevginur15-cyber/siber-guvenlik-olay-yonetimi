import json

from app.modules.module_3.base import IncidentBase


# Olaylari bir listede saklayan depo sinifi
class IncidentRepository:

    # Bos bir olay listesi olusturur
    def __init__(self):
        self.incidents = []

    # Listeye yeni olay ekler, olay degilse ya da ayni numara varsa hata verir
    def add(self, incident):
        if not isinstance(incident, IncidentBase):
            raise TypeError("Depoya sadece olay eklenebilir")
        if self.find_by_id(incident.incident_id) is not None:
            raise ValueError("Bu numarada olay zaten var: " + str(incident.incident_id))
        self.incidents.append(incident)

    # Numarasi verilen olayi listeden siler
    def remove(self, incident_id):
        incident = self.find_by_id(incident_id)
        if incident is None:
            raise ValueError("Silinecek olay bulunamadi: " + str(incident_id))
        self.incidents.remove(incident)

    # Numarasi verilen olayi bulur, yoksa None dondurur
    def find_by_id(self, incident_id):
        for incident in self.incidents:
            if incident.incident_id == incident_id:
                return incident
        return None

    # Durumu ayni olan olaylari dondurur
    def filter_by_status(self, status):
        result = []
        for incident in self.incidents:
            if incident.status == status:
                result.append(incident)
        return result

    # Onceligi ayni olan olaylari dondurur
    def filter_by_priority(self, priority):
        result = []
        for incident in self.incidents:
            if incident.priority == priority:
                result.append(incident)
        return result

    # Butun olaylari dondurur
    def get_all(self):
        return self.incidents

    # Kac tane olay oldugunu dondurur
    def count(self):
        return len(self.incidents)

    # Ayni varlikta olan olaylari dondurur
    def filter_by_asset(self, asset_id):
        result = []
        for incident in self.incidents:
            if incident.asset_id == asset_id:
                result.append(incident)
        return result

    # len(depo) yazilinca olay sayisini dondurur
    def __len__(self):
        return len(self.incidents)

    # "numara in depo" yazilinca o numarada olay var mi diye bakar
    def __contains__(self, incident_id):
        return self.find_by_id(incident_id) is not None

    # Aciklamasinda verilen kelime gecen olaylari dondurur, buyuk kucuk harf fark etmez
    def search_by_description(self, word):
        result = []
        for incident in self.incidents:
            if word.lower() in incident.description.lower():
                result.append(incident)
        return result

    # Turu verilen turle ayni olan olaylari dondurur
    def filter_by_type(self, type_name):
        result = []
        for incident in self.incidents:
            if incident.incident_type() == type_name:
                result.append(incident)
        return result

    # Butun olaylari sozluk listesi olarak JSON dosyasina yazar
    def save_to_json(self, file_name):
        data = []
        for incident in self.incidents:
            data.append(incident.to_dict())
        with open(file_name, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
