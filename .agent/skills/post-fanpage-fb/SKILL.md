---
name: post-fanpage-fb
description: Tự động hóa đăng bài viết lên Facebook Fanpage qua Graph API - đọc dữ liệu từ Google Sheet, đăng bài kèm ảnh lên Fanpage.
---

# Skill: Tự động hóa đăng bài viết lên Facebook Fanpage qua API (Fanpage Auto Poster)

Bộ skill này hướng dẫn cách cài đặt và vận hành một công cụ tự động hóa đăng bài viết và đính kèm ảnh lên Facebook Fanpage thông qua API chính thức (Graph API) bằng Python. Trọng tâm của dự án là không dùng giao diện giả lập mà sử dụng hoàn toàn API của Facebook.

---

## 1. Yêu Cầu Cài Đặt Bắt Buộc (Setup)

Trước khi chạy, AI và Người dùng PHẢI đảm bảo các bước sau đã hoàn tất:

### Bước 1: Môi trường Python & Thư viện
Mở Terminal tại **thư mục gốc của dự án hiện hành** và chạy các lệnh sau:
```powershell
# Tạo môi trường ảo
python -m venv venv

# Kích hoạt môi trường ảo
.\venv\Scripts\Activate.ps1

# Cài đặt thư viện cần thiết
pip install requests gspread oauth2client python-dotenv
```

### Bước 2: Cấu hình File
- **Credentials**: File `googlesheetcn.json` (hoặc file JSON Service Account tương đương) phải nằm ở **thư mục gốc dự án**.
- **Ảnh**: Các file ảnh phải nằm trong thư mục `images/` ở **thư mục gốc dự án** (ví dụ: `images/hoc-python.jpg`).
- **Facebook Token**: Tạo file `.env` ở **thư mục gốc dự án** với nội dung:
  ```env
  PAGE_ACCESS_TOKEN=token_cua_ban_o_day
  PAGE_ID=id_fanpage_cua_ban
  ```

### Bước 3: Chuẩn bị Page Access Token của Facebook Fanpage
1. Vào [Facebook Developers](https://developers.facebook.com/), tạo/cấp quyền App và tạo **Page Access Token** vĩnh viễn (hoặc dài hạn) của Fanpage bạn muốn bot tự đăng.
2. Lấy **Page ID** của Fanpage.
3. Đặt các khóa này vào file `.env` ở thư mục gốc dự án.

---

## 2. Quy Tắc Vận Hành Của AI (Execution Rule)

Khi người dùng yêu cầu "chạy file", "đăng bài", hoặc bất kỳ yêu cầu nào tương đương, AI **BẮT BUỘC** phải tự động thực thi lệnh sau mà **KHÔNG CẦN HỎI LẠI**:

```powershell
.\venv\Scripts\python.exe .agent\skills\post-fanpage-fb\scripts\Facebook_Post_Bai_Fanpage.py
```

AI cần lưu ý:
1. Script được thiết kế để đăng **1 bài viết mỗi lần** (dòng `PD` đầu tiên).
2. Sau khi đăng xong 1 bài, script sẽ cập nhật trạng thái `POSTED` trên Sheet. AI có thể yêu cầu người dùng chạy tiếp nếu muốn đăng bài tiếp theo.
3. Nếu có lỗi API (token hết hạn, v.v.), hãy báo người dùng kiểm tra file `.env`.

---

## 3. Cấu Trúc Google Sheet (Worksheet: "Fanpage")

Script đọc dữ liệu từ sheet theo cấu trúc sau:

| Cột | Mô tả |
|-----|-------|
| `Tiêu Đề` | Tiêu đề bài viết (dòng đầu tiên của caption). |
| `Mô Tả` | Nội dung văn bản (Caption) sẽ đăng lên Fanpage. |
| `Images` | Tên file ảnh (không cần đuôi .png/.jpg). |
| `Status` | `PD` (Mới/Chờ gửi), `POSTED` (Đã đăng thành công). |

---

## 4. Logic Xử Lý Kỹ Thuật (Dành cho AI)

- **Root Script**: File thực thi chính nằm tại `.agent/skills/post-fanpage-fb/scripts/Facebook_Post_Bai_Fanpage.py`.
- **Relative Paths**: Script sử dụng đường dẫn tương đối, tự xác định `PROJECT_ROOT` từ vị trí file script (lùi 4 cấp thư mục).
- **Credentials**: Tìm file `googlesheetcn.json` tại thư mục gốc dự án.
- **Image Search**: Ảnh được tìm trong thư mục `images/` ở gốc dự án, hỗ trợ nhiều định dạng (.jpg, .png, .jpeg, .webp).
- **Facebook API**: Sử dụng Graph API v19.0, endpoint `/photos` cho bài kèm ảnh, `/feed` cho bài chỉ text.
- **One-at-a-time**: Chỉ đăng 1 bài mỗi lần chạy để an toàn.

---

## 5. API Logic - Các Endpoints Cơ Bản

- **Đăng trạng thái chỉ có text**:
  ```http
  POST https://graph.facebook.com/v19.0/{PAGE_ID}/feed
  ```

- **Đăng bài kèm ảnh**:
  ```http
  POST https://graph.facebook.com/v19.0/{PAGE_ID}/photos
  ```

---

> [!IMPORTANT]
> **Lệnh chạy nhanh**: `.\venv\Scripts\python.exe .agent\skills\post-fanpage-fb\scripts\Facebook_Post_Bai_Fanpage.py`
