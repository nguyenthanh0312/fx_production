# Hệ thống Thu thập, Phân tích và Dự báo Dữ liệu Thị trường Tài chính

**Hiện tại thì sản phẩm vẫn chưa được hoàn thiện chỉ mới ở mức có Database, Datawarehouse, DataLake, và các chức năng thu thập, các pipeline.**

## Giới thiệu

Đây là dự án xây dựng hệ thống thu thập, lưu trữ, phân tích và trực quan hóa dữ liệu thị trường tài chính.

Hệ thống hỗ trợ:

- Thu thập dữ liệu Forex
- Thu thập dữ liệu Giá vàng
- Thu thập dữ liệu Dầu Brent và WTI
- Thu thập chỉ số DXY
- Lưu trữ dữ liệu thời gian thực bằng TimescaleDB
- Cung cấp REST API thông qua FastAPI
- Trực quan hóa dữ liệu bằng React và Grafana
- Hỗ trợ xây dựng mô hình Machine Learning dự báo xu hướng thị trường

---

## Mục tiêu dự án

- Tự động thu thập dữ liệu tài chính từ nhiều nguồn khác nhau.
- Xây dựng kho dữ liệu phục vụ phân tích.
- Trực quan hóa dữ liệu lịch sử.
- Dự báo tỷ giá hối đoái và giá tài sản tài chính bằng các mô hình Machine Learning và Deep Learning.
- Hỗ trợ nghiên cứu các phương pháp dự báo chuỗi thời gian trong lĩnh vực tài chính.

---

## Kiến trúc hệ thống

```text
Nguồn dữ liệu
      │
      ▼
Crawler / ETL
      │
      ▼
TimescaleDB
      │
      ▼
FastAPI Backend
      │
 ┌────┴────┐
 ▼         ▼
React    Grafana
Frontend Dashboard
      │
      ▼
Mô hình AI dự báo
```

---

## Công nghệ sử dụng

### Backend

- Python
- FastAPI
- SQLAlchemy
- Pandas
- NumPy

### Database

- PostgreSQL
- TimescaleDB

### Frontend

- React
- TypeScript
- TailwindCSS
- Axios
- Recharts

### Trực quan hóa

- Grafana

### Machine Learning

- Scikit-learn
- TensorFlow
- PyTorch
- XGBoost

### Triển khai

- Docker
- Docker Compose

---

## Chức năng hiện tại

### Thu thập dữ liệu

- Forex:
  - EUR/USD
  - GBP/USD
  - USD/JPY
  - AUD/USD
  - USD/CAD

- Hàng hóa:
  - Gold
  - Brent Oil
  - WTI Oil

- Chỉ số:
  - DXY

### Lưu trữ dữ liệu

- Dữ liệu OHLC
- Dữ liệu khối lượng giao dịch
- Dữ liệu chuỗi thời gian

### Backend API

- Truy xuất dữ liệu lịch sử
- Truy xuất dữ liệu theo mã giao dịch
- Truy xuất dữ liệu mới nhất

### Frontend

- Dashboard tổng quan
- Biểu đồ đường dữ liệu thị trường
- Lựa chọn mã giao dịch

---

## Chức năng dự kiến phát triển

- Đăng ký tài khoản
- Đăng nhập
- Phân quyền người dùng
- Dự báo tỷ giá bằng LSTM
- Dự báo bằng Transformer
- Dự báo đa biến
- Cảnh báo biến động giá
- Dashboard nâng cao
- Theo dõi dữ liệu thời gian thực

---

## Cấu trúc thư mục

```text
fx_production/
│
├── backend/
│   ├── routers/
│   ├── services/
│   ├── database/
│   ├── models/
│   ├── schemas/
│   └── main.py
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   └── router/
│
├── datasets/
│
├── notebooks/
│
└── README.md
```

---

## Hướng dẫn cài đặt

### Clone dự án

```bash
git clone <repository_url>
cd fx_production
```

---

## Cài đặt Backend

Tạo môi trường ảo:

```bash
python -m venv venv
source venv/bin/activate
```

Cài đặt thư viện:

```bash
pip install -r requirements.txt
```

Chạy FastAPI:

```bash
uvicorn main:app --reload
```

Truy cập:

```text
http://localhost:8000
```

Tài liệu API:

```text
http://localhost:8000/docs
```

---

## Cài đặt Frontend

Di chuyển tới thư mục frontend:

```bash
cd frontend
```

Cài đặt thư viện:

```bash
npm install
```

Chạy ứng dụng:

```bash
npm run dev
```

Truy cập:

```text
http://localhost:5173
```

---

## Định hướng nghiên cứu

Dự án hướng tới nghiên cứu và áp dụng:

- Time Series Forecasting
- Financial Data Analytics
- Machine Learning
- Deep Learning
- Natural Language Processing trong tài chính
- Thuật toán dự báo tỷ giá hối đoái

---

## Tác giả

**Nguyễn Đức Thành**

Sinh viên Chương trình Việt - Nhật Công nghệ Thông tin

Trường Đại học Bách khoa Hà Nội

---

