import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  ActivitySquare, 
  BrainCircuit, 
  Bot, 
  Wrench, 
  LineChart, 
  Settings, 
  BarChart2, 
  Database 
} from 'lucide-react';

const Sidebar = () => {
  const menuItems = [
    { name: 'Dashboard', path: '/', icon: LayoutDashboard },
    { name: 'Charting', path: '/charting', icon: LineChart },
    { name: 'Backtesting', path: '/backtesting', icon: ActivitySquare },
    { name: 'Sentiment', path: '/sentiment', icon: BarChart2 },
    { name: 'Bot Config', path: '/bot', icon: Bot },
    { name: 'Bot Maintenance', path: '/bot-maintenance', icon: Wrench },
    { name: 'Machine Learning', path: '/machine-learning', icon: BrainCircuit },
    { name: 'ML Maintenance', path: '/ml-maintenance', icon: Database },
    { name: 'Settings', path: '/settings', icon: Settings },
  ];

  return (
    <div className="w-64 h-screen bg-[#0a0c10] border-r border-gray-800 flex flex-col fixed left-0 top-0">
      <div className="h-16 flex items-center px-6 border-b border-gray-800">
        <h1 className="text-xl font-bold bg-gradient-to-r from-blue-500 to-emerald-500 bg-clip-text text-transparent">
          MetronTraderMunna
        </h1>
      </div>
      
      <div className="flex-1 overflow-y-auto py-4 px-3 space-y-1">
        {menuItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={({ isActive }) =>
                `flex items-center px-3 py-2.5 rounded-lg transition-all duration-200 group ${
                  isActive 
                    ? 'bg-blue-500/10 text-blue-500' 
                    : 'text-gray-400 hover:bg-gray-800 hover:text-gray-200'
                }`
              }
            >
              <Icon className="w-5 h-5 mr-3" />
              <span className="font-medium text-sm">{item.name}</span>
            </NavLink>
          );
        })}
      </div>
    </div>
  );
};

export default Sidebar;
