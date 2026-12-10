from app.modules.module_3.base import IncidentBase


# Virus, zararli yazilim olaylari
class MalwareIncident(IncidentBase):

    # Olay bilgilerini ve zararli dosyanin ozetini kaydeder
    def __init__(self, incident_id, asset_id, description, file_hash):
        super().__init__(incident_id, asset_id, description)
        self.file_hash = file_hash

    # Dosya ozetini dondurur
    @property
    def file_hash(self):
        return self._file_hash

    # Dosya ozetini kontrol edip kaydeder
    @file_hash.setter
    def file_hash(self, value):
        self._file_hash = IncidentBase.check_text(value, "Dosya ozeti")

    # Olay turu olarak Zararli Yazilim dondurur
    def incident_type(self):
        return "Zararli Yazilim"

    # Zararli yazilim tehlikeli oldugu icin oncelik yuksek
    def base_priority(self):
        return 3

    # Zararli dosyanin ozetini dondurur
    def extra_info(self):
        return "dosya ozeti: " + self.file_hash

    # Ortak bilgilere dosya ozetini de ekler
    def to_dict(self):
        data = super().to_dict()
        data["file_hash"] = self.file_hash
        return data


# Sahte mail (oltalama) olaylari
class PhishingIncident(IncidentBase):

    # Olay bilgilerini ve maili gonderen adresi kaydeder
    def __init__(self, incident_id, asset_id, description, sender_email):
        super().__init__(incident_id, asset_id, description)
        self.sender_email = sender_email

    # Gonderen e-posta adresini dondurur
    @property
    def sender_email(self):
        return self._sender_email

    # E-posta adresini kontrol edip kaydeder, @ isareti olmali
    @sender_email.setter
    def sender_email(self, value):
        IncidentBase.check_text(value, "Gonderen adresi")
        if "@" not in value:
            raise ValueError("Gecersiz e-posta adresi: " + value)
        self._sender_email = value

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

    # Ortak bilgilere gonderen adresini de ekler
    def to_dict(self):
        data = super().to_dict()
        data["sender_email"] = self.sender_email
        return data


# Izinsiz giris olaylari
class UnauthorizedAccessIncident(IncidentBase):

    # Olay bilgilerini ve girisin geldigi IP adresini kaydeder
    def __init__(self, incident_id, asset_id, description, source_ip):
        super().__init__(incident_id, asset_id, description)
        self.source_ip = source_ip

    # Kaynak IP adresini dondurur
    @property
    def source_ip(self):
        return self._source_ip

    # Kaynak IP adresini kontrol edip kaydeder, 4 sayidan olusmali
    @source_ip.setter
    def source_ip(self, value):
        IncidentBase.check_text(value, "Kaynak IP")
        parts = value.split(".")
        if len(parts) != 4:
            raise ValueError("Gecersiz kaynak IP: " + value)
        for part in parts:
            if not part.isdigit():
                raise ValueError("Gecersiz kaynak IP: " + value)
        self._source_ip = value

    # Olay turu olarak Izinsiz Giris dondurur
    def incident_type(self):
        return "Izinsiz Giris"

    # Izinsiz giris de ciddi oldugu icin oncelik yuksek
    def base_priority(self):
        return 3

    # Girisin geldigi IP adresini dondurur
    def extra_info(self):
        return "kaynak IP: " + self.source_ip

    # Ortak bilgilere kaynak IP adresini de ekler
    def to_dict(self):
        data = super().to_dict()
        data["source_ip"] = self.source_ip
        return data


# Siteyi cok fazla istekle cokertmeye calisma (DDoS) olaylari
class DDoSIncident(IncidentBase):

    # Olay bilgilerini ve gelen istek sayisini kaydeder
    def __init__(self, incident_id, asset_id, description, request_count):
        super().__init__(incident_id, asset_id, description)
        self.request_count = request_count

    # Gelen istek sayisini dondurur
    @property
    def request_count(self):
        return self._request_count

    # Istek sayisini kontrol edip kaydeder
    @request_count.setter
    def request_count(self, value):
        self._request_count = IncidentBase.check_positive_number(value, "Istek sayisi")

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

    # Ortak bilgilere istek sayisini de ekler
    def to_dict(self):
        data = super().to_dict()
        data["request_count"] = self.request_count
        return data


# Kisisel bilgilerin disari sizmasi olaylari
class DataLeakIncident(IncidentBase):

    # Olay bilgilerini ve sizan kayit sayisini kaydeder
    def __init__(self, incident_id, asset_id, description, record_count):
        super().__init__(incident_id, asset_id, description)
        self.record_count = record_count

    # Sizan kayit sayisini dondurur
    @property
    def record_count(self):
        return self._record_count

    # Kayit sayisini kontrol edip kaydeder
    @record_count.setter
    def record_count(self, value):
        self._record_count = IncidentBase.check_positive_number(value, "Kayit sayisi")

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

    # Ortak bilgilere sizan kayit sayisini de ekler
    def to_dict(self):
        data = super().to_dict()
        data["record_count"] = self.record_count
        return data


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

    # Olayin durumunu sirayla ilerletir, kapanmis olay degistirilemez
    def update_status(self, incident_id, new_status):
        incident = self.get_incident(incident_id)
        if incident.status == "closed":
            raise ValueError("Kapanmis olayin durumu degistirilemez")
        if not incident.can_change_to(new_status):
            raise ValueError(incident.status + " durumundan " + str(new_status) + " durumuna gecilemez")
        if new_status == "closed":
            incident.close()
        else:
            incident.status = new_status
        print(incident.incident_id, "numarali olayin durumu:", new_status)

    # Olayin onceligini varligin kritikligine gore hesaplar
    def calculate_priority(self, incident_id, asset_criticality):
        incident = self.get_incident(incident_id)
        if asset_criticality not in ["low", "medium", "high"]:
            raise ValueError("Kritiklik low, medium ya da high olmali: " + str(asset_criticality))
        if not incident.is_open():
            raise ValueError("Kapanmis olayin onceligi degistirilemez")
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
            if incident.is_open():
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

    # Olayi depodan siler, sadece kapanmis olay silinebilir
    def delete_incident(self, incident_id):
        incident = self.get_incident(incident_id)
        if incident.is_open():
            raise ValueError("Acik olay silinemez, once kapatilmali")
        self.repository.remove(incident_id)
        print(incident_id, "numarali olay silindi")

    # Olayin onceligini bir seviye yukseltir
    def escalate(self, incident_id):
        incident = self.get_incident(incident_id)
        if not incident.is_open():
            raise ValueError("Kapanmis olayin onceligi degistirilemez")
        incident.raise_priority()
        print(incident_id, "numarali olayin onceligi", incident.priority, "oldu")

    # Ayni varlikta olan olaylari dondurur
    def incidents_by_asset(self, asset_id):
        return self.repository.filter_by_asset(asset_id)

    # Olaylari oncelige gore buyukten kucuge siralar
    def sorted_by_priority(self):
        return sorted(self.repository.get_all(), reverse=True)

    # Acik olaylar icinde onceligi en yuksek olani dondurur, yoksa None
    def most_urgent_open(self):
        open_list = self.list_open()
        if len(open_list) == 0:
            return None
        best = open_list[0]
        for incident in open_list:
            if incident.priority > best.priority:
                best = incident
        return best

    # Kapanan olaylar icinde en uzun sureni dondurur, yoksa None
    def longest_incident(self):
        longest = None
        for incident in self.repository.get_all():
            if incident.closed_at is not None:
                if longest is None or incident.close_hours() > longest.close_hours():
                    longest = incident
        return longest

    # Her durumda kac olay oldugunu sayar
    def status_summary(self):
        result = {"new": 0, "investigating": 0, "contained": 0, "closed": 0}
        for incident in self.repository.get_all():
            result[incident.status] = result[incident.status] + 1
        return result

    # Butun olaylari oncelik sirasina gore rapor olarak yazar
    def print_report(self):
        print("===== OLAY RAPORU =====")
        for incident in self.sorted_by_priority():
            print(incident, "- oncelik:", incident.priority, "-", incident.priority_text())
        print("Toplam olay:", len(self.repository))
        print("Acik olay sayisi:", len(self.list_open()))

    # Butun olaylarin ortalama onceligini hesaplar, depo bossa 0
    def average_priority(self):
        count = len(self.repository)
        if count == 0:
            return 0
        total = 0
        for incident in self.repository.get_all():
            total = total + incident.priority
        return total / count

    # Acik olaylar icinde onceligi 4 ve uzeri olanlari dondurur
    def list_urgent(self):
        result = []
        for incident in self.list_open():
            if incident.priority >= 4:
                result.append(incident)
        return result

    # Butun olaylari JSON dosyasina kaydeder
    def export_incidents(self, file_name):
        self.repository.save_to_json(file_name)
        print(len(self.repository), "olay", file_name, "dosyasina kaydedildi")
