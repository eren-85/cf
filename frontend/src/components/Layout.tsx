import React from 'react';
import { Link, Outlet, useLocation } from 'react-router-dom';
import './Layout.css';

const Layout: React.FC = () => {
  const location = useLocation();

  const navItems = [
    { path: '/', label: 'Ana Sayfa' },
    { path: '/trendline', label: 'Trendline Analizi' },
    { path: '/market-structure', label: 'Market Structure' },
    { path: '/patterns', label: 'Pattern Recognition' },
    { path: '/breakout', label: 'Trendline Breakout' },
    { path: '/hawkes', label: 'Volatility Hawkes' },
    { path: '/mcpt', label: 'MCPT Backtesting' },
  ];

  return (
    <div className="layout">
      <nav className="navbar">
        <div className="nav-brand">
          <h1>Technical Analysis Platform</h1>
        </div>
        <ul className="nav-menu">
          {navItems.map((item) => (
            <li key={item.path} className={location.pathname === item.path ? 'active' : ''}>
              <Link to={item.path}>{item.label}</Link>
            </li>
          ))}
        </ul>
      </nav>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
};

export default Layout;
