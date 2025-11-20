import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Home from './pages/Home';
import TrendlinePage from './pages/TrendlinePage';
import MarketStructurePage from './pages/MarketStructurePage';
import PatternsPage from './pages/PatternsPage';
import BreakoutPage from './pages/BreakoutPage';
import HawkesPage from './pages/HawkesPage';
import MCPTPage from './pages/MCPTPage';
import './App.css';

const App: React.FC = () => {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="trendline" element={<TrendlinePage />} />
          <Route path="market-structure" element={<MarketStructurePage />} />
          <Route path="patterns" element={<PatternsPage />} />
          <Route path="breakout" element={<BreakoutPage />} />
          <Route path="hawkes" element={<HawkesPage />} />
          <Route path="mcpt" element={<MCPTPage />} />
        </Route>
      </Routes>
    </Router>
  );
};

export default App;
