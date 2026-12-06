from app.modules.module_3.base import IncidentBase


# Virus, zararli yazilim olaylari
class MalwareIncident(IncidentBase):

    # Olay bilgilerini ve zararli dosyanin ozetini kaydeder
    def __init__(self, incident_id, asset_id, description, file_hash):
        super().__init__(incident_id, asset_id, description)
        self.file_hash = file_hash

    # Olay turu olarak Zararli Yazilim dondurur
    def incident_type(self):
        return "Zararli Yazilim"

    # Zararli yazilim tehlikeli oldugu icin oncelik yuksek
    def base_priority(self):
        return 3


# Sahte mail (oltalama) olaylari
class PhishingIncident(IncidentBase):

    # Olay bilgilerini ve maili gonderen adresi kaydeder
    def __init__(self, incident_id, asset_id, description, sender_email):
        super().__init__(incident_id, asset_id, description)
        self.sender_email = sender_email

    # Olay turu olarak Oltalama dondurur
    def incident_type(self):
        return "Oltalama"

    # Oltalama olaylarinin onceligi orta
    def base_priority(self):
        return 2


# Izinsiz giris olaylari
class UnauthorizedAccessIncident(IncidentBase):

    # Olay bilgilerini ve girisin geldigi IP adresini kaydeder
    def __init__(self, incident_id, asset_id, description, source_ip):
        super().__init__(incident_id, asset_id, description)
        self.source_ip = source_ip

    # Olay turu olarak Izinsiz Giris dondurur
    def incident_type(self):
        return "Izinsiz Giris"

    # Izinsiz giris de ciddi oldugu icin oncelik yuksek
    def base_priority(self):
        return 3


# Olaylar uzerinde islem yapan servis sinifi
class IncidentService:

    # Islemleri yapacagi depoyu kaydeder
    def __init__(self, repository):
        self.repository = repository

    # Numarasi verilen olayi getirir, yoksa hata verir
    def get_incident(self, incident_id):
        incident = self.repository.find_by_id(incident_id)
        if incident is None:
            raise ValueError("Olay bulunamadi: " + str(incident_id))
        return incident

    # Yeni olayi depoya ekler
    def create_incident(self, incident):
        self.repository.add(incident)
        print(incident.incident_id, "numarali olay olusturuldu")

    # Olayin durumunu degistirir, kapanmis olay degistirilemez
    def update_status(self, incident_id, new_status):
        incident = self.get_incident(incident_id)
        if incident.status == "closed":
            raise ValueError("Kapanmis olayin durumu degistirilemez")
        incident.status = new_status
        print(incident.incident_id, "numarali olayin durumu:", new_status)

    # Olayin onceligini varligin kritikligine gore hesaplar
    def calculate_priority(self, incident_id, asset_criticality):
        incident = self.get_incident(incident_id)
        extra = 0
        if asset_criticality == "high":
            extra = 2
        elif asset_criticality == "medium":
            extra = 1
        incident.priority = incident.base_priority() + extra
        return incident.priority

    # Kapanmamis olaylari dondurur
    def list_open(self):
        result = []
        for incident in self.repository.get_all():
            if incident.status != "closed":
                result.append(incident)
        return result

    # Her olay turunden kac tane oldugunu sayar
    def type_statistics(self):
        stats = {}
        for incident in self.repository.get_all():
            name = incident.incident_type()
            if name in stats:
                stats[name] = stats[name] + 1
            else:
                stats[name] = 1
        return stats
