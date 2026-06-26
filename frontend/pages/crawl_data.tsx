import React, { useState, useEffect, useCallback } from 'react';
import {
  Play,
  RefreshCw,
  Calendar,
  Clock,
  Trash2,
  Pause,
  PlayCircle,
  CheckCircle2,
  AlertCircle,
  Database,
  Layers,
} from 'lucide-react';
import {
  getCrawlScripts,
  runCrawlScript,
  runAllCrawlScripts,
  getSchedules,
  createSchedule,
  deleteSchedule,
  pauseSchedule,
  resumeSchedule,
  getCrawlLogs,
  getFailedJobs,
} from '../api/crawl';
import type { CrawlScript, ScheduleJob, CrawlLog, FailedJob } from '../api/crawl';
import './crawl_data.css';

interface ToastState {
  show: boolean;
  message: string;
  type: 'success' | 'error';
}

export default function CrawlData() {
  // Navigation tabs: 'collect' (manual & scheduler), 'logs' (unified history), 'failures' (failed jobs logs)
  const [activeTab, setActiveTab] = useState<'collect' | 'logs' | 'failures'>('collect');

  // Backend state
  const [scripts, setScripts] = useState<CrawlScript[]>([]);
  const [schedules, setSchedules] = useState<ScheduleJob[]>([]);
  const [logs, setLogs] = useState<CrawlLog[]>([]);
  const [failedJobs, setFailedJobs] = useState<FailedJob[]>([]);

  // Loading & Error states
  const [loadingScripts, setLoadingScripts] = useState<boolean>(false);
  const [loadingSchedules, setLoadingSchedules] = useState<boolean>(false);
  const [loadingLogs, setLoadingLogs] = useState<boolean>(false);
  const [loadingFailures, setLoadingFailures] = useState<boolean>(false);
  const [runningScript, setRunningScript] = useState<string | null>(null);
  const [runningAll, setRunningAll] = useState<boolean>(false);

  // Script status tracks for local cards: 'idle' | 'running' | 'success' | 'error'
  const [scriptStatuses, setScriptStatuses] = useState<Record<string, 'idle' | 'running' | 'success' | 'error'>>({});
  const [scriptResults, setScriptResults] = useState<Record<string, { count: number; duration: number; data?: any }>>({});
  const [visibleResultScripts, setVisibleResultScripts] = useState<Record<string, boolean>>({});
  const [sessionCrawlResults, setSessionCrawlResults] = useState<any[]>([]);

  // Form states for creating a schedule
  const [selectedScriptForSchedule, setSelectedScriptForSchedule] = useState<string>('');
  const [scheduleType, setScheduleType] = useState<'interval' | 'cron'>('interval');
  const [intervalMinutes, setIntervalMinutes] = useState<number>(10);
  const [cronDayOfWeek, setCronDayOfWeek] = useState<string>('*');
  const [cronHour, setCronHour] = useState<number>(8);
  const [cronMinute, setCronMinute] = useState<number>(0);

  // Auto-refresh states for logs
  const [autoRefreshLogs, setAutoRefreshLogs] = useState<boolean>(true);

  // Toast state
  const [toast, setToast] = useState<ToastState>({ show: false, message: '', type: 'success' });

  // Show Toast helper
  const showToast = useCallback((message: string, type: 'success' | 'error') => {
    setToast({ show: true, message, type });
    setTimeout(() => {
      setToast((prev) => ({ ...prev, show: false }));
    }, 4000);
  }, []);

  // Fetch initial configs
  const fetchData = useCallback(async () => {
    setLoadingScripts(true);
    setLoadingSchedules(true);
    try {
      const availableScripts = await getCrawlScripts();
      setScripts(availableScripts);
      if (availableScripts.length > 0) {
        setSelectedScriptForSchedule(availableScripts[0].name);
      }

      const activeSchedules = await getSchedules();
      setSchedules(activeSchedules);
    } catch (err: any) {
      console.error(err);
      showToast('Không thể kết nối đến API backend.', 'error');
    } finally {
      setLoadingScripts(false);
      setLoadingSchedules(false);
    }
  }, [showToast]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Fetch logs
  const fetchLogs = useCallback(async () => {
    setLoadingLogs(true);
    try {
      const data = await getCrawlLogs(50, 0);
      setLogs(data);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoadingLogs(false);
    }
  }, []);

  // Fetch failures
  const fetchFailures = useCallback(async () => {
    setLoadingFailures(true);
    try {
      const data = await getFailedJobs(50, 0);
      setFailedJobs(data);
    } catch (err: any) {
      console.error(err);
    } finally {
      setLoadingFailures(false);
    }
  }, []);

  useEffect(() => {
    if (activeTab === 'logs') {
      fetchLogs();
    } else if (activeTab === 'failures') {
      fetchFailures();
    }
  }, [activeTab, fetchLogs, fetchFailures]);

  // Auto-refresh logs if enabled
  useEffect(() => {
    if (!autoRefreshLogs) return;

    const timer = setInterval(() => {
      if (activeTab === 'logs') {
        fetchLogs();
      } else if (activeTab === 'failures') {
        fetchFailures();
      }
    }, 10000); // 10 seconds

    return () => clearInterval(timer);
  }, [activeTab, autoRefreshLogs, fetchLogs, fetchFailures]);

  // Handle single script run
  const handleRunScript = async (scriptName: string) => {
    if (runningScript || runningAll) return;
    setRunningScript(scriptName);
    setScriptStatuses((prev) => ({ ...prev, [scriptName]: 'running' }));

    try {
      const result = await runCrawlScript(scriptName);
      if (result.status === 'success') {
        setScriptStatuses((prev) => ({ ...prev, [scriptName]: 'success' }));
        setScriptResults((prev) => ({
          ...prev,
          [scriptName]: { count: result.data_count, duration: result.duration_seconds, data: result.data },
        }));
        
        // Append to session crawl results
        const rawData = result.data;
        const dataList = Array.isArray(rawData) ? rawData : (rawData ? [rawData] : []);
        const scriptInfo = scripts.find((s) => s.name === scriptName);
        const newItems = dataList.map((item: any) => ({
          ...item,
          script_display_name: scriptInfo?.display_name || scriptName,
          asset_type: scriptInfo?.asset_type || item.asset_type || 'unknown',
          crawl_session_time: new Date().toLocaleTimeString('vi-VN')
        }));
        setSessionCrawlResults((prev) => [...newItems, ...prev]);

        setVisibleResultScripts((prev) => ({ ...prev, [scriptName]: true }));
        showToast(`Thu thập thành công: ${result.message}`, 'success');
      } else {
        setScriptStatuses((prev) => ({ ...prev, [scriptName]: 'error' }));
        showToast(`Thu thập thất bại: ${result.message}`, 'error');
      }
    } catch (err: any) {
      console.error(err);
      setScriptStatuses((prev) => ({ ...prev, [scriptName]: 'error' }));
      showToast(`Có lỗi xảy ra khi chạy script ${scriptName}.`, 'error');
    } finally {
      setRunningScript(null);
      // Reload logs in background if we're on logs tab
      if (activeTab === 'logs') fetchLogs();
    }
  };

  // Handle run all scripts
  const handleRunAll = async () => {
    if (runningScript || runningAll) return;
    setRunningAll(true);

    // Set all script statuses to running
    const initialStatuses: Record<string, 'running'> = {};
    scripts.forEach((s) => {
      initialStatuses[s.name] = 'running';
    });
    setScriptStatuses(initialStatuses);

    try {
      const result = await runAllCrawlScripts();
      showToast(
        `Hoàn thành! Thành công: ${result.success_count}, Thất bại: ${result.error_count}. Tổng số data: ${result.total_data_count}`,
        result.error_count === 0 ? 'success' : 'error'
      );

      // Update statuses based on individual results
      const newStatuses: Record<string, 'success' | 'error'> = {};
      const newResults: Record<string, { count: number; duration: number; data?: any }> = {};
      const newVisible: Record<string, boolean> = {};
      const allNewItems: any[] = [];
      const nowStr = new Date().toLocaleTimeString('vi-VN');

      result.results.forEach((r) => {
        newStatuses[r.script_name] = r.status;
        newResults[r.script_name] = { count: r.data_count, duration: r.duration_seconds, data: r.data };
        if (r.status === 'success') {
          newVisible[r.script_name] = true;
          const rawData = r.data;
          const dataList = Array.isArray(rawData) ? rawData : (rawData ? [rawData] : []);
          const scriptInfo = scripts.find((s) => s.name === r.script_name);
          dataList.forEach((item: any) => {
            allNewItems.push({
              ...item,
              script_display_name: scriptInfo?.display_name || r.script_name,
              asset_type: scriptInfo?.asset_type || item.asset_type || 'unknown',
              crawl_session_time: nowStr
            });
          });
        }
      });

      setScriptStatuses(newStatuses);
      setScriptResults(newResults);
      setVisibleResultScripts((prev) => ({ ...prev, ...newVisible }));
      if (allNewItems.length > 0) {
        setSessionCrawlResults((prev) => [...allNewItems, ...prev]);
      }
    } catch (err: any) {
      console.error(err);
      showToast('Có lỗi xảy ra khi chạy tất cả scripts.', 'error');
      // Reset statuses to error
      const errStatuses: Record<string, 'error'> = {};
      scripts.forEach((s) => {
        errStatuses[s.name] = 'error';
      });
      setScriptStatuses(errStatuses);
    } finally {
      setRunningAll(false);
      if (activeTab === 'logs') fetchLogs();
    }
  };

  // Handle schedule creation
  const handleCreateSchedule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedScriptForSchedule) return;

    setLoadingSchedules(true);
    try {
      const payload: any = {
        script_name: selectedScriptForSchedule,
        schedule_type: scheduleType,
      };

      if (scheduleType === 'interval') {
        payload.interval_minutes = intervalMinutes;
      } else {
        payload.day_of_week = cronDayOfWeek;
        payload.hour = cronHour;
        payload.minute = cronMinute;
      }

      await createSchedule(payload);
      showToast('Đặt lịch thành công!', 'success');

      // Refresh schedules list
      const activeSchedules = await getSchedules();
      setSchedules(activeSchedules);
    } catch (err: any) {
      console.error(err);
      showToast('Không thể tạo lịch thu thập.', 'error');
    } finally {
      setLoadingSchedules(false);
    }
  };

  // Handle schedule controls
  const handleDeleteSchedule = async (jobId: string) => {
    if (!window.confirm('Bạn có chắc chắn muốn xóa lịch này không?')) return;
    try {
      await deleteSchedule(jobId);
      showToast('Đã xóa lịch thành công.', 'success');
      setSchedules((prev) => prev.filter((s) => s.job_id !== jobId));
    } catch (err: any) {
      console.error(err);
      showToast('Lỗi khi xóa lịch.', 'error');
    }
  };

  const handlePauseSchedule = async (jobId: string) => {
    try {
      await pauseSchedule(jobId);
      showToast('Đã tạm dừng lịch.', 'success');
      setSchedules((prev) =>
        prev.map((s) => (s.job_id === jobId ? { ...s, is_paused: true, next_run_time: 'Paused' } : s))
      );
    } catch (err: any) {
      console.error(err);
      showToast('Lỗi khi tạm dừng lịch.', 'error');
    }
  };

  const handleResumeSchedule = async (jobId: string) => {
    try {
      await resumeSchedule(jobId);
      showToast('Đã kích hoạt lại lịch.', 'success');
      // Fetch full list again to update next run time
      const activeSchedules = await getSchedules();
      setSchedules(activeSchedules);
    } catch (err: any) {
      console.error(err);
      showToast('Lỗi khi kích hoạt lại lịch.', 'error');
    }
  };

  return (
    <div className="crawl-container">
      {/* Toast Notification */}
      {toast.show && (
        <div className={`crawl-toast toast-${toast.type}`}>
          {toast.type === 'success' ? <CheckCircle2 size={16} /> : <AlertCircle size={16} />}
          <span>{toast.message}</span>
        </div>
      )}

      {/* Loading Modal for running all scripts */}
      {runningAll && (
        <div className="crawl-all-overlay">
          <div className="crawl-all-modal">
            <div className="crawl-spinner"></div>
            <h3>Đang thu thập toàn bộ dữ liệu</h3>
            <p>Vui lòng đợi trong giây lát. Hệ thống đang tuần tự thực thi tất cả các script crawl...</p>
          </div>
        </div>
      )}

      {/* Page Header */}
      <header className="crawl-page-header">
        <div>
          <h1>Thu thập dữ liệu thị trường</h1>
          <p>Quản lý, thực thi thủ công hoặc tự động lập lịch thu thập dữ liệu về MongoDB</p>
        </div>
        <button
          type="button"
          className="btn-collect-all"
          onClick={handleRunAll}
          disabled={runningAll || !!runningScript}
        >
          <Layers size={16} />
          Thu thập tất cả
        </button>
      </header>

      {/* Section Navigation Tabs */}
      <nav className="section-tabs">
        <button
          type="button"
          className={`section-tab ${activeTab === 'collect' ? 'active' : ''}`}
          onClick={() => setActiveTab('collect')}
        >
          <Database size={15} />
          Thu thập & Lập lịch
        </button>
        <button
          type="button"
          className={`section-tab ${activeTab === 'logs' ? 'active' : ''}`}
          onClick={() => setActiveTab('logs')}
        >
          <Clock size={15} />
          Lịch sử log
        </button>
        <button
          type="button"
          className={`section-tab ${activeTab === 'failures' ? 'active' : ''}`}
          onClick={() => setActiveTab('failures')}
        >
          <AlertCircle size={15} />
          Lỗi job
          {failedJobs.length > 0 && <span className="tab-badge">{failedJobs.length}</span>}
        </button>
      </nav>

      {/* Section 1: Collect & Schedule */}
      {activeTab === 'collect' && (
        <>
          {/* Script Cards Grid */}
          <div className="script-cards-grid">
            {loadingScripts
              ? Array.from({ length: 4 }).map((_, i) => (
                  <div key={i} className="script-card skeleton-card">
                    <div style={{ height: '150px' }}></div>
                  </div>
                ))
              : scripts.map((script) => {
                  const status = scriptStatuses[script.name] || 'idle';
                  const result = scriptResults[script.name];

                  return (
                    <div key={script.name} className="script-card">
                      <div className="script-card-header">
                        <span className="script-card-icon">{script.icon}</span>
                        <span className={`script-card-status status-${status}`}>
                          {status === 'running' && <div className="crawl-spinner"></div>}
                          {status === 'idle' && 'Sẵn sàng'}
                          {status === 'running' && 'Đang chạy...'}
                          {status === 'success' && 'Hoàn thành'}
                          {status === 'error' && 'Thất bại'}
                        </span>
                      </div>
                      <h3 className="script-card-title">{script.display_name}</h3>
                      <p className="script-card-desc">{script.description}</p>
                      <div className="script-card-meta">
                        <span>File: <code>{script.filename}</code></span>
                      </div>

                      <button
                        type="button"
                        className="btn-crawl"
                        onClick={() => handleRunScript(script.name)}
                        disabled={!!runningScript || runningAll}
                      >
                        <Play size={14} />
                        Thu thập
                      </button>

                      {status === 'success' && result && (
                        <div className="crawl-result-info-wrapper">
                          <div className="crawl-result-info">
                            <span>
                              Số lượng: <strong className="result-count">{result.count}</strong>
                            </span>
                            <span className="result-time">{result.duration}s</span>
                          </div>
                          <button
                            type="button"
                            className={`btn-view-results ${visibleResultScripts[script.name] ? 'active' : ''}`}
                            onClick={() => setVisibleResultScripts((prev) => ({
                              ...prev,
                              [script.name]: !prev[script.name]
                            }))}
                          >
                            {visibleResultScripts[script.name] ? 'Ẩn kết quả' : 'Xem kết quả'}
                          </button>
                        </div>
                      )}
                    </div>
                  );
                })}
          </div>

          {sessionCrawlResults.length > 0 && (
            <div className="crawl-results-table-section">
              <div className="section-header">
                <h3>
                  <Database size={18} />
                  Dữ liệu thu thập trong phiên hoạt động ({sessionCrawlResults.length} bản ghi)
                </h3>
                <button
                  type="button"
                  className="btn-close-results"
                  onClick={() => setSessionCrawlResults([])}
                >
                  Xóa lịch sử phiên
                </button>
              </div>
              <div className="results-table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Phân loại</th>
                      <th>Ký hiệu</th>
                      <th>Giá cuối / Ask</th>
                      <th>Bid</th>
                      <th>Cao nhất</th>
                      <th>Thấp nhất</th>
                      <th>Thay đổi / Tỷ lệ</th>
                      <th>Thời gian cào</th>
                      <th>Nguồn</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sessionCrawlResults.map((item: any, idx: number) => {
                      const assetTypeMap: Record<string, string> = {
                        'forex': 'Forex',
                        'index': 'Chỉ số',
                        'metal': 'Kim loại',
                        'commodity': 'Hàng hóa'
                      };
                      const typeLabel = assetTypeMap[item.asset_type] || item.script_display_name || 'Khác';
                      const symbol = item.symbol || '-';
                      const price = item.price || item.ask || '-';
                      const bid = item.bid || '-';
                      const high = item.high || '-';
                      const low = item.low || '-';
                      const change = item.change || item.change_rate || '-';
                      const timestamp = item.timestamp || item.crawl_session_time || '-';
                      const source = item.source || '-';
                      return (
                        <tr key={idx}>
                          <td>
                            <span className={`asset-badge ${item.asset_type || ''}`}>
                              {typeLabel}
                            </span>
                          </td>
                          <td className="font-bold">{symbol}</td>
                          <td className="font-semibold">{price}</td>
                          <td>{bid}</td>
                          <td className="text-green">{high}</td>
                          <td className="text-red">{low}</td>
                          <td className={change.toString().startsWith('-') ? 'text-red' : 'text-green'}>
                            {change}
                          </td>
                          <td className="font-mono text-xs">
                            {timestamp} {item.crawl_session_time ? `(${item.crawl_session_time})` : ''}
                          </td>
                          <td><code>{source}</code></td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          <div className="schedule-section">
            {/* Scheduler Config Form */}
            <div className="schedule-form-card">
              <h3>
                <Calendar size={18} />
                Tạo lịch thu thập tự động mới
              </h3>
              <form onSubmit={handleCreateSchedule} className="schedule-form">
                <div className="form-field">
                  <label htmlFor="script-select">Chọn dữ liệu</label>
                  <select
                    id="script-select"
                    value={selectedScriptForSchedule}
                    onChange={(e) => setSelectedScriptForSchedule(e.target.value)}
                  >
                    {scripts.map((s) => (
                      <option key={s.name} value={s.name}>
                        {s.display_name}
                      </option>
                    ))}
                    <option value="crawl_all">Tất cả dữ liệu</option>
                  </select>
                </div>

                <div className="form-field">
                  <label htmlFor="schedule-type-select">Loại đặt lịch</label>
                  <select
                    id="schedule-type-select"
                    value={scheduleType}
                    onChange={(e) => setScheduleType(e.target.value as 'interval' | 'cron')}
                  >
                    <option value="interval">Lặp định kỳ (Interval)</option>
                    <option value="cron">Hẹn giờ cố định (Cron)</option>
                  </select>
                </div>

                {scheduleType === 'interval' ? (
                  <div className="form-field">
                    <label htmlFor="interval-select">Tần suất</label>
                    <select
                      id="interval-select"
                      value={intervalMinutes}
                      onChange={(e) => setIntervalMinutes(Number(e.target.value))}
                    >
                      <option value="5">Mỗi 5 phút</option>
                      <option value="10">Mỗi 10 phút</option>
                      <option value="30">Mỗi 30 phút</option>
                      <option value="60">Mỗi 1 giờ</option>
                      <option value="360">Mỗi 6 giờ</option>
                      <option value="1440">Mỗi 24 giờ</option>
                    </select>
                  </div>
                ) : (
                  <>
                    <div className="form-field">
                      <label htmlFor="cron-days">Các ngày</label>
                      <select
                        id="cron-days"
                        value={cronDayOfWeek}
                        onChange={(e) => setCronDayOfWeek(e.target.value)}
                      >
                        <option value="*">Mỗi ngày</option>
                        <option value="mon-fri">Từ Thứ 2 - Thứ 6</option>
                        <option value="sat,sun">Cuối tuần (T7, CN)</option>
                        <option value="mon">Chỉ Thứ 2</option>
                      </select>
                    </div>

                    <div className="form-field">
                      <label htmlFor="cron-hour">Giờ</label>
                      <input
                        id="cron-hour"
                        type="number"
                        min={0}
                        max={23}
                        value={cronHour}
                        onChange={(e) => setCronHour(Number(e.target.value))}
                      />
                    </div>

                    <div className="form-field">
                      <label htmlFor="cron-minute">Phút</label>
                      <input
                        id="cron-minute"
                        type="number"
                        min={0}
                        max={59}
                        value={cronMinute}
                        onChange={(e) => setCronMinute(Number(e.target.value))}
                      />
                    </div>
                  </>
                )}

                <button
                  type="submit"
                  className="btn-schedule"
                  disabled={loadingSchedules || scripts.length === 0}
                >
                  Thiết lập lịch
                </button>
              </form>
            </div>

            {/* Schedules Table */}
            <div className="schedule-table-card">
              <div className="schedule-table-header">
                <h3>Danh sách lịch thu thập hiện tại</h3>
                <button
                  type="button"
                  className="btn-refresh"
                  onClick={async () => {
                    setLoadingSchedules(true);
                    try {
                      setSchedules(await getSchedules());
                    } catch (e) {
                    } finally {
                      setLoadingSchedules(false);
                    }
                  }}
                >
                  <RefreshCw size={13} /> Làm mới
                </button>
              </div>

              <div className="schedule-table-wrapper">
                {schedules.length === 0 ? (
                  <div className="no-schedules">Không có lịch thu thập nào đang chạy</div>
                ) : (
                  <table>
                    <thead>
                      <tr>
                        <th>Tên Công Việc</th>
                        <th>Dữ Liệu</th>
                        <th>Loại Lập Lịch</th>
                        <th>Chi Tiết Tần Suất / Hẹn Giờ</th>
                        <th>Lần Chạy Tiếp Theo</th>
                        <th>Thao Tác</th>
                      </tr>
                    </thead>
                    <tbody>
                      {schedules.map((job) => {
                        const matchedScript = scripts.find((s) => s.name === job.script_name);
                        const displayName = matchedScript ? matchedScript.display_name : job.script_name;

                        return (
                          <tr key={job.job_id}>
                            <td className="font-medium">{job.name}</td>
                            <td>{displayName}</td>
                            <td>
                              <span
                                className={`schedule-type-badge ${
                                  job.type === 'interval' ? 'badge-interval' : 'badge-cron'
                                }`}
                              >
                                {job.type === 'interval' ? 'Interval' : 'Cron'}
                              </span>
                            </td>
                            <td>
                              {job.type === 'interval'
                                ? `Mỗi ${job.interval_minutes} phút`
                                : `Vào lúc ${job.hour}:${String(job.minute).padStart(2, '0')} (${
                                    job.day_of_week === '*'
                                      ? 'Hàng ngày'
                                      : job.day_of_week === 'mon-fri'
                                      ? 'Thứ 2-6'
                                      : job.day_of_week
                                  })`}
                            </td>
                            <td>
                              {job.is_paused ? (
                                <span className="paused-text">Đang tạm dừng</span>
                              ) : (
                                <span className="font-mono">{job.next_run_time}</span>
                              )}
                            </td>
                            <td>
                              <div className="schedule-actions">
                                {job.is_paused ? (
                                  <button
                                    type="button"
                                    className="btn-action success"
                                    title="Kích hoạt lại"
                                    onClick={() => handleResumeSchedule(job.job_id)}
                                  >
                                    <PlayCircle size={14} />
                                  </button>
                                ) : (
                                  <button
                                    type="button"
                                    className="btn-action"
                                    title="Tạm dừng"
                                    onClick={() => handlePauseSchedule(job.job_id)}
                                  >
                                    <Pause size={14} />
                                  </button>
                                )}
                                <button
                                  type="button"
                                  className="btn-action danger"
                                  title="Xóa lịch"
                                  onClick={() => handleDeleteSchedule(job.job_id)}
                                >
                                  <Trash2 size={14} />
                                </button>
                              </div>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                )}
              </div>
            </div>
          </div>
        </>
      )}

      {/* Section 2: Unified History Logs */}
      {activeTab === 'logs' && (
        <div className="log-section">
          <div className="log-header">
            <div className="log-controls">
              <button type="button" className="btn-refresh" onClick={fetchLogs} disabled={loadingLogs}>
                <RefreshCw size={13} className={loadingLogs ? 'crawl-spinner' : ''} /> Cập nhật log
              </button>
              <label className="auto-refresh-label">
                <input
                  type="checkbox"
                  checked={autoRefreshLogs}
                  onChange={(e) => setAutoRefreshLogs(e.target.checked)}
                />
                Tự động cập nhật (10 giây)
              </label>
            </div>
          </div>

          <div className="log-timeline">
            {logs.length === 0 ? (
              <div className="log-empty">
                <div className="log-empty-icon">📂</div>
                <p>Không có log lịch sử nào trong database</p>
              </div>
            ) : (
              logs.map((log, index) => {
                const matchedScript = scripts.find((s) => s.name === log.script_name);
                const displayName = matchedScript ? matchedScript.display_name : log.script_name;

                return (
                  <div key={index} className="log-entry">
                    <div
                      className={`log-status-dot ${log.status === 'success' ? 'dot-success' : 'dot-error'}`}
                    ></div>
                    <div className="log-content">
                      <div className="log-content-top">
                        <span className="log-script-name">{displayName}</span>
                        <span
                          className={`log-trigger-badge ${
                            log.trigger === 'manual' ? 'trigger-manual' : 'trigger-scheduled'
                          }`}
                        >
                          {log.trigger === 'manual' ? 'Thủ công' : 'Theo lịch'}
                        </span>
                        <span className="log-timestamp">{log.timestamp}</span>
                      </div>
                      <p className="log-message">{log.message}</p>
                      <div className="log-meta">
                        <span>Thời gian chạy: {log.duration_seconds}s</span>
                        {log.data_count > 0 && <span>Số lượng: {log.data_count}</span>}
                        {log.job_id && <span>Job: <code>{log.job_id}</code></span>}
                      </div>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>
      )}

      {/* Section 3: Failure Logs */}
      {activeTab === 'failures' && (
        <div className="log-section">
          <div className="log-header">
            <button type="button" className="btn-refresh" onClick={fetchFailures} disabled={loadingFailures}>
              <RefreshCw size={13} className={loadingFailures ? 'crawl-spinner' : ''} /> Cập nhật log lỗi
            </button>
          </div>

          <div className="log-timeline">
            {failedJobs.length === 0 ? (
              <div className="log-empty">
                <div className="log-empty-icon">🎉</div>
                <p>Tuyệt vời! Không phát hiện lỗi job nào trong database</p>
              </div>
            ) : (
              failedJobs.map((fail, index) => {
                const matchedScript = scripts.find((s) => s.name === fail.script_name);
                const displayName = matchedScript ? matchedScript.display_name : fail.script_name;

                return (
                  <div key={index} className="log-entry">
                    <div className="log-status-dot dot-error"></div>
                    <div className="log-content">
                      <div className="log-content-top">
                        <span className="log-script-name">{displayName}</span>
                        <span
                          className={`log-trigger-badge ${
                            fail.trigger === 'manual' ? 'trigger-manual' : 'trigger-scheduled'
                          }`}
                        >
                          {fail.trigger === 'manual' ? 'Thủ công' : 'Theo lịch'}
                        </span>
                        <span className="log-timestamp">{fail.timestamp}</span>
                      </div>
                      <p className="log-message">
                        <strong>Lỗi {fail.error_type}:</strong> {fail.error_message}
                      </p>
                      {fail.traceback && <pre className="error-detail">{fail.traceback}</pre>}
                      <div className="log-meta">
                        {fail.job_id && <span>Job: <code>{fail.job_id}</code></span>}
                      </div>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </div>
      )}
    </div>
  );
}
