import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import PriceChart from '../components/PriceChart';
import { Candle, MCPTResult } from '../types';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './Pages.css';

const MCPTPage: React.FC = () => {
  const [data, setData] = useState<Candle[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [strategy, setStrategy] = useState<'donchian' | 'moving_average'>('donchian');
  const [nPermutations, setNPermutations] = useState(1000);
  const [results, setResults] = useState<MCPTResult | null>(null);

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

  const runMCPT = async () => {
    if (!data.length) return;

    try {
      setLoading(true);
      setError('');

      const response = await api.runMCPT({
        candles: data,
        strategy,
        n_permutations: nPermutations
      });

      if (response.success) {
        setResults(response.data);
      } else {
        setError(response.error || 'Failed to run MCPT');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getDistributionData = () => {
    if (!results || !results.permuted_distribution) return [];

    // Create histogram data
    const distribution = results.permuted_distribution;
    const min = Math.min(...distribution);
    const max = Math.max(...distribution);
    const binCount = 20;
    const binSize = (max - min) / binCount;

    const bins = Array(binCount).fill(0);

    distribution.forEach(value => {
      const binIndex = Math.min(Math.floor((value - min) / binSize), binCount - 1);
      bins[binIndex]++;
    });

    return bins.map((count, idx) => ({
      range: `${(min + idx * binSize).toFixed(2)}`,
      count
    }));
  };

  return (
    <div className="page-container">
      <h1>Monte Carlo Permutation Test (MCPT)</h1>

      <div className="module-container">
        <div className="controls">
          <h3>Ayarlar</h3>

          <div className="control-group">
            <label>Strateji:</label>
            <select value={strategy} onChange={(e) => setStrategy(e.target.value as any)}>
              <option value="donchian">Donchian Channel</option>
              <option value="moving_average">Moving Average Crossover</option>
            </select>
          </div>

          <div className="control-group">
            <label>Permutation Sayısı:</label>
            <input
              type="number"
              value={nPermutations}
              onChange={(e) => setNPermutations(Number(e.target.value))}
              min="100"
              max="5000"
              step="100"
            />
          </div>

          <button onClick={runMCPT} disabled={loading || !data.length}>
            {loading ? 'İşleniyor...' : 'MCPT Test Çalıştır'}
          </button>

          <p style={{ color: '#4a5568', marginTop: '1rem', fontSize: '0.9rem' }}>
            MCPT strateji performansının şansa bağlı olup olmadığını test eder.
            P-value &lt; 0.05 ise strateji istatistiksel olarak anlamlıdır.
          </p>
        </div>

        {error && <div className="error">{error}</div>}

        {data.length > 0 && (
          <div className="chart-container">
            <h3>Fiyat Grafiği</h3>
            <PriceChart data={data} />
          </div>
        )}

        {results && (
          <>
            <div className="results-container">
              <h3>Test Sonuçları</h3>

              {results.is_significant ? (
                <div className="success">
                  Strateji istatistiksel olarak anlamlıdır! (p-value &lt; 0.05)
                </div>
              ) : (
                <div className="error">
                  Strateji istatistiksel olarak anlamlı değil. (p-value &gt;= 0.05)
                </div>
              )}

              <div className="result-item">
                <strong>P-Value:</strong> {results.p_value.toFixed(4)}
              </div>
              <div className="result-item">
                <strong>Orijinal Return:</strong> {(results.original_return * 100).toFixed(2)}%
              </div>
              <div className="result-item">
                <strong>Orijinal Sharpe:</strong> {results.original_sharpe.toFixed(4)}
              </div>
              <div className="result-item">
                <strong>Orijinal Trade Sayısı:</strong> {results.original_num_trades}
              </div>
              <div className="result-item">
                <strong>Permuted Mean Return:</strong> {(results.permuted_mean * 100).toFixed(2)}%
              </div>
              <div className="result-item">
                <strong>Permuted Std:</strong> {(results.permuted_std * 100).toFixed(2)}%
              </div>
              <div className="result-item">
                <strong>Test Edilen Permutation:</strong> {results.n_permutations}
              </div>
            </div>

            {results.permuted_distribution && results.permuted_distribution.length > 0 && (
              <div className="chart-container">
                <h3>Return Dağılımı (Permutations)</h3>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={getDistributionData()}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="range" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="count" fill="#8b5cf6" name="Frequency" />
                  </BarChart>
                </ResponsiveContainer>
                <p style={{ color: '#4a5568', fontSize: '0.9rem', marginTop: '0.5rem' }}>
                  Histogram permutasyon testlerinden elde edilen return dağılımını gösterir.
                </p>
              </div>
            )}
          </>
        )}

        {!results && !loading && data.length > 0 && (
          <div className="results-container">
            <p style={{ color: '#4a5568' }}>Henüz test çalıştırılmadı.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default MCPTPage;
