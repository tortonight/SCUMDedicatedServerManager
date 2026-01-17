# ⚔️ SCUM Dedicated Server Manager

โปรแกรมจัดการ SCUM Dedicated Server สำหรับ Windows ที่มีฟีเจอร์ครบครันและใช้งานง่าย

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ ฟีเจอร์หลัก

- **🎮 จัดการ Server** - เริ่ม, หยุด, รีสตาร์ท Server ได้ด้วยคลิกเดียว
- **📦 ติดตั้งอัตโนมัติ** - ติดตั้ง Server ผ่าน SteamCMD อัตโนมัติ
- **🔄 อัพเดทอัตโนมัติ** - อัพเดท Server ให้เป็นเวอร์ชันล่าสุด
- **⚙️ ตั้งค่าเกม** - ตั้งค่า ServerSettings.ini, AdminUsers.ini ผ่าน GUI
- **📊 ตรวจสอบสถานะ** - แสดง CPU, Memory, Uptime, จำนวนผู้เล่นแบบ Real-time
- **📜 Console แบบ Real-time** - ดู Log ของ Server แบบ Live
- **📋 Logs & Feeds** - แยก Log เป็น Kill Feed, Chat Feed, Admin Feed, Gameplay Feed
- **🤖 Discord Bot** - ส่งการแจ้งเตือนไปยัง Discord Channel
- **⏰ Auto Restart** - รีสตาร์ท Server อัตโนมัติตามเวลาที่กำหนด
- **💾 Backup Management** - สร้างและกู้คืน Backup
- **🎨 Modern Dark UI** - หน้าต่างสวยงาม ใช้งานง่าย

## 📋 ความต้องการของระบบ

- **Windows 10/11**
- **Python 3.10 หรือสูงกว่า**
- **การเชื่อมต่ออินเทอร์เน็ต** (สำหรับดาวน์โหลด SteamCMD และไฟล์ Server)
- **Steam Account** (สำหรับติดตั้ง SCUM Server - App ID: 3792580)

## 🚀 วิธีเริ่มต้นใช้งาน

### 1. ดาวน์โหลดโปรแกรม

```bash
git clone https://github.com/yourusername/SCUMDedicatedServerManager.git
cd SCUMDedicatedServerManager
```

### 2. ติดตั้ง Dependencies

```bash
pip install -r requirements.txt
```

### 3. รันโปรแกรม

```bash
python main.py
```

หรือใช้ไฟล์ batch:

```bash
run.bat
```

## 📖 คู่มือการใช้งาน

### การตั้งค่าเริ่มต้น

1. **เปิดโปรแกรม** - รัน `python main.py` หรือ `run.bat`
2. **ไปที่หน้า Installation** - ตั้งค่า Path สำหรับ SteamCMD และ Server
3. **ติดตั้ง SteamCMD** - กดปุ่ม "Install SteamCMD"
4. **ติดตั้ง Server** - กดปุ่ม "Install Server" (ใช้เวลาสักครู่)
5. **ตั้งค่า Server** - ไปที่หน้า Game Config เพื่อตั้งค่า ServerSettings.ini
6. **เริ่ม Server** - ไปที่หน้า Dashboard และกด "Start Server"

---

## 📊 Dashboard (แดชบอร์ด)

หน้า Dashboard แสดงข้อมูลหลักของ Server:

### สถานะ Server
- **Server Status** - แสดงสถานะ Online/Offline
- **Uptime** - แสดงเวลาที่ Server รันมาแล้ว (เช่น 1h 23m 45s)
- **Players Online** - จำนวนผู้เล่นออนไลน์พร้อม Emoji ตามจำนวน
  - 😴 = ไม่มีผู้เล่น
  - 🟢 = ผู้เล่นน้อย (< 25%)
  - 🟡 = ผู้เล่นปานกลาง (25-50%)
  - 🟠 = ผู้เล่นมาก (50-75%)
  - 🔴 = ผู้เล่นเกือบเต็ม (75-99%)
  - 🔥 = เต็ม (100%)
- **CPU Usage** - แสดงการใช้ CPU ของ Server (%)
- **Memory** - แสดงการใช้ Memory ของ Server (MB)

### Console Output
- แสดง Log ของ Server แบบ Real-time
- มีปุ่ม Clear เพื่อล้าง Console

### ปุ่มควบคุม
- **▶ Start Server** - เริ่ม Server
- **⏹ Stop Server** - หยุด Server
- **🔄 Restart** - รีสตาร์ท Server
- **📁 Open Folder** - เปิดโฟลเดอร์ Server

---

## 📦 Installation & Updates (ติดตั้งและอัพเดท)

### การตั้งค่า Path

- **SteamCMD Path** - ที่อยู่ที่จะติดตั้ง SteamCMD
- **Server Path** - ที่อยู่ที่จะติดตั้ง SCUM Server

### ปุ่มต่างๆ

- **Install SteamCMD** - ดาวน์โหลดและติดตั้ง SteamCMD
- **Install Server** - ติดตั้ง SCUM Dedicated Server (App ID: 3792580)
- **Update Server** - อัพเดท Server เป็นเวอร์ชันล่าสุด
- **Verify Files** - ตรวจสอบความสมบูรณ์ของไฟล์

### คำสั่งที่ใช้

```
start SCUMServer.exe -log -port=7777 -queryPort=27015 -MaxPlayers=64
```

---

## 🎮 Game Config (ตั้งค่าเกม)

หน้า Game Config สำหรับตั้งค่า ServerSettings.ini และ Admin Users

### 📁 Config Path

- **Browse** - เลือกไฟล์ ServerSettings.ini ที่ต้องการแก้ไข
- Path เริ่มต้น: `F:\Server\SCUM\SCUM\Saved\Config\WindowsServer\ServerSettings.ini`

### 🖥️ Server Info

ตั้งค่าข้อมูลพื้นฐานของ Server:

- **Server Name** - ชื่อ Server (`scum.ServerName`)
- **Description** - คำอธิบาย Server (`scum.ServerDescription`)
- **Password** - รหัสผ่าน Server (`scum.ServerPassword`)
- **Playstyle** - เลือก PVP หรือ PVE (`scum.ServerPlaystyle`)
- **Max Players** - จำนวนผู้เล่นสูงสุด (`scum.MaxPlayers`)
- **Welcome Message** - ข้อความต้อนรับ (`scum.WelcomeMessage`)
- **Message of the Day** - ข้อความประจำวัน (`scum.MessageOfTheDay`)

### 👑 Admin Users

#### ServerSettingsAdminUsers.ini

- **รูปแบบ**: SteamID เท่านั้น (เช่น `76561198196638689`)
- **ไฟล์**: `F:\Server\SCUM\SCUM\Saved\Config\WindowsServer\ServerSettingsAdminUsers.ini`
- **Browse** - เลือกไฟล์ ServerSettingsAdminUsers.ini
- **➕ Add** - เพิ่ม Admin
- **➖ Remove** - ลบ Admin
- **💾 Save** - บันทึกไฟล์

#### AdminUsers.ini

- **รูปแบบ**: `SteamID[Permissions]` (เช่น `76561198196638689[SetGodMode,RestartServer]`)
- **ไฟล์**: `F:\Server\SCUM\SCUM\Saved\Config\WindowsServer\AdminUsers.ini`
- **Browse** - เลือกไฟล์ AdminUsers.ini
- **Permissions ที่เลือกได้**:
  - All Permissions (*)
  - SetGodMode,RestartServer
  - SetGodMode
  - RestartServer
  - Teleport
  - SpawnItem
  - Custom... (กรอกเอง)
- **➕ Add Admin** - เพิ่ม Admin พร้อม Permissions
- **➖ Remove Selected** - ลบ Admin
- **💾 Save Admins** - บันทึกไฟล์

### การตั้งค่าอื่นๆ

- **Time & Weather** - ตั้งค่าเวลาและสภาพอากาศ
- **Gameplay** - ตั้งค่า Loot, Vehicle, Fame Points
- **PvP Settings** - ตั้งค่า PvP, Friendly Fire, Name Tags
- **Survival** - ตั้งค่า Metabolism, Stamina, Health
- **Puppets (Zombies)** - ตั้งค่า Zombie spawn, damage, health
- **Animals** - ตั้งค่า Animal spawn, damage
- **Building** - ตั้งค่า Base building
- **Squads** - ตั้งค่า Squad
- **Events** - ตั้งค่า Cargo Drops, Traders
- **Respawn** - ตั้งค่า Respawn time, type

### ปุ่มควบคุม

- **📂 Load INI** - โหลดค่าจากไฟล์ INI ที่เลือก
- **↺ Reset** - รีเซ็ตเป็นค่าเริ่มต้น
- **💾 Save Settings** - บันทึกการตั้งค่าลงไฟล์

---

## 📋 Logs & Feeds (Log และ Feed)

หน้า Logs & Feeds สำหรับดูและกรอง Log ของ Server

### ตัวเลือกการแสดงผล

- **Single View** - แสดง Log แบบเดียว
- **Split View** - แสดง Log แบบแยกหน้าต่าง (เท่ากันทุกหน้าต่าง)

### ประเภท Feed

- **📜 Logs** - Log ทั้งหมด
- **💀 Kill Feed** - Log การฆ่า
- **💬 Chat Feed** - Log แชท
- **🛡️ Admin Feed** - Log Admin
- **🎮 Gameplay Feed** - Log Gameplay

### ฟีเจอร์

- Auto-scroll เมื่อมี Log ใหม่
- กรอง Log ตามประเภท
- แสดง Timestamp
- ค้นหาใน Log

---

## 🤖 Discord Bot

หน้า Discord Bot สำหรับตั้งค่าการแจ้งเตือนไปยัง Discord

### ⚙️ General Settings

- **Enable Discord Notifications** - เปิด/ปิดการแจ้งเตือน
- **Server Name** - ชื่อ Server ที่จะแสดงใน Discord

### 📡 Webhook URLs

ตั้งค่า Webhook URL สำหรับแต่ละ Feed:

- **💀 Kill Feed** - Webhook สำหรับ Kill notifications
- **💬 Chat Feed** - Webhook สำหรับ Chat notifications
- **🛡️ Admin Feed** - Webhook สำหรับ Admin notifications
- **🎮 Gameplay Feed** - Webhook สำหรับ Gameplay notifications
- **🖥️ Server Status** - Webhook สำหรับ Server Status และ **Auto Restart** notifications

**วิธีสร้าง Webhook:**
1. ไปที่ Discord Server → Server Settings → Integrations → Webhooks
2. สร้าง Webhook ใหม่
3. เลือก Channel ที่ต้องการ
4. Copy Webhook URL
5. วาง URL ในช่องที่ต้องการ

### 📋 Enable/Disable Feeds

เปิด/ปิดการส่งข้อความสำหรับแต่ละ Feed:

- Kill Feed
- Chat Feed
- Admin Feed
- Gameplay Feed
- Server Status

### 🎨 Message Options

ตั้งค่ารูปแบบการส่งข้อความ:

- **Use Rich Embeds** - ใช้ Rich Embed (มีสี, ฟิลด์) หรือข้อความธรรมดา
- **Include Timestamp** - แสดงเวลาที่ส่งข้อความ
- **Mention Role ID** - ระบุ Role ID เพื่อ mention เมื่อมี notification
- **Rate Limit** - จำกัดความถี่การส่ง (วินาที)

### ⏰ Server Auto Restart Notifications

เมื่อเปิด **Scheduled Auto Restart** ในหน้า Settings:

- **5 นาทีก่อน Restart** - ส่ง notification: `⏰ Server Auto Restart - Server will restart in 5m`
- **1 นาทีก่อน Restart** - ส่ง notification: `⏰ Server Auto Restart - Server will restart in 1m`
- **เมื่อ Restart** - ส่ง notification: `🔄 Server Auto Restart - Server is restarting now...`

**การส่งไปที่ Channel:**
- ส่งไปที่ **Server Status Webhook** ที่ตั้งค่าไว้

---

## ⚙️ Settings (ตั้งค่า)

### 🌐 Network Settings

- **Max Players** - จำนวนผู้เล่นสูงสุด (1-64)
- **Server Port** - Port หลักของ Server (default: 7777)
- **Query Port** - Port สำหรับ Query (default: 27015)
- **Steam Port** - Port สำหรับ Steam (default: 7043)
- **Enable VAC** - เปิด/ปิด VAC Anti-cheat
- **Enable BattlEye** - เปิด/ปิด BattlEye Anti-cheat

### 🔧 Manager Settings

- **Auto Restart on Crash** - รีสตาร์ทอัตโนมัติเมื่อ Server Crash
- **Auto Update Server** - อัพเดท Server อัตโนมัติ
- **Scheduled Auto Restart** - รีสตาร์ท Server อัตโนมัติตามเวลา
  - **Restart Interval** - ตั้งเวลารีสตาร์ท (1-24 ชั่วโมง, default: 6 ชั่วโมง)
  - **Next Restart** - แสดงเวลาที่จะรีสตาร์ทครั้งถัดไป

### การทำงานของ Scheduled Auto Restart

- ตรวจสอบทุก 1 นาที
- เมื่อครบเวลาที่ตั้งไว้ → รีสตาร์ท Server อัตโนมัติ
- ส่ง Discord notification (5 นาที, 1 นาทีก่อน และเมื่อ restart)
- Reset timer หลังจาก restart เสร็จ

---

## 💾 Backups (สำรองข้อมูล)

### สร้าง Backup

- **Create Backup** - สร้าง ZIP backup ของ Server saves
- เก็บไว้ในโฟลเดอร์ที่กำหนด

### กู้คืน Backup

- **Restore Backup** - กู้คืนจาก Backup ที่สร้างไว้
- เลือกไฟล์ Backup ที่ต้องการ

### จัดการ Backup

- **Delete Backup** - ลบ Backup ที่ไม่ต้องการ
- แสดงรายการ Backup ทั้งหมด

---

## 🔧 Configuration Files

### ไฟล์ Config หลัก

- **config.json** - เก็บการตั้งค่าของโปรแกรม
  - Path: `%USERPROFILE%\.scum_server_manager\config.json`

### ไฟล์ Server Config

- **ServerSettings.ini** - ตั้งค่า Server หลัก
  - Path: `F:\Server\SCUM\SCUM\Saved\Config\WindowsServer\ServerSettings.ini`
- **AdminUsers.ini** - รายชื่อ Admin พร้อม Permissions
  - Path: `F:\Server\SCUM\SCUM\Saved\Config\WindowsServer\AdminUsers.ini`
- **ServerSettingsAdminUsers.ini** - รายชื่อ Admin แบบง่าย (SteamID เท่านั้น)
  - Path: `F:\Server\SCUM\SCUM\Saved\Config\WindowsServer\ServerSettingsAdminUsers.ini`

---

## 🔥 Ports และ Firewall

### Ports ที่ใช้

| Port | Protocol | คำอธิบาย |
|------|----------|----------|
| 7777 | UDP | Game Port (default) |
| 27015 | UDP | Query Port |
| 7043 | UDP | Steam Port |

### ตั้งค่า Firewall

เปิด Ports ใน Windows Firewall:

```powershell
# รันใน PowerShell แบบ Administrator
netsh advfirewall firewall add rule name="SCUM Server" dir=in action=allow protocol=UDP localport=7777
netsh advfirewall firewall add rule name="SCUM Query" dir=in action=allow protocol=UDP localport=27015
netsh advfirewall firewall add rule name="SCUM Steam" dir=in action=allow protocol=UDP localport=7043
```

---

## 📁 โครงสร้างโปรเจค

```
SCUMDedicatedServerManager/
├── main.py                      # จุดเริ่มต้นโปรแกรม
├── config.py                    # จัดการการตั้งค่า
├── server_manager.py            # จัดการ Server process
├── steamcmd_manager.py           # จัดการ SteamCMD
├── server_query.py              # Query Server status
├── discord_bot.py               # Discord webhooks
├── requirements.txt             # Dependencies
├── run.bat                      # ไฟล์รันสำหรับ Windows
├── gui/
│   ├── __init__.py
│   ├── app.py                   # หน้าต่างหลัก
│   ├── components.py            # UI components
│   ├── pages.py                 # หน้าต่างต่างๆ
│   ├── game_config_page.py      # หน้า Game Config
│   ├── logs_page.py             # หน้า Logs & Feeds
│   └── discord_page.py          # หน้า Discord Bot
└── README.th.md                 # คู่มือภาษาไทย
```

---

## 🐛 แก้ไขปัญหา

### Server ไม่เริ่มทำงาน

1. ตรวจสอบว่า Ports ว่างหรือไม่
2. ตรวจสอบว่าไฟล์ Server ติดตั้งถูกต้องหรือไม่
3. ดู Console output เพื่อหาข้อความ Error
4. ตรวจสอบว่าไฟล์ ServerSettings.ini ถูกต้องหรือไม่

### SteamCMD ดาวน์โหลดไม่ได้

1. ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต
2. ลองรันในโหมด Administrator
3. ปิด Antivirus ชั่วคราว
4. ตรวจสอบว่า Disk มีพื้นที่ว่างเพียงพอ

### Server ติดตั้งไม่สำเร็จ

1. ตรวจสอบว่าใช้ Steam Account ที่มีเกม SCUM หรือไม่
2. ลองใช้ App ID: `3792580` (ต้องมี Steam Account)
3. ตรวจสอบว่า Disk มีพื้นที่ว่างเพียงพอ (อย่างน้อย 20GB)
4. ดู Console output เพื่อหาข้อความ Error

### CPU/Memory สูง

นี่เป็นเรื่องปกติสำหรับ SCUM Server แนะนำ Spec:

- **RAM**: 8GB+ (แนะนำ 16GB)
- **CPU**: 4+ cores (แนะนำ 6+ cores)
- **Storage**: SSD (แนะนำ)
- **Network**: Broadband connection

### Discord ไม่ส่งข้อความ

1. ตรวจสอบว่า Webhook URL ถูกต้อง
2. ตรวจสอบว่าเปิด "Enable Discord Notifications" แล้ว
3. ตรวจสอบว่าเปิด Feed ที่ต้องการแล้ว
4. ตรวจสอบว่า Server Status Webhook ตั้งค่าไว้สำหรับ Auto Restart

### Auto Restart ไม่ทำงาน

1. ตรวจสอบว่าเปิด "Scheduled Auto Restart" แล้ว
2. ตรวจสอบว่า Server กำลังรันอยู่
3. ตรวจสอบว่า Restart Interval ตั้งค่าไว้แล้ว
4. ดู Console output เพื่อหาข้อความ Error

---

## 📝 หมายเหตุสำคัญ

### Steam Account

- SCUM Dedicated Server (App ID: 3792580) **ต้องใช้ Steam Account ที่มีเกม SCUM**
- ไม่สามารถใช้ `anonymous` login ได้
- ต้องกรอก Username และ Password ของ Steam Account

### Server Console

- เมื่อใช้คำสั่ง `start SCUMServer.exe ...` Server จะเปิด Console แยก
- Console ของ Server จะไม่แสดงในโปรแกรม
- ต้องดู Console ในหน้าต่างของ Server โดยตรง

### File Paths

- ตรวจสอบว่า Path ที่ตั้งค่าไว้ถูกต้อง
- ใช้ Path แบบเต็ม (Full Path) เช่น `F:\Server\SCUM`
- ตรวจสอบว่า Disk มีพื้นที่ว่างเพียงพอ

---

## 📄 License

โปรเจคนี้ใช้ MIT License - ดูรายละเอียดในไฟล์ [LICENSE](LICENSE)

## 🤝 Contributing

ยินดีรับ Contribution! กรุณาส่ง Pull Request

## ⚠️ Disclaimer

นี่เป็นเครื่องมือที่ไม่เป็นทางการและไม่เกี่ยวข้องกับ Gamepires หรือ SCUM
SCUM เป็นเครื่องหมายการค้าของ Gamepires d.o.o.

---

Made with ❤️ for the SCUM community
