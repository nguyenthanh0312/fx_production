import { useState } from 'react';
import MarketData from '../pages/market_data';
import CrawlData from '../pages/crawl_data';
import reactLogo from './assets/react.svg';
import viteLogo from './assets/vite.svg';
import heroImg from './assets/hero.png';
import './App.css';

function App() {
  const [activeTab, setActiveTab] = useState<'market' | 'crawl' | 'about'>('market');
  const [count, setCount] = useState(0);

  return (
    <>
      <header className="app-header">
        <div className="app-logo">
          <img src={viteLogo} className="logo vite" alt="Vite logo" />
          <span className="logo-title">FX Production</span>
        </div>
        <nav className="app-nav">
          <button
            type="button"
            className={`nav-btn ${activeTab === 'market' ? 'active' : ''}`}
            onClick={() => setActiveTab('market')}
          >
            Bảng Thị Trường
          </button>
          <button
            type="button"
            className={`nav-btn ${activeTab === 'crawl' ? 'active' : ''}`}
            onClick={() => setActiveTab('crawl')}
          >
            Thu thập & Đặt lịch
          </button>
          <button
            type="button"
            className={`nav-btn ${activeTab === 'about' ? 'active' : ''}`}
            onClick={() => setActiveTab('about')}
          >
            Hướng dẫn & Docs
          </button>
        </nav>
      </header>

      {activeTab === 'market' ? (
        <MarketData />
      ) : activeTab === 'crawl' ? (
        <CrawlData />
      ) : (
        <div className="about-container">
          <section id="center">
            <div className="hero">
              <img src={heroImg} className="base" width="170" height="179" alt="" />
              <img src={reactLogo} className="framework" alt="React logo" />
              <img src={viteLogo} className="vite" alt="Vite logo" />
            </div>
            <div>
              <h1>Bắt đầu phát triển</h1>
              <p>
                Dự án đã được thiết lập thành công cùng với trang biểu diễn dữ liệu OHLC <code>ohlc_data</code>.
              </p>
            </div>
            <button
              type="button"
              className="counter"
              onClick={() => setCount((count) => count + 1)}
            >
              Số lượt click: {count}
            </button>
          </section>

          <div className="ticks"></div>

          <section id="next-steps">
            <div id="docs">
              <svg className="icon" role="presentation" aria-hidden="true">
                <use href="/icons.svg#documentation-icon"></use>
              </svg>
              <h2>Tài liệu tham khảo</h2>
              <p>Các tài liệu cần thiết cho dự án</p>
              <ul>
                <li>
                  <a href="https://vite.dev/" target="_blank" rel="noreferrer">
                    <img className="logo" src={viteLogo} alt="" />
                    Explore Vite
                  </a>
                </li>
                <li>
                  <a href="https://react.dev/" target="_blank" rel="noreferrer">
                    <img className="button-icon" src={reactLogo} alt="" />
                    Learn more
                  </a>
                </li>
              </ul>
            </div>
            <div id="social">
              <svg className="icon" role="presentation" aria-hidden="true">
                <use href="/icons.svg#social-icon"></use>
              </svg>
              <h2>Liên kết cộng đồng</h2>
              <p>Tham gia cộng đồng phát triển</p>
              <ul>
                <li>
                  <a href="https://github.com/vitejs/vite" target="_blank" rel="noreferrer">
                    <svg
                      className="button-icon"
                      role="presentation"
                      aria-hidden="true"
                    >
                      <use href="/icons.svg#github-icon"></use>
                    </svg>
                    GitHub
                  </a>
                </li>
                <li>
                  <a href="https://chat.vite.dev/" target="_blank" rel="noreferrer">
                    <svg
                      className="button-icon"
                      role="presentation"
                      aria-hidden="true"
                    >
                      <use href="/icons.svg#discord-icon"></use>
                    </svg>
                    Discord
                  </a>
                </li>
              </ul>
            </div>
          </section>

          <div className="ticks"></div>
          <section id="spacer"></section>
        </div>
      )}
    </>
  );
}

export default App;
