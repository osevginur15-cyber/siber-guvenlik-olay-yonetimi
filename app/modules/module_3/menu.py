from app.modules.module_3.implementations import MalwareIncident, PhishingIncident, UnauthorizedAccessIncident
from app.modules.module_3.implementations import DDoSIncident, DataLeakIncident, IncidentService
from app.modules.module_3.repository import IncidentRepository


# Kullanicinin klavyeden secim yaparak olaylari yonettigi menu
class IncidentMenu:

    # Menunun kullanacagi servisi kaydeder
    def __init__(self, service):
        self.service = service

    # Kullanicidan bos olmayan bir yazi ister
    def ask_text(self, message):
        while True:
            value = input(message).strip()
            if value != "":
                return value
            print("Bos birakilamaz, tekrar deneyin.")

    # Kullanicidan sayi ister, sayi girilene kadar tekrar sorar
    def ask_number(self, message):
        while True:
            value = input(message).strip()
            try:
                return int(value)
            except ValueError:
                print("Lutfen bir sayi girin.")

    # Secilen ture gore dogru olay nesnesini olusturur
    def build_incident(self, choice, incident_id, asset_id, description, extra):
        if choice == 1:
            return MalwareIncident(incident_id, asset_id, description, extra)
        elif choice == 2:
            return PhishingIncident(incident_id, asset_id, description, extra)
        elif choice == 3:
            return UnauthorizedAccessIncident(incident_id, asset_id, description, extra)
        elif choice == 4:
            return DDoSIncident(incident_id, asset_id, description, extra)
        elif choice == 5:
            return DataLeakIncident(incident_id, asset_id, description, extra)
        else:
            raise ValueError("Gecersiz olay turu: " + str(choice))

    # Ana menuyu ekrana yazar
    def show_menu(self):
        print()
        print("===== OLAY YONETIM MENUSU =====")
        print("1 - Yeni olay kaydet")
        print("2 - Butun olaylari listele")
        print("3 - Numara ile olay bul")
        print("4 - Olay durumunu ilerlet")
        print("5 - Olay onceligini yukselt")
        print("6 - Onceligi varlik kritikligine gore hesapla")
        print("7 - Acik olaylari listele")
        print("8 - Olay turlerine gore istatistik")
        print("9 - Durumlara gore ozet")
        print("10 - Ortalama kapanma suresi")
        print("11 - Kapanmis olayi sil")
        print("12 - Olay raporu")
        print("0 - Cikis")

    # Kullanicidan bilgileri alip yeni olay kaydeder
    def add_incident(self):
        print("Tur secin: 1-Zararli Yazilim 2-Oltalama 3-Izinsiz Giris 4-Servis Engelleme 5-Veri Sizintisi")
        choice = self.ask_number("Tur: ")
        if choice < 1 or choice > 5:
            print("Boyle bir tur yok.")
            return
        incident_id = self.ask_number("Olay numarasi: ")
        asset_id = self.ask_number("Olayin oldugu varlik numarasi: ")
        description = self.ask_text("Aciklama: ")
        if choice == 1:
            extra = self.ask_text("Dosya ozeti: ")
        elif choice == 2:
            extra = self.ask_text("Gonderen e-posta adresi: ")
        elif choice == 3:
            extra = self.ask_text("Kaynak IP adresi: ")
        elif choice == 4:
            extra = self.ask_number("Gelen istek sayisi: ")
        else:
            extra = self.ask_number("Sizan kayit sayisi: ")
        incident = self.build_incident(choice, incident_id, asset_id, description, extra)
        self.service.create_incident(incident)

    # Depodaki butun olaylari yazar
    def list_incidents(self):
        incidents = self.service.repository.get_all()
        if len(incidents) == 0:
            print("Henuz hic olay yok.")
            return
        for incident in incidents:
            incident.show_info()

    # Numarasi girilen olayi bulup yazar
    def find_incident(self):
        incident_id = self.ask_number("Olay numarasi: ")
        incident = self.service.get_incident(incident_id)
        incident.show_info()

    # Olayin durumunu kullanicinin yazdigi yeni duruma gecirir
    def change_status(self):
        incident_id = self.ask_number("Olay numarasi: ")
        new_status = self.ask_text("Yeni durum (investigating/contained/closed): ")
        self.service.update_status(incident_id, new_status)

    # Olayin onceligini varligin kritikligine gore yeniden hesaplar
    def calculate_priority(self):
        incident_id = self.ask_number("Olay numarasi: ")
        criticality = self.ask_text("Varligin kritikligi (low/medium/high): ")
        priority = self.service.calculate_priority(incident_id, criticality)
        print("Yeni oncelik:", priority)

    # Kapanmamis olaylari yazar
    def list_open(self):
        incidents = self.service.list_open()
        print("Acik olay sayisi:", len(incidents))
        for incident in incidents:
            print("  ", incident)

    # Olay turlerine gore sayilari yazar
    def show_type_statistics(self):
        stats = self.service.type_statistics()
        for name in stats:
            print("  ", name, ":", stats[name])

    # Durumlara gore olay sayilarini yazar
    def show_status_summary(self):
        summary = self.service.status_summary()
        for status in summary:
            print("  ", status, ":", summary[status])

    # Secilen menu maddesini calistirir, cikis secilirse False dondurur
    def handle_choice(self, choice):
        if choice == 1:
            self.add_incident()
        elif choice == 2:
            self.list_incidents()
        elif choice == 3:
            self.find_incident()
        elif choice == 4:
            self.change_status()
        elif choice == 5:
            self.service.escalate(self.ask_number("Olay numarasi: "))
        elif choice == 6:
            self.calculate_priority()
        elif choice == 7:
            self.list_open()
        elif choice == 8:
            self.show_type_statistics()
        elif choice == 9:
            self.show_status_summary()
        elif choice == 10:
            print("Ortalama kapanma suresi:", round(self.service.average_close_time(), 2), "saat")
        elif choice == 11:
            self.service.delete_incident(self.ask_number("Olay numarasi: "))
        elif choice == 12:
            self.service.print_report()
        elif choice == 0:
            return False
        else:
            print("Gecersiz secim.")
        return True

    # Menuyu cikis secilene kadar calistirir, hatalarda program kapanmaz
    def run(self):
        running = True
        while running:
            self.show_menu()
            choice = self.ask_number("Seciminiz: ")
            try:
                running = self.handle_choice(choice)
            except (ValueError, TypeError) as error:
                print("Hata:", error)
        print("Olay menusunden cikildi.")


# Dosya dogrudan calistirilinca bos bir depo ile menuyu acar, Ctrl+C ile kapatilabilir
if __name__ == "__main__":
    menu = IncidentMenu(IncidentService(IncidentRepository()))
    try:
        menu.run()
    except (KeyboardInterrupt, EOFError):
        print()
        print("Program kapatildi.")
