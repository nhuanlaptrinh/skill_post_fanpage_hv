"""
Facebook_Post_Bai_Fanpage.py
Tự động đăng bài viết lên Facebook Fanpage qua Graph API.
Logic: Đọc Google Sheet -> Tìm dòng PD -> Đăng bài + ảnh -> Cập nhật status POSTED.
Chỉ đăng 1 bài mỗi lần chạy.
"""
import os, sys
import requests
import gspread
from google.oauth2.service_account import Credentials

# === Unicode Fix Windows ===
if sys.platform == "win32":
    try: sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except: pass

# ============================================================
# CONFIGURATION
# ============================================================
SHEET_ID = os.getenv("SHEET_ID", "Nhap_Gia_Tri_Cua_Ban")
WORKSHEET_NAME = os.getenv("WORKSHEET_NAME", "Fanpage")
CREDENTIALS_FILE = "googlesheetcn.json"
SCOPES = [
    'https://www.googleapis.com/auth/spreadsheets',
    'https://www.googleapis.com/auth/drive'
]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", "..", "..", ".."))  # .agent/skills/post-fanpage-fb/scripts -> project root
IMAGES_DIR = os.path.join(PROJECT_ROOT, "images")

# Facebook Fanpage Config (đọc từ .env hoặc biến môi trường)
FB_PAGE_ID = os.getenv("FB_PAGE_ID", os.getenv("PAGE_ID", "Nhap_Gia_Tri_Cua_Ban"))
FB_PAGE_ACCESS_TOKEN = os.getenv("FB_PAGE_ACCESS_TOKEN", os.getenv("PAGE_ACCESS_TOKEN", "Nhap_API_Cua_Ban"))

# ============================================================
# 1. ENVIRONMENT
# ============================================================
def validate_environment():
    """Kiểm tra môi trường: credentials, thư mục images."""
    global CREDENTIALS_FILE
    cred_path = os.path.join(PROJECT_ROOT, CREDENTIALS_FILE)
    
    if not os.path.exists(cred_path):
        # Tìm file JSON credentials trong thư mục gốc
        json_files = [f for f in os.listdir(PROJECT_ROOT) if f.endswith(".json") and "service" in f.lower() or f.startswith("gen-lang-client-")]
        if json_files:
            CREDENTIALS_FILE = json_files[0]
            cred_path = os.path.join(PROJECT_ROOT, CREDENTIALS_FILE)
            print(f"[ENV] Tìm thấy credentials: {CREDENTIALS_FILE}")
        else:
            raise FileNotFoundError(f"Thiếu credentials: {CREDENTIALS_FILE} tại {PROJECT_ROOT}")
    else:
        CREDENTIALS_FILE = cred_path
    
    os.makedirs(IMAGES_DIR, exist_ok=True)
    
    # Load .env nếu có
    env_path = os.path.join(PROJECT_ROOT, ".env")
    if os.path.exists(env_path):
        _load_env(env_path)
    
    print(f"[ENV] PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"[ENV] IMAGES_DIR: {IMAGES_DIR}")
    print(f"[ENV] CREDENTIALS: {CREDENTIALS_FILE}")
    print("[ENV] OK - Môi trường sẵn sàng.")


def _load_env(env_path):
    """Đọc file .env đơn giản (KEY=VALUE)."""
    global FB_PAGE_ID, FB_PAGE_ACCESS_TOKEN, SHEET_ID, WORKSHEET_NAME
    try:
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    if key == "PAGE_ACCESS_TOKEN":
                        FB_PAGE_ACCESS_TOKEN = value
                    elif key == "PAGE_ID":
                        FB_PAGE_ID = value
                    elif key == "SHEET_ID":
                        SHEET_ID = value
                    elif key == "WORKSHEET_NAME":
                        WORKSHEET_NAME = value
    except Exception as e:
        print(f"[ENV] Cảnh báo: Không đọc được .env: {e}")

# ============================================================
# 2. GOOGLE SHEET
# ============================================================
def load_sheet_data():
    """Đọc Google Sheet, trả về (worksheet, records, headers, status_col)."""
    print("[SHEET] Đang kết nối Google Sheets...")
    creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    gc = gspread.authorize(creds)
    workbook = gc.open_by_key(SHEET_ID)
    
    try:
        ws = workbook.worksheet(WORKSHEET_NAME)
    except:
        print(f"Không tìm thấy tab '{WORKSHEET_NAME}', đang dùng tab đầu tiên...")
        ws = workbook.sheet1
    
    records = ws.get_all_records()
    headers = ws.row_values(1)
    
    # Tạo cột 'Status' nếu chưa có
    if 'Status' not in headers:
        status_col = len(headers) + 1
        ws.update_cell(1, status_col, 'Status')
        headers = ws.row_values(1)
    
    status_col = headers.index('Status') + 1
    print(f"[SHEET] Đọc được {len(records)} dòng dữ liệu.")
    return ws, records, headers, status_col

# ============================================================
# 3. IMAGE SEARCH
# ============================================================
def find_image_path(img_name: str) -> str:
    """Tìm đường dẫn thực tế của ảnh trong thư mục images/ ở gốc dự án."""
    if not img_name or str(img_name).strip().lower() == 'nan':
        return ""
    
    img_name = str(img_name).strip()
    
    # Nếu là đường dẫn tuyệt đối hoặc file tồn tại
    if os.path.exists(img_name):
        return img_name
    
    if not os.path.exists(IMAGES_DIR):
        print(f"    [IMG] Thư mục images/ không tồn tại: {IMAGES_DIR}")
        return ""
    
    # Tìm theo tên (có hoặc không có đuôi)
    for fn in os.listdir(IMAGES_DIR):
        base = os.path.splitext(fn)[0]
        if img_name.lower() == base.lower() or img_name.lower() in fn.lower():
            path = os.path.join(IMAGES_DIR, fn)
            print(f"    [IMG] Tìm thấy: {path}")
            return path
    
    # Thử thêm đuôi
    possible_exts = [".jpg", ".png", ".jpeg", ".webp"]
    for ext in possible_exts:
        test_p = os.path.join(IMAGES_DIR, img_name + ext)
        if os.path.exists(test_p):
            print(f"    [IMG] Tìm thấy: {test_p}")
            return test_p
    
    print(f"    [IMG] KHÔNG tìm thấy ảnh cho '{img_name}' trong {IMAGES_DIR}")
    return ""

# ============================================================
# 4. FACEBOOK API
# ============================================================
def post_to_facebook_fanpage(content: str, image_path: str = "") -> dict:
    """Đăng bài viết (kèm ảnh nếu có) lên Facebook Fanpage."""
    params = {"access_token": FB_PAGE_ACCESS_TOKEN}
    
    if image_path:
        # Nếu có ảnh, dùng endpoint /photos
        url = f"https://graph.facebook.com/v19.0/{FB_PAGE_ID}/photos"
        data = {"caption": content}
        print(f"[Facebook] Đang đăng bài KÈM ẢNH '{os.path.basename(image_path)}' lên Fanpage...")
        
        with open(image_path, "rb") as img_file:
            files = {"source": img_file}
            response = requests.post(url, params=params, data=data, files=files, timeout=60)
    else:
        # Nếu không có ảnh, dùng endpoint /feed
        url = f"https://graph.facebook.com/v19.0/{FB_PAGE_ID}/feed"
        data = {"message": content}
        print(f"[Facebook] Đang đăng bài CHỈ CÓ TEXT lên Fanpage...")
        
        response = requests.post(url, params=params, data=data, timeout=60)
    
    if not response.ok:
        raise RuntimeError(f"Lỗi khi gọi Fanpage API: {response.text}")
    
    return response.json()

# ============================================================
# 5. MAIN
# ============================================================
def main():
    print("========================================")
    print("VẬN HÀNH AUTO ĐĂNG BÀI FACEBOOK FANPAGE")
    print("========================================")
    
    try:
        validate_environment()
    except Exception as e:
        print(f"[!] {e}")
        return
    
    try:
        ws, records, headers, status_col_index = load_sheet_data()
        
        for idx, row in enumerate(records):
            row_num = idx + 2
            
            tieu_de = str(row.get('Tiêu Đề', '')).strip()
            noi_dung = str(row.get('Mô Tả', row.get('Nội Dung', ''))).strip()
            anh = str(row.get('Images', row.get('Hình ảnh', row.get('Hình Ảnh', '')))).strip()
            status = str(row.get('Status', '')).strip()
            
            # Xử lý trường hợp chuỗi trống / nan
            if tieu_de.lower() == 'nan': tieu_de = ""
            if noi_dung.lower() == 'nan': noi_dung = ""
            
            # CHỈ ĐĂNG bài có trạng thái PD
            if status == 'PD' and (tieu_de or noi_dung):
                print(f"\n=> Đang xử lý Bài viết PD ở dòng {row_num}")
                
                # Gộp Tiêu đề và Nội dung
                full_content = ""
                if tieu_de: full_content += tieu_de + "\n\n"
                if noi_dung: full_content += noi_dung
                
                # Tìm đường dẫn thực tế của ảnh
                real_image_path = find_image_path(anh)
                if anh and not real_image_path:
                    print(f"⚠️ Cảnh báo: Không thể tìm thấy file ảnh '{anh}'. Sẽ đăng tin không kèm ảnh!")
                
                # Tiến hành đăng lên Fanpage API
                try:
                    fb_result = post_to_facebook_fanpage(full_content, real_image_path)
                    post_id = fb_result.get('post_id') or fb_result.get('id')
                    print(f"✅ Đăng thành công! ID Bài viết Fanpage: {post_id}")
                    
                    # Update lại Google Sheet
                    ws.update_cell(row_num, status_col_index, 'POSTED')
                    print(f"✅ Đã cập nhật trạng thái 'POSTED' trên dòng {row_num}.")
                    
                    # Kết thúc: chỉ đăng 1 bài một lần
                    print("\n--- HOÀN TẤT ĐĂNG 1 BÀI VIẾT ---")
                    break
                    
                except Exception as e:
                    print(f"❌ Lỗi khi tải ảnh/đăng bài (dòng {row_num}): {e}")
                    
    except Exception as e:
        print(f"❌ Lỗi cấu hình tải Sheet/API hệ thống: {e}")

if __name__ == "__main__":
    main()
