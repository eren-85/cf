import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import PriceChart from '../components/PriceChart';
import { Candle, Breakout } from '../types';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './Pages.css';

const BreakoutPage: React.FC = () => {
  const [data, setData] = useState<Candle[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [breakouts, setBreakouts] = useState<Breakout[]>([]);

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

  const detectBreakouts = async () => {
    if (!data.length) return;

    try {
      setLoading(true);
      setError('');

      const response = await api.detectBreakouts({
        candles: data
      });

      if (response.success) {
        setBreakouts(response.data.breakouts || []);
      } else {
        setError(response.error || 'Failed to detect breakouts');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getScatterData = () => {
    return breakouts.map(b => ({
      index: b.index,
      price: b.price,
      type: b.direction === 'bullish' ? 'Bullish' : 'Bearish'
    }));
  };

  const bullishBreakouts = breakouts.filter(b => b.direction === 'bullish');
  const bearishBreakouts = breakouts.filter(b => b.direction === 'bearish');

  return (
    <div className="page-container">
      <h1>Trendline Breakout Analizi</h1>

      <div className="module-container">
        <div className="controls">
          <h3>Ayarlar</h3>

          <p style={{ color: '#4a5568' }}>
            Bu modül trendline kırılımlarını (breakout) tespit eder ve meta-labeling ile değerlendirir.
          </p>

          <button onClick={detectBreakouts} disabled={loading || !data.length}>
            {loading ? 'İşleniyor...' : 'Breakout Tespit Et'}
          </button>
        </div>

        {error && <div className="error">{error}</div>}

        {data.length > 0 && (
          <div className="chart-container">
            <h3>Fiyat Grafiği</h3>
            <PriceChart data={data} />
          </div>
        )}

        {breakouts.length > 0 && (
          <>
            <div className="chart-container">
              <h3>Breakout Noktaları</h3>
              <ResponsiveContainer width="100%" height={400}>
                <ScatterChart>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="index" name="Index" />
                  <YAxis dataKey="price" name="Price" />
                  <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                  <Legend />
                  <Scatter
                    name="Bullish Breakouts"
                    data={getScatterData().filter(d => d.type === 'Bullish')}
                    fill="#22c55e"
                  />
                  <Scatter
                    name="Bearish Breakouts"
                    data={getScatterData().filter(d => d.type === 'Bearish')}
                    fill="#ef4444"
                  />
                </ScatterChart>
              </ResponsiveContainer>
            </div>

            <div className="results-container">
              <h3>Sonuçlar</h3>
              <div className="result-item">
                <strong>Toplam Breakout:</strong> {breakouts.length}
              </div>
              <div className="result-item">
                <strong>Bullish Breakout:</strong> {bullishBreakouts.length}
              </div>
              <div className="result-item">
                <strong>Bearish Breakout:</strong> {bearishBreakouts.length}
              </div>

              <h4 style={{ marginTop: '1.5rem', marginBottom: '1rem' }}>Detaylar:</h4>
              {breakouts.slice(0, 10).map((breakout, idx) => (
                <div key={idx} className="result-item">
                  <strong>{breakout.direction === 'bullish' ? '📈' : '📉'} {breakout.type}:</strong>
                  {' '}Index: {breakout.index}, Price: ${breakout.price.toFixed(2)},
                  Size: {(breakout.breakout_size * 100).toFixed(2)}%
                </div>
              ))}
            </div>
          </>
        )}

        {breakouts.length === 0 && !loading && data.length > 0 && (
          <div className="results-container">
            <p style={{ color: '#4a5568' }}>Henüz analiz yapılmadı veya breakout tespit edilemedi.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default BreakoutPage;
