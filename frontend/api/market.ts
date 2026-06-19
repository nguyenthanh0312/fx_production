import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

export interface Instrument {
  id: string;
  symbol: string;
}

export interface OHLCEntry {
  time: string;
  open_price: number;
  high_price: number;
  low_price: number;
  close_price: number;
  symbol?: string;
}

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const getSymbols = async (): Promise<Instrument[]> => {
  const response = await apiClient.get<Instrument[]>('/market/symbols');
  return response.data;
};

export const getSymbolHistory = async (
  symbol: string,
  limit: number = 1000
): Promise<OHLCEntry[]> => {
  const response = await apiClient.get<OHLCEntry[]>(`/market/${symbol}/history`, {
    params: { limit },
  });
  // The backend returns DESC (latest first) to limit rows.
  // For charting, we need ASC (oldest first).
  return response.data.reverse();
};

export const getSymbolDataRange = async (
  symbol: string,
  startDate: string,
  endDate: string
): Promise<OHLCEntry[]> => {
  const response = await apiClient.get<OHLCEntry[]>(`/market/${symbol}`, {
    params: {
      start_date: startDate,
      end_date: endDate,
    },
  });
  // The backend returns ASC (ORDER BY md.time)
  return response.data;
};
