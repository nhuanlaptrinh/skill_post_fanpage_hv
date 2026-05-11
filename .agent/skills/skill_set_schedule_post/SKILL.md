---
name: skill_set_schedule_post_window
description: Kỹ năng thiết lập Windows Task Scheduler để tự động đăng bài Facebook ngầm (chạy mỗi 5 phút hoặc hàng ngày).
---

# 🕒 Windows Schedule Setup cho Facebook Auto Poster

Skill này giúp thiết lập lịch chạy tự động trên Windows (Windows Task Scheduler) cho dự án đăng bài Facebook cá nhân. 

## 📂 Thành phần
- Script thiết lập tự động: `scripts/setup_schedule.ps1`

## ⚙️ Hướng dẫn sử dụng cho Agent (AI)

Sử dụng lệnh PowerShell để tự động thiết lập lịch. Có 2 chế độ chính:

### 1. Chế độ chạy liên tục (Mỗi 5 phút)
Chế độ này **không yêu cầu quyền Admin**, phù hợp khi muốn script liên tục kiểm tra sheet xem có bài mới không.
```powershell
powershell -ExecutionPolicy Bypass -File ".agents\skills\skill_set_schedule_post_window\scripts\setup_schedule.ps1" -Mode "5Mins"
```

### 2. Chế độ chạy Hàng ngày (Daily)
Chế độ này yêu cầu quyền Admin (`-RunLevel Highest`) để có thể đánh thức máy (`WakeToRun`). Do Agent (AI) thường không có quyền Admin, hãy dùng lệnh ép hiển thị hộp thoại UAC yêu cầu người dùng cấp quyền:
```powershell
powershell -c "Start-Process powershell -Verb runAs -ArgumentList '-ExecutionPolicy Bypass -File \"$(Get-Location)\.agents\skills\skill_set_schedule_post_window\scripts\setup_schedule.ps1\" -Mode \"Daily\" -Time \"09:00AM\"'"
```
*(Người dùng sẽ thấy popup hiện ra hỏi quyền, hãy nhắc họ bấm Yes).*

## 🛑 Chuẩn ALT
Các kịch bản setup trong skill này luôn được tuân thủ Chuẩn ALT:
1. Xác định đường dẫn linh hoạt qua working directory (`$projectDir = (Get-Item -Path ".\").FullName`).
2. Gắn kết trực tiếp tới Python của môi trường ảo (`venv\Scripts\python.exe`).
3. Không sử dụng các đường dẫn cứng như `C:\Users\...` hay `D:\...`.

## Linux/Server Cron Hiện Tại

Khi project này chạy trên Linux/server, dùng cron thay cho Windows Task Scheduler.

Project:

```bash
/root/05_skill_facebook_zalo/skill_post_facebook_personal
```

Script chính:

```bash
/root/05_skill_facebook_zalo/skill_post_facebook_personal/.agents/skills/fb-auto-poster/scripts/OpenFBV2POST.py
```

Runtime cần dùng vì script có Selenium/Chrome:

```bash
/usr/bin/xvfb-run -a /root/05_skill_facebook_zalo/skill_post_facebook_personal/venv_linux/bin/python
```

Lịch hiện tại: đăng 1 bài/ngày lúc 19:00 giờ Việt Nam. Server chạy UTC, nên cron là 12:00 UTC.

```cron
# skill_post_facebook_personal: post 1 personal Facebook item daily at 19:00 Asia/Ho_Chi_Minh (12:00 UTC)
0 12 * * * cd /root/05_skill_facebook_zalo/skill_post_facebook_personal && /usr/bin/xvfb-run -a /root/05_skill_facebook_zalo/skill_post_facebook_personal/venv_linux/bin/python /root/05_skill_facebook_zalo/skill_post_facebook_personal/.agents/skills/fb-auto-poster/scripts/OpenFBV2POST.py >> /root/05_skill_facebook_zalo/skill_post_facebook_personal/cron_post.log 2>&1
```

Log:

```bash
/root/05_skill_facebook_zalo/skill_post_facebook_personal/cron_post.log
```
