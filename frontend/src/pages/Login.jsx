import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api/axios';
import { toast } from 'react-hot-toast';
import { Lock } from 'lucide-react';

const Login = () => {
  const [pin, setPin] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    if (!pin) {
      toast.error('Please enter your Master PIN');
      return;
    }
    
    setLoading(true);
    try {
      const response = await api.post('/api/auth/login', { pin });
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
        toast.success('Login Successful');
        navigate('/');
      }
    } catch (error) {
      console.error('Login error', error);
      if (error.response && error.response.status === 401) {
        toast.error('Invalid Master PIN');
      } else {
        toast.error('An error occurred during login');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-950 p-4">
      <div className="max-w-md w-full bg-gray-900/80 backdrop-blur-md border border-gray-800 p-8 rounded-2xl shadow-xl animate-in fade-in zoom-in duration-500">
        <div className="flex flex-col items-center mb-8">
          <div className="w-16 h-16 bg-blue-500/10 rounded-full flex items-center justify-center mb-4">
            <Lock className="w-8 h-8 text-blue-500" />
          </div>
          <h2 className="text-2xl font-bold text-white text-center">MetronTraderMunna</h2>
          <p className="text-gray-400 text-center text-sm mt-2">Enter your Master PIN to unlock dashboard</p>
        </div>

        <form onSubmit={handleLogin} className="space-y-6">
          <div>
            <input
              type="password"
              value={pin}
              onChange={(e) => setPin(e.target.value)}
              placeholder="••••"
              className="w-full bg-gray-950 border border-gray-800 rounded-lg p-4 text-center text-2xl tracking-[1em] text-white outline-none focus:border-blue-500 transition-colors"
              maxLength={8}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-500 text-white font-semibold py-3 rounded-lg transition-colors flex items-center justify-center"
          >
            {loading ? 'Unlocking...' : 'Unlock Dashboard'}
          </button>
        </form>
      </div>
    </div>
  );
};

export default Login;
