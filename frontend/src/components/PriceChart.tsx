import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Candle } from '../types';

interface PriceChartProps {
  data: Candle[];
  additionalLines?: Array<{
    dataKey: string;
    stroke: string;
    name: string;
    data?: number[];
  }>;
}

const PriceChart: React.FC<PriceChartProps> = ({ data, additionalLines = [] }) => {
  // Prepare chart data
  const chartData = data.map((candle, idx) => {
    const item: any = {
      index: idx,
      timestamp: new Date(candle.timestamp * 1000).toLocaleString(),
      close: candle.close,
      high: candle.high,
      low: candle.low,
    };

    // Add additional line data
    additionalLines.forEach((line) => {
      if (line.data && line.data[idx] !== undefined) {
        item[line.dataKey] = line.data[idx];
      }
    });

    return item;
  });

  return (
    <ResponsiveContainer width="100%" height={400}>
      <LineChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="index" />
        <YAxis domain={['auto', 'auto']} />
        <Tooltip />
        <Legend />
        <Line type="monotone" dataKey="close" stroke="#8884d8" name="Close Price" dot={false} />
        {additionalLines.map((line) => (
          <Line
            key={line.dataKey}
            type="monotone"
            dataKey={line.dataKey}
            stroke={line.stroke}
            name={line.name}
            dot={false}
            strokeWidth={2}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
};

export default PriceChart;
