# 更新日誌 (Changelog)

本文件記錄 **穿戴式視覺輔助系統 (DEWANS)** 的所有重要變更。格式參考 [Keep a Changelog](https://keepachangelog.com/zh-TW/1.1.0/)。

---

## [2026-12-03]

### 新增 (Added)
- **YOLO 多幀時序濾波與街道危害類別** (`20295aa`)
  - 於手機端邊緣偵測 (`mobile_app/src/services/edgeDetector.ts`) 新增多幀時序濾波機制，降低單幀誤報。
  - 新增 `yolo_test/custom_hazards.yaml` 街道危害類別設定，強化導盲場景常見障礙物支援。
  - 新增路徑對齊提示（含語音 `ttsService.ts` 與畫面樣式調整）與影片測試模式，方便離線驗證與開發除錯。

---

## [2026-11-21]

### 新增 (Added)
- **超音波近身手勢虛擬按鍵與 PWA 離線應用** (`0ae1640`)
  - **韌體 (`chest_vision.ino`)**：停用易卡死的硬體 BOOT 鍵，改採超音波近身手勢控制（`<14cm` 揮手拍照、長按錄音提問）；實作手勢與急煞雙區仲裁，並新增 HTTP `/trigger` 虛擬快門端點與遙測資料。
  - **手機端 (`mobile_app`)**：從 Capacitor 架構遷移至 PWA 離線應用，透過 Service Worker 快取約 50MB 的 ONNX 模型與靜態資源，並補齊圖示與 manifest 設定。
  - **文件與腳本**：更新 `INTEGRATION_GUIDE.md`、`README.md`、`YOLO_SELECTION_AND_EDGE_INFERENCE.md` 與 `scripts/launch.ps1` 的 PWA 打包與啟動指引。

---

## [2026-11-19]

### 變更 (Changed)
- **韌體重構與腳位定義更新** (`d20975e`)
  - 降噪精簡 `chest_vision.ino` 序列埠除錯日誌、整理註解並更新硬體腳位定義，同步更新 `README.md` 與 `INTEGRATION_GUIDE.md`。

### 文件 (Documentation)
- **README 優化與啟動器自動配對** (`1853d41`)
  - 優化 `README.md` 系統架構與操作說明。
  - 強化 `scripts/launch.ps1` 與一鍵啟動執行檔的相機自動配對流程。

---

## [2026-11-08]

### 新增 (Added)
- **mDNS 區網廣播、相機動態探針與無障礙介面升級** (`3e79175`)
  - **韌體端**：引入 `ESPmDNS` 註冊 `visualassist.local`，強化 CORS 前綴校驗。
  - **前端與連線**：相機預設位址改為 `visualassist.local`，新增開機與斷線自動動態探測機制 (Auto-Discovery Probe)。
  - **無障礙介面**：於 `App.tsx` 與 `styles.css` 新增巨型按鈕、高對比視覺樣式與 `Enter`/`Space` 鍵盤操作支援。

### 修復 (Fixed)
- 修復韌體 `playHandler` 異常退出時 `audioPlaybackActive` 未重設導致麥克風永久靜音的死鎖問題 (`3e79175`)。
- 音訊端 `playTone` 改用單例 `AudioContext` 防止行動端硬體 Context 耗盡崩潰，並強化胸前板推播失敗時的手機本機語音退避機制 (`3e79175`)。
- 邊緣推論預先分配 `Float32Array` 緩衝區並及時釋放張量，消除每秒約 20MB 的記憶體 GC 停頓 (`3e79175`)。

---

## [2026-11-05]

### 安全性 (Security)
- **API Key、CORS 與日誌安全強化** (`e2f7c7d`)
  - 強化 API Key 管理機制、設定 CORS 來源白名單並實作日誌敏感資訊脫敏。

### 新增 (Added)
- **本地 YOLO 測試環境** (`579032b`)
  - 新增 `yolo_test` 本地 YOLO 測試腳本與相依套件配置。

---

## [2026-10-17]

### 變更 (Changed)
- **音訊防護、按鈕防抖與張量相容性** (`ce0da8c`)
  - 完善音訊回饋防護機制、加入按鈕防抖鎖定，並提升 YOLOv8 張量佈局相容性。

---

## [2026-10-15]

### 新增 (Added)
- **雙埠 HTTP 串流控制與胸前語音播放** (`70fc68e`)
  - 實現雙埠 HTTP 串流控制、胸前麥克風訊號增益調整與 MAX98357 語音播放支援。

---

## [2026-10-14]

### 修復 (Fixed)
- **ESP32 雙向音訊與 AI 控制修復** (`c138276`)
  - 修復 ESP32 雙向音訊傳輸及 AI 分析觸發控制問題。

---

## [2026-10-11]

### 新增 (Added)
- **硬體急煞、安全錐過濾與 Gemini 多模態整合** (`76a81f4`)
  - 完善 ESP32-S3 胸前硬體急煞與雙向音訊串流，升級手機端中央安全錐過濾與 Gemini 多模態問答整合。

---

## [2026-09-24]

### 新增 (Added)
- **長按錄音提問與 YOLOv8n ONNX 邊緣推論** (`2b4b40f`)
  - 實作胸前板長按錄音提問、Gemini 雙向語音互動與手機端 YOLOv8n ONNX 邊緣推論。

---

## [2026-09-18]

### 新增 (Added)
- **三層混合邊緣避障架構** (`01bd726`)
  - 建立結合胸前硬體反射、手機邊緣動態感知與雲端多模態認知的三層協同避障系統架構。

---

## [2026-09-08]

### 文件 (Documentation)
- **README 文件升級** (`62ac3b2`)
  - 升級 `README.md` 專案說明與架構圖表。

### 新增 (Added)
- **專案初始化** (`118e6dc`)
  - 建立初始專案結構與基礎程式碼 (`first commit`)。
