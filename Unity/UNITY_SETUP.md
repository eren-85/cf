# Unity Setup Rehberi - Punch Path

Bu dosya, Unity projesini kurmak için gereken adımları içerir.

## 1. Unity Projesi Oluşturma

1. Unity Hub'ı aç
2. "New Project" → "2D URP" template seç
3. Proje adı: "PunchPath"
4. Konumu belirle ve oluştur

## 2. Script'leri İçe Aktar

`Unity/Scripts/` klasöründeki tüm `.cs` dosyalarını Unity projesindeki `Assets/Scripts/` klasörüne kopyala:

- GameManager.cs
- Wall.cs
- PlayerController.cs
- WallSpawner.cs
- BoosterInventory.cs
- IAPManager.cs
- ShopManager.cs

## 3. Unity IAP Paketini Yükle

1. Window → Package Manager
2. "Unity Registry" seçili olsun
3. "In-App Purchasing" paketi ara
4. Install tıkla

## 4. Sahne Kurulumu

### 4.1 GameManager Objesi

1. Hierarchy → Create Empty → "GameManager" adını ver
2. GameManager script'ini ekle
3. Inspector'da ayarları gir:
   - Base Speed: 160
   - Acceleration: 2
   - Base Gap: 84
   - Max Hole Size: 180
   - Spawn Interval: 0.9

### 4.2 Player Objesi

1. Hierarchy → Create Empty → "Player"
2. Add Component → Circle Collider 2D (isteğe bağlı)
3. Add Component → Sprite Renderer (beyaz daire)
4. PlayerController script'ini ekle
5. Position: (2.5, 0, 0) - ekranın sağ tarafında sabit

### 4.3 WallSpawner Objesi

1. Hierarchy → Create Empty → "WallSpawner"
2. WallSpawner script'ini ekle
3. Spawn X: 10 (ekran dışı sağ)

### 4.4 Wall Prefab Oluşturma

1. Hierarchy → Create Empty → "Wall"
2. Wall script'ini ekle
3. İki child objesi ekle:
   - "TopPart" (Sprite Renderer)
   - "BottomPart" (Sprite Renderer)
4. Her ikisine de solid renk sprite ekle (gri dikdörtgen)
5. Wall objesini Prefabs klasörüne sürükle
6. Hierarchy'den sil
7. WallSpawner'ın Wall Prefab alanına ata

### 4.5 UI Kurulumu

1. Canvas oluştur (sağ tık → UI → Canvas)
2. Canvas → Add Component → CanvasScaler → Scale With Screen Size
3. UI elementleri ekle:
   - Score Text (sol üst)
   - Coins Text (sol üst)
   - Speed Text (sol üst)
   - Boost buttons (alt)
   - Death screen panel (ortada, başta kapalı)

### 4.6 Shop UI (İsteğe Bağlı)

1. Canvas altında "ShopPanel" oluştur
2. ScrollView ekle
3. Shop item prefab hazırla:
   - Background panel
   - Title Text
   - Description Text
   - Price Text
   - Buy Button

## 5. GameManager Referanslarını Bağla

GameManager objesini seç, Inspector'da:
- Player: Player objesini sürükle
- Wall Spawner: WallSpawner objesini sürükle
- Inventory: BoosterInventory script'i GameManager'a ekle

## 6. Kamera Ayarları

1. Main Camera seç
2. Projection: Orthographic
3. Size: 5 (isteğe bağlı, ekran boyutuna göre ayarla)
4. Background: Koyu renk (16, 17, 22)

## 7. IAP Manager Kurulumu

1. Hierarchy → Create Empty → "IAPManager"
2. IAPManager script'ini ekle
3. GameManager ve Inventory referanslarını bağla

## 8. Build Ayarları

### Android için:

1. File → Build Settings
2. Platform: Android seç, "Switch Platform"
3. Player Settings:
   - Company Name: Şirket adın
   - Product Name: Punch Path
   - Bundle Identifier: com.yourcompany.punchpath
   - Minimum API Level: Android 5.0 (API 21)

### iOS için:

1. File → Build Settings
2. Platform: iOS seç
3. Player Settings:
   - Bundle Identifier: com.yourcompany.punchpath
   - Target minimum iOS: 12.0

## 9. Google Play / App Store Ayarları

### Google Play Console:

1. In-App Products oluştur:
   - pp.continue.1 → Managed product → 1 TL
   - pp.continue.3 → Managed product → 2 TL
   - pp.boost.coinmini → Consumable → 1 TL
   - pp.boost.holeplus.3 → Consumable → 2 TL
   - pp.pass.mini3 → Consumable → 3 TL
   - pp.pass.weekly7 → Consumable → 5 TL
   - pp.starter → Consumable → 3 TL
   - pp.cosmetic.bundle1 → Consumable → 5 TL

### App Store Connect:

1. In-App Purchases oluştur
2. Aynı ürün ID'lerini kullan
3. Fiyat tier'lerini ayarla

## 10. Test

1. Play butonuna bas
2. Fare ile delik kontrolünü test et
3. **ÖNEMLİ**: Sol tık BASILI tutarak her duvara PUNCH yapmalısın! Pasif beklersen duvarlar açılmaz
4. Q/W/E tuşları ile boost'ları test et
5. Duvar geçişlerini ve çarpışmaları kontrol et

### Manuel Punch Mekaniği

- Oyuncu mouse basılı tutmalı ki imprint zone'daki duvarlara punch yapabilsin
- Eğer mouse basılı değilse duvar açılmaz ve oyuncu ölür
- Bu aktif oynanış gerektirir!

## Notlar

- Imprint zone görsel ipucu eklemek için GameManager'da Gizmos çizebilirsin
- Particle effect'ler eklemek için Unity Particle System kullan
- Ses efektleri için AudioSource component'leri ekle
- Skor sistemi için leaderboard entegrasyonu (Google Play Games Services / Game Center)

## Sorun Giderme

**Duvarlar spawn olmuyor:**
- WallSpawner'ın wallPrefab alanının dolu olduğundan emin ol
- GameManager referanslarının bağlı olduğunu kontrol et

**Çarpışma algılanmıyor:**
- Wall.cs içinde playerX değerinin doğru hesaplandığını kontrol et
- Imprint zone koordinatlarını Scene view'de Gizmos ile kontrol et

**IAP çalışmıyor:**
- Unity IAP paketi yüklü mü kontrol et
- Product ID'lerin doğru yazıldığından emin ol
- Test cihazında Google Play / App Store'a bağlı ol
