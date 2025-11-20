import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import PriceChart from '../components/PriceChart';
import { Candle } from '../types';
import './Pages.css';

const PatternsPage: React.FC = () => {
  const [data, setData] = useState<Candle[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [patterns, setPatterns] = useState<any>(null);

  useEffect(() => {
    loadSampleData();
  }, []);

  const loadSampleData = async () => {
    try {
      setLoading(true);
      const response = await api.getSampleData();
      if (response.success && response.data) {
        setData(response.data);
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const detectPatterns = async () => {
    if (!data.length) return;

    try {
      setLoading(true);
      setError('');

      const response = await api.detectPatterns({
        candles: data
      });

      if (response.success) {
        setPatterns(response.data.patterns);
      } else {
        setError(response.error || 'Failed to detect patterns');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const renderPatternResults = () => {
    if (!patterns) return null;

    return (
      <div className="results-container">
        <h3>Tespit Edilen Patternler</h3>

        {patterns.head_and_shoulders && patterns.head_and_shoulders.length > 0 && (
          <div className="result-item">
            <strong>Baş-Omuz (Head & Shoulders):</strong> {patterns.head_and_shoulders.length} adet tespit edildi
          </div>
        )}

        {patterns.double_top && patterns.double_top.length > 0 && (
          <div className="result-item">
            <strong>Çift Tepe (Double Top):</strong> {patterns.double_top.length} adet tespit edildi
          </div>
        )}

        {patterns.double_bottom && patterns.double_bottom.length > 0 && (
          <div className="result-item">
            <strong>Çift Dip (Double Bottom):</strong> {patterns.double_bottom.length} adet tespit edildi
          </div>
        )}

        {patterns.triangles && patterns.triangles.length > 0 && (
          <div>
            <div className="result-item">
              <strong>Üçgenler (Triangles):</strong> {patterns.triangles.length} adet tespit edildi
            </div>
            {patterns.triangles.map((triangle: any, idx: number) => (
              <div key={idx} className="result-item" style={{ marginLeft: '1rem' }}>
                Type: {triangle.type}
              </div>
            ))}
          </div>
        )}

        {patterns.flags && patterns.flags.length > 0 && (
          <div className="result-item">
            <strong>Bayraklar (Flags):</strong> {patterns.flags.length} adet tespit edildi
          </div>
        )}

        {patterns.support_resistance && (
          <div>
            <div className="result-item">
              <strong>Destek Seviyeleri:</strong> {patterns.support_resistance.support?.length || 0} adet
              {patterns.support_resistance.support?.map((level: number, idx: number) => (
                <span key={idx}> - ${level.toFixed(2)}</span>
              ))}
            </div>
            <div className="result-item">
              <strong>Direnç Seviyeleri:</strong> {patterns.support_resistance.resistance?.length || 0} adet
              {patterns.support_resistance.resistance?.map((level: number, idx: number) => (
                <span key={idx}> - ${level.toFixed(2)}</span>
              ))}
            </div>
            <div className="result-item">
              <strong>Mevcut Fiyat:</strong> ${patterns.support_resistance.current_price?.toFixed(2)}
            </div>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="page-container">
      <h1>Pattern Recognition</h1>

      <div className="module-container">
        <div className="controls">
          <h3>Ayarlar</h3>

          <p style={{ color: '#4a5568' }}>
            Bu modül klasik teknik analiz formasyonlarını otomatik olarak tespit eder.
          </p>

          <button onClick={detectPatterns} disabled={loading || !data.length}>
            {loading ? 'İşleniyor...' : 'Patternleri Tespit Et'}
          </button>
        </div>

        {error && <div className="error">{error}</div>}

        {data.length > 0 && (
          <div className="chart-container">
            <h3>Fiyat Grafiği</h3>
            <PriceChart data={data} />
          </div>
        )}

        {renderPatternResults()}
      </div>
    </div>
  );
};

export default PatternsPage;
