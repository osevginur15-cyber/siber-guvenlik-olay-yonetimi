from app.modules.module_1.implementations import ServerAsset, WorkstationAsset, NetworkDeviceAsset
from app.modules.module_1.implementations import CloudAsset, IoTDeviceAsset, AssetService
from app.modules.module_1.repository import AssetRepository


# Kullanicinin klavyeden secim yaparak varliklari yonettigi menu
class AssetMenu:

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

    # Kullanicidan evet ya da hayir cevabi ister
    def ask_yes_no(self, message):
        while True:
            value = input(message + " (e/h): ").strip().lower()
            if value == "e":
                return True
            if value == "h":
                return False
            print("Sadece e ya da h yazin.")

    # Secilen ture gore dogru varlik nesnesini olusturur
    def build_asset(self, choice, asset_id, name, ip_address, owner_unit, criticality, extra1, extra2=None):
        if choice == 1:
            return ServerAsset(asset_id, name, ip_address, owner_unit, criticality, extra1)
        elif choice == 2:
            return WorkstationAsset(asset_id, name, ip_address, owner_unit, criticality, extra1)
        elif choice == 3:
            return NetworkDeviceAsset(asset_id, name, ip_address, owner_unit, criticality, extra1)
        elif choice == 4:
            return CloudAsset(asset_id, name, ip_address, owner_unit, criticality, extra1, extra2)
        elif choice == 5:
            return IoTDeviceAsset(asset_id, name, ip_address, owner_unit, criticality, extra1, extra2)
        else:
            raise ValueError("Gecersiz varlik turu: " + str(choice))

    # Ana menuyu ekrana yazar
    def show_menu(self):
        print()
        print("===== VARLIK YONETIM MENUSU =====")
        print("1 - Yeni varlik ekle")
        print("2 - Butun varliklari listele")
        print("3 - Numara ile varlik bul")
        print("4 - Varlik bilgisi guncelle")
        print("5 - Varligi izole et")
        print("6 - Izolasyonu geri al")
        print("7 - Varligi kullanimdan kaldir")
        print("8 - Varligi sil")
        print("9 - Birime gore listele")
        print("10 - Kritik varliklari listele")
        print("11 - Varlik raporu")
        print("0 - Cikis")

    # Kullanicidan bilgileri alip yeni varlik ekler
    def add_asset(self):
        print("Tur secin: 1-Sunucu 2-Bilgisayar 3-Ag Cihazi 4-Bulut Sunucusu 5-Akilli Cihaz")
        choice = self.ask_number("Tur: ")
        if choice < 1 or choice > 5:
            print("Boyle bir tur yok.")
            return
        asset_id = self.ask_number("Varlik numarasi: ")
        name = self.ask_text("Varlik adi: ")
        ip_address = self.ask_text("IP adresi: ")
        owner_unit = self.ask_text("Birim: ")
        criticality = self.ask_text("Kritiklik (low/medium/high): ")
        extra2 = None
        if choice == 1:
            extra1 = self.ask_text("Isletim sistemi: ")
        elif choice == 2:
            extra1 = self.ask_text("Kullanici adi: ")
        elif choice == 3:
            extra1 = self.ask_number("Port sayisi: ")
        elif choice == 4:
            extra1 = self.ask_text("Saglayici: ")
            extra2 = self.ask_number("Aylik ucret: ")
        else:
            extra1 = self.ask_text("Cihaz cinsi: ")
            extra2 = self.ask_yes_no("Fabrika sifresi hala kullaniliyor mu?")
        asset = self.build_asset(choice, asset_id, name, ip_address, owner_unit, criticality, extra1, extra2)
        self.service.add_asset(asset)

    # Depodaki butun varliklari yazar
    def list_assets(self):
        assets = self.service.repository.get_all()
        if len(assets) == 0:
            print("Henuz hic varlik yok.")
            return
        for asset in assets:
            asset.show_info()

    # Numarasi girilen varligi bulup yazar
    def find_asset(self):
        asset_id = self.ask_number("Varlik numarasi: ")
        asset = self.service.get_asset(asset_id)
        asset.show_info()

    # Varligin birimini ve kritikligini gunceller
    def update_asset(self):
        asset_id = self.ask_number("Varlik numarasi: ")
        owner_unit = self.ask_text("Yeni birim: ")
        criticality = self.ask_text("Yeni kritiklik (low/medium/high): ")
        self.service.update_asset(asset_id, owner_unit, criticality)

    # Birimi girilen varliklari yazar
    def list_by_unit(self):
        owner_unit = self.ask_text("Birim: ")
        assets = self.service.list_by_unit(owner_unit)
        print(owner_unit, "biriminde", len(assets), "varlik var.")
        for asset in assets:
            print("  ", asset)

    # Kritikligi high olan varliklari yazar
    def list_critical(self):
        assets = self.service.list_critical()
        print("Kritik varlik sayisi:", len(assets))
        for asset in assets:
            print("  ", asset)

    # Secilen menu maddesini calistirir, cikis secilirse False dondurur
    def handle_choice(self, choice):
        if choice == 1:
            self.add_asset()
        elif choice == 2:
            self.list_assets()
        elif choice == 3:
            self.find_asset()
        elif choice == 4:
            self.update_asset()
        elif choice == 5:
            self.service.isolate_asset(self.ask_number("Varlik numarasi: "))
        elif choice == 6:
            self.service.restore_asset(self.ask_number("Varlik numarasi: "))
        elif choice == 7:
            self.service.retire_asset(self.ask_number("Varlik numarasi: "))
        elif choice == 8:
            self.service.delete_asset(self.ask_number("Varlik numarasi: "))
        elif choice == 9:
            self.list_by_unit()
        elif choice == 10:
            self.list_critical()
        elif choice == 11:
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
        print("Varlik menusunden cikildi.")


# Dosya dogrudan calistirilinca bos bir depo ile menuyu acar, Ctrl+C ile kapatilabilir
if __name__ == "__main__":
    menu = AssetMenu(AssetService(AssetRepository()))
    try:
        menu.run()
    except (KeyboardInterrupt, EOFError):
        print()
        print("Program kapatildi.")
