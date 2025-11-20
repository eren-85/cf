import axios from 'axios';
import { Candle, ApiResponse } from '../types';

const API_BASE = '/api';

export const api = {
  // Get sample data
  getSampleData: async (): Promise<ApiResponse<Candle[]>> => {
    const response = await axios.get(`${API_BASE}/sample-data`);
    return response.data;
  },

  // Trendline Detection
  detectTrendlines: async (data: { prices: number[]; mode?: string; high?: number[]; low?: number[] }) => {
    const response = await axios.post(`${API_BASE}/trendline/detect`, data);
    return response.data;
  },

  // Market Structure
  getMarketExtremes: async (data: { prices: number[]; window?: number }) => {
    const response = await axios.post(`${API_BASE}/market-structure/extremes`, data);
    return response.data;
  },

  getHierarchicalExtremes: async (data: { prices: number[]; windows?: number[] }) => {
    const response = await axios.post(`${API_BASE}/market-structure/hierarchical`, data);
    return response.data;
  },

  // Technical Analysis Patterns
  detectPatterns: async (data: { candles: Candle[] }) => {
    const response = await axios.post(`${API_BASE}/technical-analysis/patterns`, data);
    return response.data;
  },

  // Trendline Breakout
  detectBreakouts: async (data: { candles: Candle[] }) => {
    const response = await axios.post(`${API_BASE}/trendline-breakout/detect`, data);
    return response.data;
  },

  // Volatility Hawkes
  analyzeHawkes: async (data: { candles: Candle[] }) => {
    const response = await axios.post(`${API_BASE}/volatility-hawkes/analyze`, data);
    return response.data;
  },

  // MCPT
  runMCPT: async (data: { candles: Candle[]; strategy?: string; n_permutations?: number }) => {
    const response = await axios.post(`${API_BASE}/mcpt/test`, data);
    return response.data;
  },
};
