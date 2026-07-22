import { create } from 'zustand';
import axios from 'axios';

export const useAssetStore = create((set, get) => ({
  symbols: [],
  loading: false,
  error: null,
  
  // Fetch symbols from the backend with an optional query
  fetchSymbols: async (query = "", exchange = "", market = "") => {
    set({ loading: true, error: null });
    try {
      // Build query string
      const params = new URLSearchParams();
      if (query) params.append('q', query);
      if (exchange) params.append('exchange', exchange);
      if (market) params.append('market', market);
      
      const res = await axios.get(`http://127.0.0.1:8000/api/market/symbols?${params.toString()}`);
      set({ symbols: res.data, loading: false });
    } catch (err) {
      console.error("Failed to fetch symbols:", err);
      set({ error: "Failed to load symbols", loading: false });
    }
  }
}));
