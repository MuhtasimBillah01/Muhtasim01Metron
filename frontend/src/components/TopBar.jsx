import React from 'react';
import { Bell, Search, User } from 'lucide-react';

const TopBar = () => {
  return (
    <div className="h-16 bg-[#0a0c10]/80 backdrop-blur-md border-b border-gray-800 flex items-center justify-between px-6 sticky top-0 z-10">
      <div className="flex items-center bg-gray-900 rounded-lg px-3 py-1.5 border border-gray-800 w-96">
        <Search className="w-4 h-4 text-gray-500 mr-2" />
        <input 
          type="text" 
          placeholder="Search pairs, bots, or settings..." 
          className="bg-transparent border-none outline-none text-sm text-gray-300 w-full placeholder-gray-500"
        />
      </div>

      <div className="flex items-center space-x-4">
        <button className="relative p-2 text-gray-400 hover:text-gray-200 transition-colors">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-blue-500 rounded-full"></span>
        </button>
        <div className="flex items-center space-x-2 pl-4 border-l border-gray-800 cursor-pointer">
          <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-emerald-500 flex items-center justify-center">
            <User className="w-4 h-4 text-white" />
          </div>
          <span className="text-sm font-medium text-gray-300 hidden sm:block">Trader Admin</span>
        </div>
      </div>
    </div>
  );
};

export default TopBar;
