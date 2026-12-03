from app.modules.module_3.implementations import MalwareIncident, PhishingIncident, UnauthorizedAccessIncident

# Ornek olaylar olusturuluyor
malware = MalwareIncident(1, 1, "Sunucuda virus bulundu", "a1b2c3")
phishing = PhishingIncident(2, 2, "Sahte banka maili", "banka@sahte.com")
access = UnauthorizedAccessIncident(3, 1, "Gece yarisi izinsiz giris", "10.0.0.99")

# Hepsi ayni listede, her biri kendi turunu ve onceligini veriyor
incidents = [malware, phishing, access]
for incident in incidents:
    incident.show_info()

# Bir olayi kapatip tekrar bakiyoruz
phishing.close()
phishing.show_info()
