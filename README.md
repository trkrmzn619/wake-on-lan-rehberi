# Wake-on-LAN Rehberi / Guide

Kapalı bir bilgisayarı telefondan açmak için Türkçe ve İngilizce, çizimli rehber.
An illustrated Turkish and English guide to powering on a PC from your phone.

**[PDF'i aç / Open the PDF](Wake-on-LAN-Rehberi.pdf)**

## Türkçe

Laptopumu masanın altına monte ettim ve güç düğmesine ulaşmak zor oluyordu. Çözüm Wake-on-LAN oldu. Kurulumda yaptıklarımı bu rehberde topladım.

**İçindekiler:** BIOS ayarları, hızlı başlatmayı kapatma, Ethernet kartı ayarları (Türkçe Windows'taki adlarıyla), MAC adresini bulma, telefon uygulaması, test ve sorun giderme.

**Test durumu:** Yalnızca MSI GF63 Thin 9SC üzerinde denendi. Diğer markaların bilgileri üretici belgelerinden ve kullanıcı forumlarından derlendi. Monster, Casper ve Lenovo IdeaPad / Legion kartları doğrulanmadı.

**Katkı:** Kendi cihazında denediysen model adını ve BIOS menüsündeki ayar adını bir Issue açarak yaz. Fotoğraf eklersen seri numarası ve MAC adresini gizle.

**Sorumluluk:** BIOS ayarlarını değiştirmek kendi sorumluluğundadır.

## English

My laptop is mounted under my desk, so the power button is hard to reach. Wake-on-LAN solved it, and this guide collects the steps I followed.

**Contents:** BIOS settings, turning off Fast Startup, Ethernet adapter settings, finding the MAC address, the phone app, testing and troubleshooting.

**Test status:** tested only on an MSI GF63 Thin 9SC. Other brands are compiled from manufacturer documents and user forums. The Monster, Casper and Lenovo IdeaPad / Legion cards are unverified.

**Contributing:** if you tried it on your device, open an Issue with the model and the BIOS option name. Hide serial numbers and MAC addresses in photos.

**Disclaimer:** you change BIOS settings at your own risk.

## PDF'i yeniden oluşturma / Rebuilding the PDF

Python, `reportlab` ve DejaVu yazı tipleri gerekir. / Requires Python, `reportlab` and the DejaVu fonts.

```
cd kaynak
python3 build.py
```

Yazı tipi yolu Linux içindir, gerekirse `build.py` içindeki `F` değişkenini değiştir. / The font path is for Linux; change `F` in `build.py` if needed.

## Lisans / License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · trkrmzn619

Rehber Claude (yapay zekâ) yardımıyla hazırlandı. Hiçbir üreticiyle bağlantılı değildir.
Made with the help of Claude (AI). Not affiliated with any manufacturer.
