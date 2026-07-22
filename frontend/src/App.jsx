import React from 'react';
import { HashRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Charting from './pages/Charting';
import Backtesting from './pages/Backtesting';
import Sentiment from './pages/Sentiment';
import BotConfig from './pages/BotConfig';
import BotMaintenance from './pages/BotMaintenance';
import MachineLearning from './pages/MachineLearning';
import MLMaintenance from './pages/MLMaintenance';
import Settings from './pages/Settings';
import Login from './pages/Login';
import { Toaster } from 'react-hot-toast';

const ProtectedRoute = ({ children }) => {
  const token = localStorage.getItem('token');
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

function App() {
  return (
    <>
      <Toaster position="top-right" />
      <HashRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
            <Route index element={<Dashboard />} />
            <Route path="charting" element={<Charting />} />
            <Route path="backtesting" element={<Backtesting />} />
            <Route path="sentiment" element={<Sentiment />} />
            <Route path="bot" element={<BotConfig />} />
            <Route path="bot-maintenance" element={<BotMaintenance />} />
            <Route path="machine-learning" element={<MachineLearning />} />
            <Route path="ml-maintenance" element={<MLMaintenance />} />
            <Route path="settings" element={<Settings />} />
          </Route>
        </Routes>
      </HashRouter>
    </>
  );
}

export default App;
