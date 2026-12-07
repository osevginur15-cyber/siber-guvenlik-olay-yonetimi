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

    # Zararli dosyanin ozetini dondurur
    def extra_info(self):
        return "dosya ozeti: " + self.file_hash


# Sahte mail (oltalama) olaylari
class PhishingIncident(IncidentBase):

    # Olay bilgilerini ve maili gonderen adresi kaydeder
    def __init__(self, incident_id, asset_id, description, sender_email):
        super().__init__(incident_id, asset_id, description)
        self.sender_email = sender_email

    # Virgulle ayrilmis yazidan yeni oltalama olayi olusturur
    @classmethod
    def from_text(cls, text):
        parts = text.split(",")
        return cls(int(parts[0]), int(parts[1]), parts[2], parts[3])

    # Olay turu olarak Oltalama dondurur
    def incident_type(self):
        return "Oltalama"

    # Oltalama olaylarinin onceligi orta
    def base_priority(self):
        return 2

    # Maili gonderen adresi dondurur
    def extra_info(self):
        return "gonderen: " + self.sender_email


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

    # Girisin geldigi IP adresini dondurur
    def extra_info(self):
        return "kaynak IP: " + self.source_ip


# Siteyi cok fazla istekle cokertmeye calisma (DDoS) olaylari
class DDoSIncident(IncidentBase):

    # Olay bilgilerini ve gelen istek sayisini kaydeder
    def __init__(self, incident_id, asset_id, description, request_count):
        super().__init__(incident_id, asset_id, description)
        self.request_count = request_count

    # Olay turu olarak Servis Engelleme dondurur
    def incident_type(self):
        return "Servis Engelleme"

    # Servis engelleme olaylarinin onceligi orta
    def base_priority(self):
        return 2

    # Gelen istek sayisini dondurur
    def extra_info(self):
        return "istek sayisi: " + str(self.request_count)

    # Istek sayisi 100000'den fazlaysa buyuk saldiri sayilir
    def is_large_attack(self):
        return self.request_count > 100000


# Kisisel bilgilerin disari sizmasi olaylari
class DataLeakIncident(IncidentBase):

    # Olay bilgilerini ve sizan kayit sayisini kaydeder
    def __init__(self, incident_id, asset_id, description, record_count):
        super().__init__(incident_id, asset_id, description)
        self.record_count = record_count

    # Olay turu olarak Veri Sizintisi dondurur
    def incident_type(self):
        return "Veri Sizintisi"

    # Veri sizintisi en ciddi olaylardan oldugu icin oncelik yuksek
    def base_priority(self):
        return 3

    # Sizan kayit sayisini dondurur
    def extra_info(self):
        return "sizan kayit sayisi: " + str(self.record_count)

    # 1000'den fazla kayit sizdiysa yetkililere bildirilmesi gerekir
    def needs_report(self):
        return self.record_count > 1000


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
        if new_status == "closed":
            incident.close()
        else:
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

    # Kapanan olaylarin ortalama kac saatte kapandigini hesaplar
    def average_close_time(self):
        total = 0
        count = 0
        for incident in self.repository.get_all():
            if incident.closed_at is not None:
                total = total + incident.close_hours()
                count = count + 1
        if count == 0:
            return 0
        return total / count
