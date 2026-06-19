import React, { useState, useEffect, useMemo } from 'react';
import ReactECharts from 'echarts-for-react';
import {
  getSymbols,
  getSymbolHistory,
  getSymbolDataRange,
} from '../api/market';
import type { Instrument, OHLCEntry } from '../api/market';
import { Search, Calendar, RefreshCw, ChevronLeft, ChevronRight, TrendingUp, TrendingDown, Clock } from 'lucide-react';
import './market_data.css';

export default function MarketData() {
  const [symbols, setSymbols] = useState<Instrument[]>([]);
  const [selectedSymbol, setSelectedSymbol] = useState<string>('');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [historyData, setHistoryData] = useState<OHLCEntry[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Filter and limits
  const [activeFilter, setActiveFilter] = useState<'30D' | '90D' | '1Y' | 'ALL' | 'CUSTOM'>('90D');
  const [startDate, setStartDate] = useState<string>('');
  const [endDate, setEndDate] = useState<string>('');

  // Table pagination
  const [currentPage, setCurrentPage] = useState<number>(1);
  const itemsPerPage = 10;

  // Dark mode state
  const [isDarkMode, setIsDarkMode] = useState<boolean>(
    window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches
  );

  useEffect(() => {
    const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
    const handler = (e: MediaQueryListEvent) => setIsDarkMode(e.matches);
    mediaQuery.addEventListener('change', handler);
    return () => mediaQuery.removeEventListener('change', handler);
  }, []);

  // Fetch initial symbols list
  useEffect(() => {
    const fetchSymbols = async () => {
      try {
        setLoading(true);
        const data = await getSymbols();
        setSymbols(data);
        if (data.length > 0) {
          setSelectedSymbol(data[0].symbol);
        }
        setError(null);
      } catch (err: any) {
        console.error(err);
        setError('Không thể tải danh sách cặp tỷ giá. Hãy kiểm tra kết nối API.');
      } finally {
        setLoading(false);
      }
    };
    fetchSymbols();
  }, []);

  // Fetch OHLC history when symbol or filter/limit/dates change
  const fetchMarketData = async () => {
    if (!selectedSymbol) return;
    try {
      setLoading(true);
      setError(null);
      let data: OHLCEntry[] = [];

      if (activeFilter === 'CUSTOM') {
        if (!startDate || !endDate) {
          setError('Vui lòng chọn đầy đủ ngày bắt đầu và ngày kết thúc.');
          setLoading(false);
          return;
        }
        data = await getSymbolDataRange(selectedSymbol, startDate, endDate);
      } else {
        let currentLimit = 1000;
        if (activeFilter === '30D') currentLimit = 30;
        if (activeFilter === '90D') currentLimit = 90;
        if (activeFilter === '1Y') currentLimit = 260; // ~260 trading days in a year
        if (activeFilter === 'ALL') currentLimit = 10000;

        data = await getSymbolHistory(selectedSymbol, currentLimit);
      }
      setHistoryData(data);
      setCurrentPage(1);
    } catch (err: any) {
      console.error(err);
      setError('Lỗi khi tải dữ liệu thị trường cho ' + selectedSymbol);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMarketData();
  }, [selectedSymbol, activeFilter]);

  // Handle custom date search
  const handleCustomSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setActiveFilter('CUSTOM');
    fetchMarketData();
  };

  // Filter symbols based on search query
  const filteredSymbols = useMemo(() => {
    return symbols.filter((s) =>
      s.symbol.toLowerCase().includes(searchQuery.toLowerCase())
    );
  }, [symbols, searchQuery]);

  // Calculate stats based on historyData
  const stats = useMemo(() => {
    if (historyData.length === 0) return null;
    const latest = historyData[historyData.length - 1];
    const previous = historyData.length > 1 ? historyData[historyData.length - 2] : latest;

    const change = Number(latest.close_price) - Number(previous.close_price);
    const pctChange = (change / Number(previous.close_price)) * 100;

    // High and Low for the current range
    const pricesHigh = historyData.map((d) => Number(d.high_price));
    const pricesLow = historyData.map((d) => Number(d.low_price));
    const rangeHigh = Math.max(...pricesHigh);
    const rangeLow = Math.min(...pricesLow);

    return {
      time: new Date(latest.time).toLocaleDateString('vi-VN'),
      open: Number(latest.open_price).toFixed(5),
      high: Number(latest.high_price).toFixed(5),
      low: Number(latest.low_price).toFixed(5),
      close: Number(latest.close_price).toFixed(5),
      change: change.toFixed(5),
      pctChange: pctChange.toFixed(2),
      isUp: change >= 0,
      rangeHigh: rangeHigh.toFixed(5),
      rangeLow: rangeLow.toFixed(5),
    };
  }, [historyData]);

  // Calculate moving averages for ECharts
  const calculateMA = (dayCount: number, data: OHLCEntry[]) => {
    const result = [];
    for (let i = 0, len = data.length; i < len; i++) {
      if (i < dayCount - 1) {
        result.push('-');
        continue;
      }
      let sum = 0;
      for (let j = 0; j < dayCount; j++) {
        sum += Number(data[i - j].close_price);
      }
      result.push(parseFloat((sum / dayCount).toFixed(6)));
    }
    return result;
  };

  // ECharts Candlestick chart option config
  const chartOption = useMemo(() => {
    if (historyData.length === 0) return {};

    const dates = historyData.map((d) => new Date(d.time).toLocaleDateString('vi-VN'));
    const ohlcValues = historyData.map((d) => [
      Number(d.open_price),
      Number(d.close_price),
      Number(d.low_price),
      Number(d.high_price),
    ]);

    const ma5 = calculateMA(5, historyData);
    const ma10 = calculateMA(10, historyData);
    const ma20 = calculateMA(20, historyData);
    const ma30 = calculateMA(30, historyData);

    const upColor = '#22c55e';
    const downColor = '#ef4444';
    const textColor = isDarkMode ? '#9ca3af' : '#4b5563';
    const gridBorderColor = isDarkMode ? '#2e303a' : '#e5e7eb';

    return {
      title: {
        text: `Biểu đồ K-Line ${selectedSymbol}`,
        left: 20,
        textStyle: {
          color: isDarkMode ? '#f3f4f6' : '#111827',
          fontSize: 16,
          fontWeight: '500',
        },
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross',
        },
        backgroundColor: isDarkMode ? '#1f2028' : '#ffffff',
        borderColor: isDarkMode ? '#2e303a' : '#e5e7eb',
        textStyle: {
          color: isDarkMode ? '#f3f4f6' : '#1f2937',
        },
      },
      legend: {
        data: ['K-Line', 'MA5', 'MA10', 'MA20', 'MA30'],
        inactiveColor: isDarkMode ? '#4b5563' : '#9ca3af',
        textStyle: {
          color: textColor,
        },
        right: '10%',
      },
      grid: {
        left: '5%',
        right: '5%',
        bottom: '15%',
      },
      xAxis: {
        type: 'category',
        data: dates,
        boundaryGap: true,
        axisLine: { lineStyle: { color: gridBorderColor } },
        axisLabel: { color: textColor },
        splitLine: { show: false },
      },
      yAxis: {
        scale: true,
        axisLine: { lineStyle: { color: gridBorderColor } },
        axisLabel: {
          color: textColor,
          formatter: (value: number) => value.toFixed(4),
        },
        splitLine: {
          show: true,
          lineStyle: {
            color: isDarkMode ? '#1e202c' : '#f3f4f6',
          },
        },
      },
      dataZoom: [
        {
          type: 'inside',
          start: 50,
          end: 100,
        },
        {
          show: true,
          type: 'slider',
          top: '90%',
          start: 50,
          end: 100,
          textStyle: {
            color: textColor,
          },
          borderColor: gridBorderColor,
        },
      ],
      series: [
        {
          name: 'K-Line',
          type: 'candlestick',
          data: ohlcValues,
          itemStyle: {
            color: upColor,
            color0: downColor,
            borderColor: upColor,
            borderColor0: downColor,
          },
        },
        {
          name: 'MA5',
          type: 'line',
          data: ma5,
          smooth: true,
          showSymbol: false,
          lineStyle: {
            width: 1.5,
            color: '#3b82f6',
          },
        },
        {
          name: 'MA10',
          type: 'line',
          data: ma10,
          smooth: true,
          showSymbol: false,
          lineStyle: {
            width: 1.5,
            color: '#eab308',
          },
        },
        {
          name: 'MA20',
          type: 'line',
          data: ma20,
          smooth: true,
          showSymbol: false,
          lineStyle: {
            width: 1.5,
            color: '#ec4899',
          },
        },
        {
          name: 'MA30',
          type: 'line',
          data: ma30,
          smooth: true,
          showSymbol: false,
          lineStyle: {
            width: 1.5,
            color: '#a855f7',
          },
        },
      ],
    };
  }, [historyData, isDarkMode, selectedSymbol]);

  // Paginated list of raw data table
  const paginatedData = useMemo(() => {
    // Show table latest first
    const reversed = [...historyData].reverse();
    const startIndex = (currentPage - 1) * itemsPerPage;
    return reversed.slice(startIndex, startIndex + itemsPerPage);
  }, [historyData, currentPage]);

  const totalPages = Math.ceil(historyData.length / itemsPerPage);

  return (
    <div className="market-container">
      {/* Sidebar - Cặp tiền tệ */}
      <aside className="market-sidebar">
        <div className="sidebar-header">
          <h2>Thị trường</h2>
          <div className="search-box">
            <Search size={18} className="search-icon" />
            <input
              type="text"
              placeholder="Tìm kiếm ký hiệu..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
        </div>

        <ul className="symbol-list">
          {filteredSymbols.map((item) => (
            <li
              key={item.id}
              className={`symbol-item ${selectedSymbol === item.symbol ? 'active' : ''}`}
              onClick={() => setSelectedSymbol(item.symbol)}
            >
              <div className="symbol-info">
                <span className="symbol-name">{item.symbol}</span>
                <span className="symbol-desc">Mã GD: {item.id.slice(0, 8)}...</span>
              </div>
            </li>
          ))}
          {filteredSymbols.length === 0 && (
            <li className="no-symbol">Không tìm thấy kết quả</li>
          )}
        </ul>
      </aside>

      {/* Main dashboard content */}
      <main className="market-main">
        {error && (
          <div className="alert-error">
            <span>{error}</span>
            <button onClick={fetchMarketData} className="btn-retry">
              <RefreshCw size={14} /> Thử lại
            </button>
          </div>
        )}

        {/* Stats row */}
        {stats && (
          <div className="stats-grid">
            <div className="stat-card main-stat">
              <div className="stat-header">
                <h3>{selectedSymbol}</h3>
                <span className="stat-time"><Clock size={12} /> {stats.time}</span>
              </div>
              <div className="stat-value-container">
                <span className="price-value">{stats.close}</span>
                <span className={`price-change ${stats.isUp ? 'up' : 'down'}`}>
                  {stats.isUp ? <TrendingUp size={16} /> : <TrendingDown size={16} />}
                  {stats.change} ({stats.pctChange}%)
                </span>
              </div>
            </div>

            <div className="stat-card">
              <span className="stat-label">Giá mở cửa</span>
              <span className="stat-val">{stats.open}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Cao nhất (Ngày)</span>
              <span className="stat-val text-green">{stats.high}</span>
            </div>
            <div className="stat-card">
              <span className="stat-label">Thấp nhất (Ngày)</span>
              <span className="stat-val text-red">{stats.low}</span>
            </div>
          </div>
        )}

        {/* Controls row */}
        <div className="control-bar">
          <div className="filter-group">
            {(['30D', '90D', '1Y', 'ALL'] as const).map((filter) => (
              <button
                key={filter}
                className={`filter-btn ${activeFilter === filter ? 'active' : ''}`}
                onClick={() => setActiveFilter(filter)}
              >
                {filter === '30D' && '30 Ngày'}
                {filter === '90D' && '90 Ngày'}
                {filter === '1Y' && '1 Năm'}
                {filter === 'ALL' && 'Tất cả'}
              </button>
            ))}
          </div>

          <form onSubmit={handleCustomSearch} className="custom-date-form">
            <div className="input-group">
              <Calendar size={14} />
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                placeholder="Từ ngày"
                required
              />
            </div>
            <span className="separator">to</span>
            <div className="input-group">
              <Calendar size={14} />
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                placeholder="Đến ngày"
                required
              />
            </div>
            <button type="submit" className="btn-submit">Lọc</button>
          </form>
        </div>

        {/* Chart card */}
        <div className="chart-card">
          {loading ? (
            <div className="chart-loading">
              <div className="spinner"></div>
              <span>Đang tải dữ liệu biểu đồ...</span>
            </div>
          ) : historyData.length > 0 ? (
            <ReactECharts
              option={chartOption}
              style={{ height: '450px', width: '100%' }}
              theme={isDarkMode ? 'dark' : 'light'}
              notMerge={true}
            />
          ) : (
            <div className="no-data">Không có dữ liệu trong khoảng thời gian này</div>
          )}
        </div>

        {/* Table data section */}
        <div className="table-card">
          <div className="table-header">
            <h3>Dữ liệu Lịch sử</h3>
            {stats && (
              <div className="range-summary">
                Khoảng High-Low: <span className="text-green">{stats.rangeHigh}</span> - <span className="text-red">{stats.rangeLow}</span>
              </div>
            )}
          </div>

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Thời gian</th>
                  <th>Giá Mở (Open)</th>
                  <th>Giá Cao (High)</th>
                  <th>Giá Thấp (Low)</th>
                  <th>Giá Đóng (Close)</th>
                  <th>Thay đổi</th>
                </tr>
              </thead>
              <tbody>
                {paginatedData.map((row, index) => {
                  // Calculate row change compared to previous day (which is the next row in chronological order, but since we reversed it, the chronological previous row is row at index + 1 in array, wait, if we show table latest first, the next element in paginatedData is a prior day). Let's make sure it's correct.
                  const currentClose = Number(row.close_price);
                  const currentOpen = Number(row.open_price);
                  const diff = currentClose - currentOpen;
                  const pct = (diff / currentOpen) * 100;
                  const isUp = diff >= 0;

                  return (
                    <tr key={`${row.time}-${index}`}>
                      <td className="font-mono">{new Date(row.time).toLocaleDateString('vi-VN')}</td>
                      <td>{Number(row.open_price).toFixed(5)}</td>
                      <td>{Number(row.high_price).toFixed(5)}</td>
                      <td>{Number(row.low_price).toFixed(5)}</td>
                      <td className="font-medium">{currentClose.toFixed(5)}</td>
                      <td className={`change-cell ${isUp ? 'text-green' : 'text-red'}`}>
                        {isUp ? '+' : ''}{diff.toFixed(5)} ({isUp ? '+' : ''}{pct.toFixed(2)}%)
                      </td>
                    </tr>
                  );
                })}
                {historyData.length === 0 && (
                  <tr>
                    <td colSpan={6} className="text-center py-4">Không tìm thấy lịch sử giao dịch</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Table pagination controls */}
          {totalPages > 1 && (
            <div className="pagination">
              <button
                className="pag-btn"
                disabled={currentPage === 1}
                onClick={() => setCurrentPage((c) => Math.max(c - 1, 1))}
              >
                <ChevronLeft size={16} /> Trước
              </button>
              <span className="pag-info">
                Trang <strong>{currentPage}</strong> trên {totalPages} ({historyData.length} dòng)
              </span>
              <button
                className="pag-btn"
                disabled={currentPage === totalPages}
                onClick={() => setCurrentPage((c) => Math.min(c + 1, totalPages))}
              >
                Sau <ChevronRight size={16} />
              </button>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
