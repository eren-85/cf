import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import PriceChart from '../components/PriceChart';
import { Candle, HawkesSignal } from '../types';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './Pages.css';

const HawkesPage: React.FC = () => {
  const [data, setData] = useState<Candle[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [signals, setSignals] = useState<HawkesSignal[]>([]);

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

  const analyzeHawkes = async () => {
    if (!data.length) return;

    try {
      setLoading(true);
      setError('');

      const response = await api.analyzeHawkes({
        candles: data
      });

      if (response.success) {
        setSignals(response.data.signals || []);
      } else {
        setError(response.error || 'Failed to analyze Hawkes');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getIntensityData = () => {
    return signals.map(s => ({
      index: s.index,
      intensity: s.intensity,
      avg_intensity: s.avg_intensity
    }));
  };

  const signalCounts = {
    reduce: signals.filter(s => s.signal === 'reduce').length,
    increase: signals.filter(s => s.signal === 'increase').length,
    neutral: signals.filter(s => s.signal === 'neutral').length
  };

  return (
    <div className="page-container">
      <h1>Volatility Hawkes Analizi</h1>

      <div className="module-container">
        <div className="controls">
          <h3>Ayarlar</h3>

          <p style={{ color: '#4a5568' }}>
            Bu modül Hawkes process kullanarak volatilite kümelenmesini modelleyip trading sinyalleri üretir.
          </p>

          <button onClick={analyzeHawkes} disabled={loading || !data.length}>
            {loading ? 'İşleniyor...' : 'Hawkes Analizi Yap'}
          </button>
        </div>

        {error && <div className="error">{error}</div>}

        {data.length > 0 && (
          <div className="chart-container">
            <h3>Fiyat Grafiği</h3>
            <PriceChart data={data} />
          </div>
        )}

        {signals.length > 0 && (
          <>
            <div className="chart-container">
              <h3>Volatility Intensity</h3>
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={getIntensityData()}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="index" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="intensity" fill="#8b5cf6" name="Current Intensity" />
                  <Bar dataKey="avg_intensity" fill="#22c55e" name="Average Intensity" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            <div className="results-container">
              <h3>Sinyal Özeti</h3>
              <div className="result-item">
                <strong>Toplam Sinyal:</strong> {signals.length}
              </div>
              <div className="result-item">
                <strong>Reduce Position:</strong> {signalCounts.reduce} (Yüksek volatilite beklentisi)
              </div>
              <div className="result-item">
                <strong>Increase Position:</strong> {signalCounts.increase} (Düşük volatilite)
              </div>
              <div className="result-item">
                <strong>Neutral:</strong> {signalCounts.neutral}
              </div>

              {signals.length > 0 && (
                <>
                  <h4 style={{ marginTop: '1.5rem', marginBottom: '1rem' }}>Hawkes Parametreleri (Son Sinyal):</h4>
                  <div className="result-item">
                    <strong>μ (mu):</strong> {signals[signals.length - 1].mu.toFixed(4)}
                  </div>
                  <div className="result-item">
                    <strong>α (alpha):</strong> {signals[signals.length - 1].alpha.toFixed(4)}
                  </div>
                  <div className="result-item">
                    <strong>β (beta):</strong> {signals[signals.length - 1].beta.toFixed(4)}
                  </div>
                </>
              )}
            </div>
          </>
        )}

        {signals.length === 0 && !loading && data.length > 0 && (
          <div className="results-container">
            <p style={{ color: '#4a5568' }}>Henüz analiz yapılmadı veya sinyal üretilemedi.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default HawkesPage;
