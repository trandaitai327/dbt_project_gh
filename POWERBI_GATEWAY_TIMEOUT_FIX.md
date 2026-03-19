# Power BI Gateway Timeout Fix - Step by Step

## 🎯 MỤC TIÊU

Tăng Power BI Gateway timeout từ **10 phút** (default) lên **120 phút** (2 giờ) để:
- ✅ Power BI refresh data lớn (>1GB) không bị timeout
- ✅ Giảm "Exception while reading from stream" errors
- ✅ Giảm connection timeout trong PostgreSQL logs

---

## 📋 YÊU CẦU

- ✅ Access vào máy cài Power BI Gateway (Windows)
- ✅ Admin rights trên máy Gateway
- ✅ Gateway đã được cài đặt và đang chạy

---

## 🔍 BƯỚC 1: TÌM GATEWAY MACHINE

### Cách 1: Check Power BI Service

1. Mở **Power BI Service** (app.powerbi.com)
2. Click ⚙️ **Settings** → **Manage connections and gateways**
3. Tab **Gateways**
4. Xem tên Gateway và machine name
5. Note lại **Gateway machine IP/hostname**

### Cách 2: Check PostgreSQL Connections

Gateway sẽ có connections với application_name = **"Mashup Engine"**

**Từ server PostgreSQL**:
```bash
ssh warehouse01
docker exec pg-dwh psql -U postgres -d postgres -c "
SELECT client_addr, application_name, count(*)
FROM pg_stat_activity
WHERE application_name LIKE '%Mashup%'
GROUP BY client_addr, application_name;
"
```

**Output sẽ cho biết IP của Gateway**, ví dụ:
```
 client_addr  | application_name | count
--------------+------------------+-------
 172.17.10.25 | Mashup Engine    |     5
```

→ **Gateway machine IP**: 172.17.10.25

---

## 🖥️ BƯỚC 2: REMOTE VÀO GATEWAY MACHINE

### Option A: Remote Desktop (Recommended)

**Từ máy Windows**:
1. Start → **Remote Desktop Connection** (mstsc.exe)
2. Computer: `172.17.10.25` (hoặc hostname)
3. Username/Password: Admin credentials
4. Click **Connect**

**Từ máy Linux/Mac**:
```bash
# Install rdesktop hoặc remmina
rdesktop 172.17.10.25
```

### Option B: SSH (Nếu có OpenSSH trên Windows)

```bash
ssh administrator@172.17.10.25
```

---

## ⚙️ BƯỚC 3: TĂNG GATEWAY TIMEOUT

Có **3 cách** để tăng timeout. Chọn 1 trong 3:

---

### 🥇 CÁCH 1: VIA GUI (DỄ NHẤT - RECOMMENDED)

**Trên Gateway machine**:

#### 3.1. Mở Gateway Configuration

1. Start → Tìm **"On-premises data gateway"**
2. Click mở Gateway application
3. Sign in với account Power BI của bạn (nếu chưa login)

#### 3.2. Increase Timeout

1. Click biểu tượng **⚙️ Settings** (góc trên bên phải)
2. Tab **Network**
3. Tìm section **"Configure HTTP timeout"**

   **BEFORE**:
   ```
   Timeout (minutes): 10
   ```

   **CHANGE TO**:
   ```
   Timeout (minutes): 120
   ```

4. Click **Apply**
5. Gateway sẽ tự động restart (chờ 30 giây)

#### 3.3. Verify

1. Settings → Network
2. Confirm: **Timeout (minutes): 120** ✓

**DONE!** Skip to Bước 4.

---

### 🥈 CÁCH 2: EDIT CONFIG FILE (NẾU KHÔNG CÓ GUI)

**Trên Gateway machine, mở PowerShell as Administrator**:

#### 3.1. Stop Gateway Service

```powershell
Stop-Service -Name "PBIEgwService" -Force
Get-Service -Name "PBIEgwService"  # Should show "Stopped"
```

#### 3.2. Backup Config File

```powershell
$configPath = "C:\Program Files\On-premises data gateway\Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config"

# Backup
$backupPath = "$configPath.backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
Copy-Item $configPath $backupPath
Write-Host "Backed up to: $backupPath"
```

#### 3.3. Edit Config

```powershell
# Load XML
[xml]$config = Get-Content $configPath

# Tìm hoặc tạo appSettings section
$appSettings = $config.configuration.appSettings
if ($appSettings -eq $null) {
    $appSettings = $config.CreateElement("appSettings")
    $config.configuration.AppendChild($appSettings) | Out-Null
}

# Function để add/update setting
function Set-ConfigValue {
    param($key, $value)

    $existing = $appSettings.add | Where-Object { $_.key -eq $key }
    if ($existing) {
        $existing.value = $value
        Write-Host "Updated: $key = $value"
    } else {
        $newAdd = $config.CreateElement("add")
        $newAdd.SetAttribute("key", $key)
        $newAdd.SetAttribute("value", $value)
        $appSettings.AppendChild($newAdd) | Out-Null
        Write-Host "Added: $key = $value"
    }
}

# Set timeout values
Set-ConfigValue "QueryTimeoutInSeconds" "7200"      # 120 minutes
Set-ConfigValue "ConnectionTimeoutInSeconds" "300"  # 5 minutes

# Save
$config.Save($configPath)
Write-Host "Config saved successfully!"
```

#### 3.4. Start Gateway Service

```powershell
Start-Service -Name "PBIEgwService"
Get-Service -Name "PBIEgwService"  # Should show "Running"
```

**DONE!** Skip to Bước 4.

---

### 🥉 CÁCH 3: MANUAL EDIT (SIMPLEST)

**Trên Gateway machine**:

#### 3.1. Stop Gateway

1. Start → Services (services.msc)
2. Tìm **"On-premises data gateway service"**
3. Right-click → **Stop**
4. Wait until Status = "Stopped"

#### 3.2. Edit Config File

1. Mở **Notepad** as Administrator:
   - Start → Notepad → Right-click → **Run as administrator**

2. File → Open:
   ```
   C:\Program Files\On-premises data gateway\Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config
   ```

3. Tìm section `<appSettings>` (thường ở đầu file sau `<configuration>`)

4. **Nếu KHÔNG CÓ `<appSettings>`**, thêm sau dòng `<configuration>`:
   ```xml
   <configuration>
     <appSettings>
       <add key="QueryTimeoutInSeconds" value="7200"/>
       <add key="ConnectionTimeoutInSeconds" value="300"/>
     </appSettings>

     <!-- rest of file -->
   ```

5. **Nếu ĐÃ CÓ `<appSettings>`**, tìm và sửa/thêm:
   ```xml
   <appSettings>
     <!-- Existing settings -->
     <add key="QueryTimeoutInSeconds" value="7200"/>
     <add key="ConnectionTimeoutInSeconds" value="300"/>
   </appSettings>
   ```

6. **Save** file (Ctrl+S)

#### 3.3. Start Gateway

1. Services → "On-premises data gateway service"
2. Right-click → **Start**
3. Wait until Status = "Running"

**DONE!**

---

## ✅ BƯỚC 4: VERIFY TIMEOUT SETTINGS

### 4.1. Check Gateway Status

**Power BI Service**:
1. Settings → Manage connections and gateways
2. Tab **Gateways**
3. Check Gateway status: Should show **🟢 Online**

### 4.2. Check Config (PowerShell)

**Trên Gateway machine**:
```powershell
$configPath = "C:\Program Files\On-premises data gateway\Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config"
[xml]$config = Get-Content $configPath

# Display timeout settings
$config.configuration.appSettings.add | Where-Object {
    $_.key -like "*Timeout*"
} | Format-Table key, value
```

**Expected output**:
```
key                         value
---                         -----
QueryTimeoutInSeconds       7200
ConnectionTimeoutInSeconds  300
```

### 4.3. Check Service

**PowerShell**:
```powershell
Get-Service -Name "PBIEgwService" | Select-Object Name, Status, StartType
```

**Expected**:
```
Name          Status  StartType
----          ------  ---------
PBIEgwService Running Automatic
```

---

## 🧪 BƯỚC 5: TEST REFRESH

### 5.1. Test Connection

**Power BI Service**:
1. Settings → Manage connections and gateways
2. Tab **Connections**
3. Tìm PostgreSQL connection (172.17.90.120)
4. Click **⋮** → **Test connection**
5. Should show **✓ Success**

### 5.2. Test Dataset Refresh

**Power BI Service**:
1. Workspace → Dataset
2. Click **⋮** → **Refresh now**
3. Monitor refresh (có thể mất 15-30 phút cho data lớn)
4. Check **Refresh history**

**Expected results**:
- ✅ Status: Completed
- ✅ Duration: 15-30 minutes (tùy data size)
- ✅ No "Exception while reading from stream" error

---

## 📊 BƯỚC 6: MONITOR POSTGRESQL

### 6.1. Watch Active Connections

**Trong khi Power BI đang refresh**, check PostgreSQL:

```bash
ssh warehouse01

# Monitor active Mashup Engine connections
watch -n 5 'docker exec pg-dwh psql -U postgres -d postgres -c "
SELECT pid, client_addr, state,
       now() - query_start as duration,
       LEFT(query, 60) as query
FROM pg_stat_activity
WHERE application_name = '\''Mashup Engine'\''
ORDER BY query_start;
"'
```

**Expected behavior**:
```
Status: Active (đang query)
Duration: 0-30 minutes (tùy data size)
Query: SELECT ... FROM large_table
```

### 6.2. Check for Timeouts

```bash
# Check recent timeout errors
docker logs pg-dwh --since 10m 2>&1 | grep -i "could not receive.*Mashup\|timeout"

# Should see MUCH FEWER timeouts now!
```

---

## 📈 EXPECTED IMPROVEMENTS

### TRƯỚC KHI FIX

```
Power BI Refresh Attempt:
  00:00 - Start refresh
  00:05 - Connect to PostgreSQL ✓
  00:10 - Start loading data (11GB table)
  00:15 - Transfer 20% (2GB)
  10:00 - GATEWAY TIMEOUT ✗
  10:00 - "Exception while reading from stream" ✗

PostgreSQL Logs:
  [Mashup Engine] Connection timed out (mỗi 20 giây)
  [Mashup Engine] Connection reset by peer (nhiều lần)
```

### SAU KHI FIX

```
Power BI Refresh Attempt:
  00:00 - Start refresh
  00:05 - Connect to PostgreSQL ✓
  00:10 - Start loading data (11GB table)
  05:00 - Transfer 25% (2.75GB)
  10:00 - Transfer 50% (5.5GB)
  15:00 - Transfer 75% (8.25GB)
  20:00 - Transfer 100% (11GB) ✓
  22:00 - Apply transformations ✓
  25:00 - Refresh complete ✓

PostgreSQL Logs:
  [Mashup Engine] Connected
  [Mashup Engine] Query running (20 minutes)
  [Mashup Engine] Query completed
  No timeout errors! ✓
```

---

## 🚨 TROUBLESHOOTING

### Issue 1: Không Tìm Thấy Gateway Config File

**Error**: File not found at `C:\Program Files\On-premises data gateway\...`

**Solution**:
```powershell
# Tìm Gateway install location
Get-ChildItem "C:\Program Files" -Recurse -Filter "Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config" -ErrorAction SilentlyContinue

# Hoặc check registry
Get-ItemProperty "HKLM:\SOFTWARE\Microsoft\On-premises data gateway" -ErrorAction SilentlyContinue
```

### Issue 2: Gateway Service Không Start Được

**Error**: Service fails to start after config change

**Solution**:
```powershell
# Restore backup
$configPath = "C:\Program Files\On-premises data gateway\Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config"
$backupPath = "$configPath.backup_*"  # Find latest backup

# Restore
Copy-Item (Get-ChildItem $backupPath | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName $configPath -Force

# Start service
Start-Service -Name "PBIEgwService"
```

### Issue 3: Vẫn Bị Timeout Sau Khi Tăng Timeout

**Possible causes**:
1. **Config chưa apply** → Restart Gateway lại
2. **Cache cũ** → Clear Gateway cache:
   ```powershell
   Remove-Item "C:\ProgramData\Microsoft\On-premises data gateway\Cache\*" -Recurse -Force
   Restart-Service -Name "PBIEgwService"
   ```
3. **Network issue** → Check network connectivity
4. **Data quá lớn** → Setup Incremental Refresh (xem POWERBI_LARGE_DATA_SOLUTION.md)

### Issue 4: Permission Denied Khi Edit File

**Solution**:
```powershell
# Take ownership
takeown /f "C:\Program Files\On-premises data gateway\Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config"

# Grant full control
icacls "C:\Program Files\On-premises data gateway\Microsoft.PowerBI.DataMovement.Pipeline.GatewayCore.dll.config" /grant Administrators:F

# Now edit file
```

---

## 📝 TIMEOUT VALUES EXPLAINED

### QueryTimeoutInSeconds

**Default**: 600 (10 minutes)
**Recommended**: 7200 (120 minutes = 2 giờ)

**Ý nghĩa**: Thời gian tối đa Gateway chờ query complete.

**Khi nào trigger**:
- Query chạy quá lâu
- Data transfer lớn chậm

**Increase to**: 7200s cho datasets lớn (>1GB)

### ConnectionTimeoutInSeconds

**Default**: 30 (30 seconds)
**Recommended**: 300 (5 minutes)

**Ý nghĩa**: Thời gian chờ establish connection ban đầu.

**Khi nào trigger**:
- PostgreSQL server chậm response
- Network latency cao
- Server busy (nhiều connections)

**Increase to**: 300s để handle slow connections

---

## 🎯 CHECKLIST - DONE

Sau khi làm xong, confirm:

- [ ] ✅ Gateway service đang running
- [ ] ✅ Config file có `QueryTimeoutInSeconds = 7200`
- [ ] ✅ Config file có `ConnectionTimeoutInSeconds = 300`
- [ ] ✅ Gateway status online trong Power BI Service
- [ ] ✅ Test connection thành công
- [ ] ✅ Test refresh dataset không bị timeout
- [ ] ✅ PostgreSQL logs không còn nhiều Mashup Engine timeouts

---

## 📞 NEXT STEPS

### Sau khi tăng timeout:

1. **Monitor refresh lần đầu**: Sẽ mất 15-30 phút (tùy data size)
2. **Setup Incremental Refresh**: Để giảm data size và tăng tốc độ refresh (xem `POWERBI_LARGE_DATA_SOLUTION.md`)
3. **Schedule refresh**: Power BI Service → Dataset → Settings → Scheduled refresh

### Nếu vẫn gặp vấn đề:

1. Share error message đầy đủ
2. Check Gateway logs: `C:\Users\<User>\AppData\Local\Microsoft\On-premises data gateway\GatewayLogs\`
3. Check PostgreSQL logs: `docker logs pg-dwh --since 30m`

---

## 📚 RELATED DOCS

- `POWERBI_POSTGRESQL_FIX.md` - TCP keepalive và connection issues
- `POWERBI_LARGE_DATA_SOLUTION.md` - Incremental refresh và data optimization
- `E2E_DATA_PLATFORM_DOCUMENTATION.md` - Full platform documentation

---

**Tạo**: 2026-02-07
**Server**: 172.17.90.120 (pg-dwh)
**Gateway**: 172.17.10.25 (hoặc machine khác)
