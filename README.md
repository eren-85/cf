# Technical Analysis Platform

Gelişmiş teknik analiz araçları ve otomasyonları içeren React tabanlı bir trading analiz platformu.

## Özellikler

Bu platform 6 farklı teknik analiz modülü içermektedir:

### 1. Trendline Analizi
- Gradient descent algoritması ile otomatik trendline tespiti
- Destek ve direnç çizgilerinin belirlenmesi
- Tek trendline veya çift trendline (support/resistance) modları

### 2. Market Structure
- Multi-scale market structure analizi
- Local extremes (tepe ve dip noktaları) tespiti
- Hierarchical extremes (çoklu zaman dilimlerinde extreme analizi)
- ATR tabanlı directional change tespiti

### 3. Pattern Recognition
- Klasik teknik analiz formasyonları:
  - Baş-Omuz (Head & Shoulders)
  - Çift Tepe/Dip (Double Top/Bottom)
  - Üçgenler (Triangles)
  - Bayraklar (Flags & Pennants)
- Otomatik destek/direnç seviye tespiti

### 4. Trendline Breakout
- Trendline kırılımlarının otomatik tespiti
- Meta-labeling ile sinyal değerlendirme
- Backtest sonuçları ve performans metrikleri

### 5. Volatility Hawkes
- Hawkes process ile volatilite modelleme
- Self-exciting volatility events tespiti
- Volatilite kümelenmesi analizi
- Trading sinyalleri üretimi

### 6. MCPT (Monte Carlo Permutation Tests)
- Trading stratejilerinin istatistiksel validasyonu
- Donchian Channel ve Moving Average stratejileri
- P-value hesaplaması ve anlamlılık testleri
- Walk-forward analiz desteği

## Kurulum

### Backend Kurulumu

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Backend varsayılan olarak `http://localhost:5000` adresinde çalışacaktır.

### Frontend Kurulumu

```bash
cd frontend
npm install
npm start
```

Frontend varsayılan olarak `http://localhost:3000` adresinde çalışacaktır.

## Kullanım

1. Backend ve frontend'i yukarıdaki adımları izleyerek başlatın
2. Tarayıcınızda `http://localhost:3000` adresine gidin
3. Üst menüden istediğiniz analiz modülünü seçin
4. Her modül örnek veri ile birlikte gelir
5. "Analiz Et" veya benzeri butonlara tıklayarak analizleri çalıştırın

## Teknolojiler

### Backend
- Python 3.8+
- Flask
- NumPy
- Pandas
- SciPy
- scikit-learn

### Frontend
- React 18
- TypeScript
- React Router
- Recharts (grafik görselleştirme)
- Axios (API iletişimi)

## Proje Yapısı

```
/
├── backend/
│   ├── modules/
│   │   ├── trendline/           # Trendline automation
│   │   ├── market_structure/    # Market structure analysis
│   │   ├── technical_analysis/  # Pattern recognition
│   │   ├── trendline_breakout/  # Breakout detection
│   │   ├── volatility_hawkes/   # Hawkes process
│   │   └── mcpt/               # Monte Carlo tests
│   ├── app.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   └── types/             # TypeScript types
│   └── package.json
└── data/
    └── BTCUSDT3600.csv        # Sample data
```

## API Endpoints

### Trendline
- `POST /api/trendline/detect` - Trendline tespiti

### Market Structure
- `POST /api/market-structure/extremes` - Local extremes
- `POST /api/market-structure/hierarchical` - Hierarchical structure

### Technical Analysis
- `POST /api/technical-analysis/patterns` - Pattern tespiti

### Trendline Breakout
- `POST /api/trendline-breakout/detect` - Breakout tespiti

### Volatility Hawkes
- `POST /api/volatility-hawkes/analyze` - Hawkes analizi

### MCPT
- `POST /api/mcpt/test` - Monte Carlo permutation test

## Kaynaklar

Bu proje aşağıdaki GitHub repolarındaki kodlardan esinlenmiştir:

- [TechnicalAnalysisAutomation](https://github.com/neurotrader888/TechnicalAnalysisAutomation)
- [TrendLineAutomation](https://github.com/neurotrader888/TrendLineAutomation)
- [market-structure](https://github.com/neurotrader888/market-structure)
- [mcpt](https://github.com/neurotrader888/mcpt)
- [TrendlineBreakoutMetaLabel](https://github.com/neurotrader888/TrendlineBreakoutMetaLabel)
- [VolatilityHawkes](https://github.com/neurotrader888/VolatilityHawkes)

## Lisans

MIT License

## Geliştirme

Bu proje aktif geliştirme aşamasındadır. Katkıda bulunmak için pull request gönderebilirsiniz.

## Notlar

- Veriler örnek amaçlıdır ve gerçek trading için kullanılmamalıdır
- Stratejiler eğitim amaçlıdır, finansal tavsiye değildir
- Gerçek trading öncesi kapsamlı backtest ve forward test yapılmalıdır
