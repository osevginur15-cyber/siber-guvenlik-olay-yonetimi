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
