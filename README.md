# Punch Path 🎮

**Duvarları delik açarak geç!** Yenilikçi endless runner oyunu.

## 🎯 Oyun Konsepti

Klasik endless runner'ların aksine **sen kaçmıyorsun, yolu açıyorsun!**

- Oyuncu sabit pozisyonda
- Duvarlar sağdan sola akıyor
- Fare/parmağını sürükleyerek delik Y konumunu ayarla
- Basılı tutarak delik büyür, bırakınca küçülür
- Her duvar "imprint zone"dan geçerken o anki delik boyutunu kaydeder
- Delikten geçemezsen ölürsün!

## 🚀 Hızlı Başlangıç

### Pygame Versiyonu (Prototip)

```bash
# Bağımlılıkları yükle
pip install -r requirements.txt

# Oyunu çalıştır
python punch_path.py
```

### Kontroller

- **Fare hareketi**: Delik Y konumunu ayarla
- **Sol tık BASILI TUT**: Her duvara PUNCH yap! (delik büyür + duvara kaydeder)
- **Sol tık BIRAK**: Delik küçülür, punch yapılmaz
- **Q**: Yarı Zaman (2 sn bullet-time) - Oyunu yavaşlatır
- **W**: Acil Tünel (sıradaki duvara otomatik punch)
- **E**: Delik Takviye (max delik boyu +%50)
- **R**: Ölünce yeniden başlat

**ÖNEMLİ:** Her duvara manuel olarak PUNCH (basılı tut) yapmalısın! Pasif beklersen duvarlar açılmaz.

## 📁 Proje Yapısı

```
punch-path/
├── punch_path.py           # Pygame MVP versiyonu
├── requirements.txt        # Python bağımlılıkları
├── README.md              # Bu dosya
└── Unity/
    ├── Scripts/           # Unity C# scriptleri
    │   ├── GameManager.cs
    │   ├── Wall.cs
    │   ├── PlayerController.cs
    │   ├── WallSpawner.cs
    │   ├── BoosterInventory.cs
    │   ├── IAPManager.cs
    │   └── ShopManager.cs
    ├── UNITY_SETUP.md     # Unity kurulum rehberi
    └── shop_config.json   # Mağaza/IAP yapılandırması
```

## 🎮 Oyun Mekanikleri

### Temel Mekanik

1. **Duvar Akışı**: Duvarlar sağdan sola sürekli akar
2. **Imprint Zone**: Ekranın %50-68 bölgesi - bu bölgede PUNCH yapabilirsin
3. **Delik Kontrolü**:
   - **PUNCH (basılı tut)**: Hem delik 220/sn hızla büyür HEM DE imprint zone'daki duvara kaydedilir
   - **Bırak**: Delik 110/sn hızla küçülür, punch yapılmaz
   - Max boyut: 180px (boost ile 270px)
4. **Manuel Punch Gerekli**: Her duvara aktif olarak tıklayıp punch yapmalısın!
5. **Çarpışma**: Oyuncu delik dışına çıkarsa ölür

### Zorluk Sistemi

- Başlangıç hızı: 160 px/sn
- Hızlanma: 2 px/sn²
- Duvar spawn aralığı: 0.9 sn
- Her 10 duvar sonra max delik boyu azalır (opsiyonel)

### Boost Sistemi

| Boost | Efekt | Süre | Kullanım |
|-------|-------|------|----------|
| **Delik Takviye** | Max delik +%50 | 60 sn | 1 kez |
| **Acil Tünel** | Otomatik delik | Anlık | 1 duvar |
| **Yarı Zaman** | Bullet-time (x0.35) | 2 sn | 1 kez |

## 💰 Ekonomi Sistemi

### Mikro Paketler (1-5 TL)

| Ürün | Fiyat | Açıklama |
|------|-------|----------|
| Tek Devam Hakkı | 1 TL | Run başına max 2 kez |
| 3'lü Devam Paketi | 2 TL | En çok satan |
| Mini Hızlandırıcı | 1 TL | Coin x1.5, 5 dk |
| Delik Takviye x3 | 2 TL | Max delik +%50 |
| Günlük Mini Pass | 3 TL | 3 gün, coin +%20, reklam -%50 |
| Haftalık Pass Lite | 7 TL | 7 gün, coin +%30, reklam kapalı |
| Başlangıç Seti | 3 TL | 5 devam + 1 kozmetik |
| Kozmetik Paketi | 5 TL | Sadece görsel, avantaj yok |

### F2P Dostu

- ✅ Her paralı öğenin **reklamla eşdeğeri** var (günde 3 defa)
- ✅ Tüm içerik **coin ile de alınabilir**
- ✅ **Lootbox yok** - kozmetik seçmeli
- ✅ Boost'lar küçük (%20-30) - kazandırmaz, kolaylaştırır
- ✅ Günlük görevler ve streak sistemi

### Günlük Görevler

1. 60 saniye hayatta kal → 50 coin + rastgele boost
2. 3 mükemmel delik aç → 75 coin + rastgele boost
3. 30 duvar geç → 100 coin + delik takviye

### Streak Sistemi

Ard arda 3 gün giriş → 1 gün Mini Pass hediye

## 🎨 Unity'ye Taşıma

Unity versiyonu için detaylı kurulum rehberi: **[Unity/UNITY_SETUP.md](Unity/UNITY_SETUP.md)**

### Hızlı Özet

1. Unity 2D URP projesi oluştur
2. `Unity/Scripts/` klasöründeki C# dosyalarını `Assets/Scripts/`'e kopyala
3. Unity IAP paketini yükle (Package Manager)
4. Sahneyi kur:
   - GameManager objesi
   - Player objesi (sabit pozisyon)
   - WallSpawner objesi
   - Wall prefab oluştur
   - UI elementleri (skor, coin, boost butonları)
5. Google Play / App Store için IAP ürünlerini tanımla

### Ürün ID'leri

```
pp.continue.1       → Tek Devam (1 TL)
pp.continue.3       → 3'lü Devam (2 TL)
pp.boost.coinmini   → Coin Boost (1 TL)
pp.boost.holeplus.3 → Delik Takviye (2 TL)
pp.pass.mini3       → Mini Pass (3 TL)
pp.pass.weekly7     → Haftalık Pass (5 TL)
pp.starter          → Başlangıç Seti (3 TL)
pp.cosmetic.bundle1 → Kozmetik Paket (5 TL)
```

## 🎯 Neden Farklı?

### Klasik Endless Runner
❌ "Engelden kaç"
❌ Pasif reaksiyon
❌ Sınırlı kontrol

### Punch Path
✅ "Yolu aç"
✅ Aktif planlama
✅ Kaynak yönetimi (delik boyu)
✅ Risk/ödül dengesi

## 📊 Viral Potansiyel

- **"10 duvar üst üste mükemmel delik"** klipleri
- Günlük seed'li hız eğrisi (liderlik tablosu)
- Hızlı döngü (30 sn ortalama run)
- "Bir daha" faktörü yüksek

## 🛠️ Teknik Detaylar

### Pygame (MVP)

- **Dil**: Python 3.8+
- **Framework**: Pygame 2.5.2
- **Çözünürlük**: 420x740 (mobil oran)
- **FPS**: 60

### Unity (Production)

- **Versiyon**: Unity 2021.3+ (LTS)
- **Render**: URP (Universal Render Pipeline)
- **Platform**: Android 5.0+ / iOS 12.0+
- **IAP**: Unity In-App Purchasing

### Performans

- **Hedef**: 60 FPS sabit
- **Duvar pooling**: ObjectPool kullan
- **UI**: Canvas scaler, auto-layout
- **Optimizasyon**: Batching, sprite atlas

## 📝 Lisans

Bu proje MIT lisansı altındadır. Ticari kullanım serbesttir.

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing`)
5. Pull Request açın

## 📞 İletişim

Sorular ve öneriler için Issue açabilirsiniz.

---

**Punch Path** - Duvarları delik açarak aş! 🚀
