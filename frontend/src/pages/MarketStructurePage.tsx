import React, { useState, useEffect } from 'react';
import { api } from '../services/api';
import PriceChart from '../components/PriceChart';
import { Candle } from '../types';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import './Pages.css';

const MarketStructurePage: React.FC = () => {
  const [data, setData] = useState<Candle[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [window, setWindow] = useState(5);
  const [extremes, setExtremes] = useState<any>(null);
  const [hierarchicalData, setHierarchicalData] = useState<any>(null);
  const [showHierarchical, setShowHierarchical] = useState(false);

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

  const analyzeExtremes = async () => {
    if (!data.length) return;

    try {
      setLoading(true);
      setError('');

      const response = await api.getMarketExtremes({
        prices: data.map(d => d.close),
        window
      });

      if (response.success) {
        setExtremes(response.data.extremes);
      } else {
        setError(response.error || 'Failed to analyze extremes');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const analyzeHierarchical = async () => {
    if (!data.length) return;

    try {
      setLoading(true);
      setError('');

      const response = await api.getHierarchicalExtremes({
        prices: data.map(d => d.close),
        windows: [5, 10, 20]
      });

      if (response.success) {
        setHierarchicalData(response.data.hierarchy);
        setShowHierarchical(true);
      } else {
        setError(response.error || 'Failed to analyze hierarchical structure');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getScatterData = () => {
    if (!extremes || !extremes.peaks || !extremes.troughs) return [];

    const peaks = extremes.peaks.map((idx: number, i: number) => ({
      index: idx,
      price: extremes.peak_values[i],
      type: 'Peak'
    }));

    const troughs = extremes.troughs.map((idx: number, i: number) => ({
      index: idx,
      price: extremes.trough_values[i],
      type: 'Trough'
    }));

    return [...peaks, ...troughs];
  };

  return (
    <div className="page-container">
      <h1>Market Structure Analizi</h1>

      <div className="module-container">
        <div className="controls">
          <h3>Ayarlar</h3>

          <div className="control-group">
            <label>Window Size:</label>
            <input
              type="number"
              value={window}
              onChange={(e) => setWindow(Number(e.target.value))}
              min="3"
              max="20"
            />
          </div>

          <button onClick={analyzeExtremes} disabled={loading || !data.length} style={{ marginRight: '1rem' }}>
            {loading ? 'İşleniyor...' : 'Local Extremes Analiz Et'}
          </button>

          <button onClick={analyzeHierarchical} disabled={loading || !data.length}>
            {loading ? 'İşleniyor...' : 'Hierarchical Analiz Et'}
          </button>
        </div>

        {error && <div className="error">{error}</div>}

        {data.length > 0 && (
          <div className="chart-container">
            <h3>Fiyat Grafiği</h3>
            <PriceChart data={data} />
          </div>
        )}

        {extremes && extremes.peaks && extremes.troughs && (
          <>
            <div className="chart-container">
              <h3>Extremes (Peaks & Troughs)</h3>
              <ResponsiveContainer width="100%" height={400}>
                <ScatterChart>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="index" name="Index" />
                  <YAxis dataKey="price" name="Price" />
                  <Tooltip cursor={{ strokeDasharray: '3 3' }} />
                  <Legend />
                  <Scatter name="Peaks" data={getScatterData().filter(d => d.type === 'Peak')} fill="#ef4444" />
                  <Scatter name="Troughs" data={getScatterData().filter(d => d.type === 'Trough')} fill="#22c55e" />
                </ScatterChart>
              </ResponsiveContainer>
            </div>

            <div className="results-container">
              <h3>Sonuçlar</h3>
              <div className="result-item">
                <strong>Toplam Peaks:</strong> {extremes.peaks.length}
              </div>
              <div className="result-item">
                <strong>Toplam Troughs:</strong> {extremes.troughs.length}
              </div>
            </div>
          </>
        )}

        {showHierarchical && hierarchicalData && (
          <div className="results-container">
            <h3>Hierarchical Structure</h3>
            {Object.keys(hierarchicalData).map((key) => {
              const tfData = hierarchicalData[key];
              return (
                <div key={key} className="result-item">
                  <strong>{key}:</strong> {tfData.peaks?.length || 0} peaks, {tfData.troughs?.length || 0} troughs
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default MarketStructurePage;
