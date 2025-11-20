// Types for the application

export interface Candle {
  timestamp: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface TrendlineResult {
  trendline?: number[];
  support?: number[];
  resistance?: number[];
}

export interface Pattern {
  type: string;
  [key: string]: any;
}

export interface Breakout {
  index: number;
  timestamp: number | string;
  type: string;
  direction: string;
  price: number;
  trendline_level: number;
  breakout_size: number;
}

export interface HawkesSignal {
  index: number;
  timestamp: number | string;
  signal: string;
  intensity: number;
  avg_intensity: number;
  mu: number;
  alpha: number;
  beta: number;
}

export interface MCPTResult {
  original_return: number;
  original_sharpe: number;
  original_num_trades: number;
  permuted_mean: number;
  permuted_std: number;
  p_value: number;
  is_significant: boolean;
  n_permutations: number;
  permuted_distribution: number[];
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
}
