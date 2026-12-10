# Siber Güvenlik Olay Yönetim Sistemi

**Hitit Üniversitesi – Bilgisayar Mühendisliği – Nesne Yönelimli Programlama Dersi Projesi**

| | |
|---|---|
| **Ekip** | 30 – Zeynep-Sevgi |
| **Proje** | Proje 3: Siber Güvenlik Olay Yönetim Sistemi (Cyber Security Incident Management System) |
| **Ekip kişi sayısı** | 2 |

Bu proje bir kurumun bilişim varlıklarını (sunucu, bilgisayar, ağ cihazı vb.) ve bu varlıklarda yaşanan güvenlik olaylarını takip eder. Gerçek bir ağ taraması yapılmaz, bütün veriler simülasyondur.

## Üyeler ve Modüller

| Ad Soyad | GitHub kullanıcı adı | Modül | Klasör |
|---|---|---|---|
| Zeynep Sude Şişman | ZeynepSudez | Modül 1 – Varlık Yönetim Modülü (asset) | `app/modules/module_1` |
| Sevgi Nur Özdemir | osevginur15-cyber | Modül 3 – Olay Yönetim Modülü (incident) | `app/modules/module_3` |

## Bağımlılıklar

- **Python 3.10 veya daha yeni bir sürüm** gerekir. Proje Python 3.10.11 ile denenmiştir.
- **Ek kütüphane yoktur.** Kullanılan modüllerin hepsi Python ile birlikte gelir:
  - `abc` (soyut sınıflar)
  - `datetime` (tarih ve saat)
  - `json` (dosyaya kaydetme)
  - `os` (testlerde dosya silme)
  - `unittest` (testler)
- `pip install` ile bir şey kurmaya gerek yoktur.

Python sürümünü görmek için:
```
python --version
```

## Kurulum

1. Repoyu bilgisayara indirin. İki yoldan biri seçilebilir:
   - GitHub sayfasında **Code → Download ZIP** ile indirip zip dosyasını açın.
   - Ya da git ile indirin:
     ```
     git clone https://github.com/osevginur15-cyber/siber-guvenlik-olay-yonetimi.git
     ```
2. Terminali (komut satırını) açıp **proje ana klasörüne** girin. Bu klasörün içinde `main.py`, `app` ve `tests` bulunur:
   ```
   cd siber-guvenlik-olay-yonetimi
   ```

**Önemli:** Bütün komutlar proje ana klasöründe çalıştırılmalıdır. Bazı bilgisayarlarda `python` yerine `python3` yazmak gerekir.

## Çalıştırma

### 1. Entegrasyon senaryosu (main.py)
```
python main.py
```

### 2. Modül demoları
Varlık modülü (Zeynep):
```
python -m app.modules.module_1.demo
```
Olay modülü (Sevgi):
```
python -m app.modules.module_3.demo
```

### 3. Modül menüleri (klavyeden seçim yapılan program)
Varlık menüsü:
```
python -m app.modules.module_1.menu
```
Olay menüsü:
```
python -m app.modules.module_3.menu
```
Menüden çıkmak için `0` yazılır. Yanlış bir değer girildiğinde program kapanmaz, hata mesajı yazıp menüye geri döner.

### 4. Testler
Bütün testler:
```
python -m unittest
```
Testleri ayrıntılı görmek için:
```
python -m unittest -v
```
Sadece varlık modülünün testleri:
```
python -m unittest tests.test_module_1
```
Sadece olay modülünün testleri:
```
python -m unittest tests.test_module_3
```

**Not:** Demo çalışınca proje klasöründe `varliklar.json` ve `olaylar.json` dosyaları oluşur. Bu dosyalar demonun kaydettiği örnek çıktılardır.

## Klasör Yapısı

```
siber-guvenlik-olay-yonetimi/
├── main.py                     # Entegrasyon senaryosu
├── README.md
├── app/
│   ├── __init__.py
│   └── modules/
│       ├── __init__.py
│       ├── module_1/           # Varlık modülü (Zeynep)
│       │   ├── __init__.py
│       │   ├── base.py
│       │   ├── implementations.py
│       │   ├── repository.py
│       │   ├── menu.py
│       │   └── demo.py
│       └── module_3/           # Olay modülü (Sevgi)
│           ├── __init__.py
│           ├── base.py
│           ├── implementations.py
│           ├── repository.py
│           ├── menu.py
│           └── demo.py
└── tests/
    ├── __init__.py
    ├── test_module_1.py        # Varlık modülü testleri (Zeynep)
    └── test_module_3.py        # Olay modülü testleri (Sevgi)
```

## Modüller Arası Entegrasyon (main.py)

Şartnamedeki **"Olay önceliği, varlığın kritikliği dikkate alınarak hesaplanır (incident → asset)"** adımı uygulanmıştır. `main.py` şu adımları sırayla çalıştırır:

1. **Varlıklar envantere eklenir (asset):** Bir sunucu, bir bilgisayar ve bir ağ cihazı eklenir.
2. **Olaylar kaydedilir ve öncelik hesaplanır (incident → asset):**
   - Her olay için olayın olduğu varlık, varlık deposunda aranır.
   - Olmayan bir varlığa olay kaydı açılamaz.
   - Olayın önceliği, varlığın kritikliğine göre artırılır: `high` için +2, `medium` için +1, `low` için +0.
3. **Acil olayların varlıkları izole edilir (asset):** Önceliği 5 olan açık olayların varlıkları ağdan izole edilir.
4. **Olaylar ilerletilip kapatılır (incident):** Olay durumu new → investigating → contained → closed sırasıyla ilerletilir. Ardından olay ve varlık raporları yazdırılır.

## Kim Neyi Yazdı?

### Zeynep Sude Şişman – module_1 (Varlık Yönetimi)
- `app/modules/module_1/base.py`: `AssetBase` soyut sınıfı
- `app/modules/module_1/implementations.py`:
  - Alt sınıflar: `ServerAsset`, `WorkstationAsset`, `NetworkDeviceAsset`, `CloudAsset`, `IoTDeviceAsset`
  - Servis: `AssetService`
- `app/modules/module_1/repository.py`: `AssetRepository` sınıfı
- `app/modules/module_1/menu.py`: `AssetMenu` sınıfı
- `app/modules/module_1/demo.py`
- `tests/test_module_1.py`
- `main.py` içinde: 1. adım (`add_assets` fonksiyonu) ve 3. adım (`isolate_urgent_assets` fonksiyonu)

### Sevgi Nur Özdemir – module_3 (Olay Yönetimi)
- `app/modules/module_3/base.py`: `IncidentBase` soyut sınıfı
- `app/modules/module_3/implementations.py`:
  - Alt sınıflar: `MalwareIncident`, `PhishingIncident`, `UnauthorizedAccessIncident`, `DDoSIncident`, `DataLeakIncident`
  - Servis: `IncidentService`
- `app/modules/module_3/repository.py`: `IncidentRepository` sınıfı
- `app/modules/module_3/menu.py`: `IncidentMenu` sınıfı
- `app/modules/module_3/demo.py`
- `tests/test_module_3.py`
- `main.py` içinde: 2. adım (`open_incident` fonksiyonu) ve 4. adım (`close_incidents` fonksiyonu)

### Ortak çalışma
- `main.py` içindeki `run_scenario` fonksiyonu ve `README.md` birlikte yazılmıştır.

## Modül 1 – Varlık Yönetimi (Zeynep Sude Şişman)

- **Base class (`AssetBase`):**
  - Özellikler: `asset_id`, `name`, `ip_address`, `owner_unit`, `criticality` (low/medium/high), `status` (active/isolated/retired).
  - Soyut metotlar: `asset_type()` ve `risk_score()`.
- **Alt sınıflar ve kendine özgü özellikleri:**
  - `ServerAsset`: işletim sistemi
  - `WorkstationAsset`: kullanıcı adı
  - `NetworkDeviceAsset`: port sayısı
  - `CloudAsset`: sağlayıcı ve aylık ücret
  - `IoTDeviceAsset`: cihaz cinsi ve fabrika şifresi durumu
- **Kapsülleme:** Bütün özellikler iç alanlarda (`_name` gibi) tutulur ve `@property` / setter ile korunur. Örnek doğrulamalar:
  - IP adresi 4 parçalı olmalı, her parça 0–255 arasında olmalı.
  - Kritiklik sadece low, medium ya da high olabilir.
  - Ad boş olamaz.
  - Port sayısı pozitif olmalı.
- **Sınıf metotları:** `AssetBase.get_asset_count()`, `ServerAsset.from_text()`
- **Statik metotlar:** `AssetBase.is_valid_ip()`, `AssetBase.is_valid_criticality()`, `AssetBase.check_text()`, `AssetBase.check_positive_number()`
- **Çok biçimlilik:**
  1. `risk_score()`: Her varlık türü risk puanını kendine göre hesaplar. `AssetService.total_risk()` bütün varlıkları tek döngüde toplar.
  2. `extra_info()`: Her tür kendine özgü bilgiyi döndürür. `show_info()` aynı çağrıyla her türde farklı bilgi yazar.
  3. `to_dict()`: Her tür `super().to_dict()` ile ortak bilgileri alır ve kendi bilgisini ekler.
- **Servis (`AssetService`):**
  - Varlık ekleme (aynı IP adresi iki varlıkta kullanılamaz)
  - Güncelleme
  - İzole etme ve geri alma
  - Kullanımdan kaldırma ve silme
  - Birime göre listeleme
  - Kritik varlıkları listeleme
  - Risk puanı hesaplama ve raporlar
- **Repository (`AssetRepository`):**
  - Ekleme ve silme
  - ID ve IP ile bulma
  - Kritikliğe, duruma, birime ve türe göre filtreleme
  - Ada göre arama
  - JSON dosyasına kaydetme

## Modül 3 – Olay Yönetimi (Sevgi Nur Özdemir)

- **Base class (`IncidentBase`):**
  - Özellikler: `incident_id`, `asset_id`, `description`, `priority` (1–5), `opened_at`, `closed_at`, `status` (new/investigating/contained/closed).
  - Soyut metotlar: `incident_type()` ve `base_priority()`.
- **Alt sınıflar ve kendine özgü özellikleri:**
  - `MalwareIncident`: dosya özeti
  - `PhishingIncident`: gönderen adresi
  - `UnauthorizedAccessIncident`: kaynak IP
  - `DDoSIncident`: istek sayısı
  - `DataLeakIncident`: sızan kayıt sayısı
- **Kapsülleme:** Bütün özellikler iç alanlarda tutulur ve `@property` / setter ile korunur. Örnek doğrulamalar:
  - Açıklama boş olamaz.
  - Öncelik 1–5 arasında olmalı.
  - E-posta adresinde `@` olmalı.
  - Kapanma zamanı, açılma zamanından önce olamaz.
- **Sınıf metotları:** `IncidentBase.get_incident_count()`, `PhishingIncident.from_text()`
- **Statik metotlar:** `IncidentBase.is_valid_status()`, `IncidentBase.hours_between()`, `IncidentBase.check_text()`, `IncidentBase.check_positive_number()`, `IncidentBase.date_to_text()`
- **Çok biçimlilik:**
  1. `base_priority()` ve `incident_type()`: Her olay türü başlangıç önceliğini ve tür adını kendisi verir. `IncidentService.type_statistics()` bütün olayları tek döngüde sayar.
  2. `extra_info()`: Her tür kendine özgü bilgiyi döndürür. `show_info()` aynı çağrıyla her türde farklı bilgi yazar.
  3. `to_dict()`: Her tür `super().to_dict()` ile ortak bilgileri alır ve kendi bilgisini ekler.
- **Durum geçişi:**
  - Olay sadece ileri gidebilir: new → investigating → contained → closed.
  - Kapanmış olayın durumu değiştirilemez.
- **Servis (`IncidentService`):**
  - Olay oluşturma
  - Durum güncelleme
  - Varlığın kritikliğine göre öncelik hesaplama ve öncelik yükseltme
  - Açık olayları listeleme
  - Türe göre istatistik
  - Ortalama kapanma süresi
  - Raporlar
- **Repository (`IncidentRepository`):**
  - Ekleme ve silme
  - ID ile bulma
  - Duruma, önceliğe, varlığa ve türe göre filtreleme
  - Açıklamaya göre arama
  - JSON dosyasına kaydetme

## Testler

| Dosya | Şartnamedeki test başlıkları |
|---|---|
| `tests/test_module_1.py` | Varlık oluşturma, geçersiz IP biçimi, izolasyon durumu, repository testleri. Ek olarak servis, rapor, menü, sınıf ve statik metot testleri. |
| `tests/test_module_3.py` | Olay oluşturma, durum geçişi, öncelik hesabı, repository testleri. Ek olarak istatistik, kapanma süresi, menü, sınıf ve statik metot testleri. |

Testler Python'un kendi `unittest` modülüyle yazılmıştır. Ek kurulum gerekmez.
