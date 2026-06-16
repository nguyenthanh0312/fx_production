import os
import pandas as pd
from pathlib import Path

def package_dataset_to_csv(output_path: str = None):
    """
    Gộp tất cả các file CSV từ thư mục raw vào một file duy nhất
    """
    
    # Đường dẫn các folder
    raw_csv_folder = Path(__file__).parent.parent.parent / "data" / "raw" / "csv"
    
    if output_path is None:
        output_path = raw_csv_folder.parent / "consolidated_dataset.csv"
    
    # Đọc tất cả file CSV
    all_dataframes = []
    
    for csv_file in sorted(raw_csv_folder.glob("*.csv")):
        print(f"Reading: {csv_file.name}")
        
        df = pd.read_csv(csv_file)
        
        # Lấy tên asset từ tên file (ví dụ: AUD_USD.csv -> AUD_USD)
        asset_name = csv_file.stem
        
        # Thêm cột 'symbol' để xác định asset
        df['symbol'] = asset_name
        
        # Rename lại cột để hợp lý hơn (Tiếng Anh)
        df = df.rename(columns={
            'Ngày': 'date',
            'Lần cuối': 'close',
            'Mở': 'open',
            'Cao': 'high',
            'Thấp': 'low',
            'KL': 'volume',
            '% Thay đổi': 'change_percent'
        })
        
        all_dataframes.append(df)
    
    # Gộp tất cả dataframes
    consolidated_df = pd.concat(all_dataframes, ignore_index=True)
    
    # Sắp xếp theo symbol và ngày
    consolidated_df = consolidated_df.sort_values(['symbol', 'date'])
    
    # Lưu file
    consolidated_df.to_csv(output_path, index=False)
    
    print(f"\n✓ Đã tạo file: {output_path}")
    print(f"  - Tổng số hàng: {len(consolidated_df)}")
    print(f"  - Số cột: {len(consolidated_df.columns)}")
    print(f"  - Các cột: {', '.join(consolidated_df.columns.tolist())}")
    print(f"\nDữ liệu mẫu:")
    print(consolidated_df.head(10))
    
    return consolidated_df

if __name__ == "__main__":
    package_dataset_to_csv()
