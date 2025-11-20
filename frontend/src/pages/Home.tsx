import React from 'react';
import './Pages.css';

const Home: React.FC = () => {
  return (
    <div className="page-container">
      <h1>Teknik Analiz Platformuna Hoş Geldiniz</h1>

      <div className="info-grid">
        <div className="info-card">
          <h2>Trendline Analizi</h2>
          <p>Gradient descent algoritması ile otomatik trendline tespiti yapın. Destek ve direnç çizgilerini belirleyin.</p>
        </div>

        <div className="info-card">
          <h2>Market Structure</h2>
          <p>Çoklu zaman dilimleri üzerinde piyasa yapısını analiz edin. Local ve hierarchical extremes bulun.</p>
        </div>

        <div className="info-card">
          <h2>Pattern Recognition</h2>
          <p>Baş-omuz, çift tepe/dip, üçgen, bayrak gibi klasik teknik analiz formasyonlarını otomatik tespit edin.</p>
        </div>

        <div className="info-card">
          <h2>Trendline Breakout</h2>
          <p>Trendline kırılımlarını tespit edin ve meta-labeling ile sinyalleri değerlendirin.</p>
        </div>

        <div className="info-card">
          <h2>Volatility Hawkes</h2>
          <p>Hawkes process ile volatilite kümelenmesini modelleyin ve trading sinyalleri üretin.</p>
        </div>

        <div className="info-card">
          <h2>MCPT Backtesting</h2>
          <p>Monte Carlo permutation tests ile trading stratejilerinizi istatistiksel olarak doğrulayın.</p>
        </div>
      </div>

      <div className="getting-started">
        <h2>Başlangıç</h2>
        <p>Yukarıdaki menüden istediğiniz analiz modülünü seçerek başlayabilirsiniz. Her modül örnek veri ile birlikte gelir.</p>
      </div>
    </div>
  );
};

export default Home;
