import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import PriceChart from '../components/PriceChart';
import { Candle } from '../types';
import './Pages.css';

const TrendlinePage: React.FC = () => {
  const [data, setData] = useState<Candle[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [mode, setMode] = useState<'single' | 'high_low'>('high_low');
  const [trendlineData, setTrendlineData] = useState<any>(null);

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

  const detectTrendlines = async () => {
    if (!data.length) return;

    try {
      setLoading(true);
      setError('');

      const payload = mode === 'high_low'
        ? {
            mode: 'high_low',
            high: data.map(d => d.high),
            low: data.map(d => d.low),
            prices: data.map(d => d.close)
          }
        : {
            mode: 'single',
            prices: data.map(d => d.close)
          };

      const response = await api.detectTrendlines(payload);

      if (response.success) {
        setTrendlineData(response.data);
      } else {
        setError(response.error || 'Failed to detect trendlines');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getAdditionalLines = () => {
    if (!trendlineData) return [];

    const lines = [];

    if (mode === 'high_low') {
      if (trendlineData.support) {
        lines.push({
          dataKey: 'support',
          stroke: '#22c55e',
          name: 'Support',
          data: trendlineData.support
        });
      }
      if (trendlineData.resistance) {
        lines.push({
          dataKey: 'resistance',
          stroke: '#ef4444',
          name: 'Resistance',
          data: trendlineData.resistance
        });
      }
    } else {
      if (trendlineData.trendline) {
        lines.push({
          dataKey: 'trendline',
          stroke: '#8b5cf6',
          name: 'Trendline',
          data: trendlineData.trendline
        });
      }
    }

    return lines;
  };

  return (
    <div className="page-container">
      <h1>Trendline Analizi</h1>

      <div className="module-container">
        <div className="controls">
          <h3>Ayarlar</h3>

          <div className="control-group">
            <label>Mod:</label>
            <select value={mode} onChange={(e) => setMode(e.target.value as 'single' | 'high_low')}>
              <option value="high_low">Destek ve Direnç</option>
              <option value="single">Tek Trendline</option>
            </select>
          </div>

          <button onClick={detectTrendlines} disabled={loading || !data.length}>
            {loading ? 'İşleniyor...' : 'Trendline Tespit Et'}
          </button>
        </div>

        {error && <div className="error">{error}</div>}

        {data.length > 0 && (
          <div className="chart-container">
            <h3>Fiyat Grafiği</h3>
            <PriceChart data={data} additionalLines={getAdditionalLines()} />
          </div>
        )}

        {trendlineData && (
          <div className="results-container">
            <h3>Sonuçlar</h3>
            {mode === 'high_low' ? (
              <>
                <div className="result-item">
                  <strong>Destek Çizgisi:</strong> {trendlineData.support ? 'Tespit edildi' : 'Bulunamadı'}
                </div>
                <div className="result-item">
                  <strong>Direnç Çizgisi:</strong> {trendlineData.resistance ? 'Tespit edildi' : 'Bulunamadı'}
                </div>
              </>
            ) : (
              <div className="result-item">
                <strong>Trendline:</strong> {trendlineData.trendline ? 'Tespit edildi' : 'Bulunamadı'}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default TrendlinePage;
