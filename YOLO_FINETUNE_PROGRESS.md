# YOLO 19 類視障街景微調與系統整合進度紀錄

本文件完整記錄 **VisualAssist System（DEWANS）** 第 1 層手機邊緣動態感知（YOLOv8n）從開源資料集調研、類別收斂、雲端微調訓練、ONNX 模型部署到前後端功能整合的完整進度與數據。

---

## 1. 開源資料集與參考專案來源

### 1.1 採用與調研資料集
| 名稱 / 來源 | 連結 | 規模與格式 | 在本專案的角色與特色 |
| :--- | :--- | :--- | :--- |
| **ROD-Dataset** (`Abtinzandi/Obstacle-Detection-Dataset-YOLO`) | [Hugging Face](https://huggingface.co/datasets/Abtinzandi/Obstacle-Detection-Dataset-YOLO) | 24,326 張影像 / 25 類（YOLO TXT） | **主力訓練資料集**。同時涵蓋行人、車輛等動態威脅與階梯、電線桿、人孔蓋、三角錐等靜態危害。 |
| **SANPO Dataset** (`google-research-datasets/sanpo_dataset`) | [GitHub](https://github.com/google-research-datasets/sanpo_dataset) | 實景與合成視訊 + 深度圖 + 全景分割 | 含**胸口高度（chest-level）**第一人稱人行道視角，列為後續視角校正參考。 |
| **Blind-road-and-crosswalk-dataset** (`qweawq`) | [GitHub](https://github.com/qweawq/Blind-road-and-crosswalk-dataset) | 導盲磚與斑馬線實景 | 預留用於補強 `tactile_paving`（導盲磚）與 `crosswalk`（斑馬線）路徑導引。 |
| **BLV-Road-Nav-Accessibility** (`Shohan29531`) | [GitHub](https://github.com/Shohan29531/BLV-Road-Nav-Accessibility) | 視障道路導航影片與標註 | 涵蓋緣石（Curbs）、斜坡（Ramps）等無障礙設施參考。 |
| **Obstacle-Dataset** (`TW0521`) | [GitHub](https://github.com/TW0521/Obstacle-Dataset) | 盲道／人行道動靜態障礙物 | 戶外人行道障礙物補充參考。 |

### 1.2 標竿開源專案借鏡
| 專案名稱 | 連結 | 借鏡設計與整合至本專案的效果 |
| :--- | :--- | :--- |
| **ARIADNE (`blind_navigation`)** | [GitHub](https://github.com/wink-wink-wink555/blind_navigation) | 參考其 `path_alignment` 與時序優先級仲裁，實作「**連續 2 幀防閃爍濾波**」、「**導盲磚／斑馬線水平偏移提示**」與「**影片回放測試**」。 |
| **object-detection-YOLOv8-vision-impaired** | [GitHub](https://github.com/hichman662/object-detection-YOLOv8-vision-impaired) | 參考其 13 類街道危害定義（階梯、坑洞、三角錐、車阻、柱子、樹穴、立牌等）與小樣本正則化（Weight Decay + 資料增強）。 |
| **Sidewalk-Obstacle-Detection** | [GitHub](https://github.com/the0807/Sidewalk-Obstacle-Detection) | 參考 YOLOv8 人行道障礙物推論與驗證流程。 |

---

## 2. 類別收斂與資料集轉換（80 / 25 類 → 19 類）

標準 COCO 80 類缺乏街道危害且包含大量室內無關物件；ROD-Dataset 25 類則包含佔滿畫面的背景框。透過 [prepare_rod_dataset.py](file:///c:/VisualAssist_System/yolo_test/prepare_rod_dataset.py) 依 [custom_hazards.yaml](file:///c:/VisualAssist_System/yolo_test/custom_hazards.yaml) 進行過濾與語義合併：

### 2.1 過濾／砍除的類別
* **COCO 無關類別（~60+ 類）**：移除 `toothbrush`、`fork`、`pizza`、`giraffe`、`tv` 等與步行安全無關的物件，避免語音警報疲勞（Alert Fatigue）並集中 `YOLOv8n`（~3.14M 參數）容量。
* **ROD 大面積背景類**：移除 `Building`（建築物）、`Road`（馬路），避免邊界框佔滿畫面導致單目距離公式誤判為正前方極近威脅。
* **ROD 次要／非核心類**：過濾 `Tree`、`Dog`、`Bench`、`Fire hydrant`、`Electrical Box`、`Bicycle Rack`、`Chair`。

### 2.2 最終 19 類定義與映射表
| ID | 類別名稱 | 中文標籤 | ROD-Dataset 來源對應 |
| :---: | :--- | :--- | :--- |
| `0` | `person` | 行人 | `Person` (3) |
| `1` | `bicycle` | 自行車 | `Bike` (0) |
| `2` | `car` | 車輛 | `Car` (2) |
| `3` | `motorcycle` | 機車 | `Motorcycle` (8) |
| `4` | `bus` | 公車 | `Bus` (16) |
| `5` | `truck` | 大型車輛 | `Truck` (15) |
| `6` | `stairs` | 階梯 | `Stairs` (4) |
| `7` | `pole` | 電線桿／柱子 | `Electrical Pole` (6) |
| `8` | `bollard` | 車阻 | `Teraffic Barrel` (20) |
| `9` | `pothole` | 路面坑洞 | `Manhole` (11) |
| `10` | `traffic_cone` | 三角錐 | `Traffic Cone` (18) |
| `11` | `standing_sign` | 立牌障礙 | `Traffic sign` (5) |
| `12` | `road_maintenance` | 施工區域 | `Guard rail` (13) |
| `13` | `tree_pit` | 樹穴 | *(預留，供本地資料補強)* |
| `14` | `planter` | 花台 | `Plant Pot` (21) |
| `15` | `streetlight` | 路燈桿 | *(預留，供本地資料補強)* |
| `16` | `trash_can` | 垃圾桶 | `Dustbin` (9) |
| `17` | `crosswalk` | 斑馬線 | `Pedestrian crosswalk` (14) |
| `18` | `tactile_paving` | 導盲磚 | *(預留，供導盲磚資料集補強)* |

### 2.3 轉換後資料集統計
* **訓練集（`train`）**：**14,745 張圖片** / **25,251 個標註框**
* **驗證集（`val`）**：**2,706 張圖片** / **4,478 個標註框**
* **測試集（`test`）**：**1,206 張圖片** / **1,810 個標註框**
* **有效影像總計**：**18,657 張**

---

## 3. 雲端微調訓練與驗證成果

### 3.1 訓練環境與超參數
* **硬體與框架**：Google Colab `NVIDIA L4`（22,563 MiB VRAM）、Ultralytics `8.4.236`、PyTorch `2.14.1+cu130`
* **基底模型**：`yolov8n.pt`（73 層、3,137,081 參數、8.7 GFLOPs）
* **訓練設定**：`epochs=20`、`batch=64`、`imgsz=640`、`cache=True`、`weight_decay=0.0005`
* **穿戴場景資料增強**：`hsv_h=0.015`、`hsv_s=0.6`、`hsv_v=0.4`、`degrees=5.0`、`scale=0.5`、`fliplr=0.5`、`mosaic=1.0`
* **總訓練時間**：約 54 分鐘（含下載、轉換、20 epochs 訓練與 ONNX 匯出）

### 3.2 驗證集表現（2,706 張圖片 / 4,478 實例）
* **整體指標**：**Precision `0.788`**｜**Recall `0.758`**｜**mAP@50 `0.782`**｜**mAP@50-95 `0.581`**

| 類別 | 驗證圖片數 | 實例數 | Precision | Recall | mAP@50 | mAP@50-95 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **all** | 2,706 | 4,478 | **0.788** | **0.758** | **0.782** | **0.581** |
| `traffic_cone` | 123 | 171 | 0.916 | 0.965 | **0.972** | 0.698 |
| `trash_can` | 99 | 153 | 0.967 | 0.908 | **0.942** | 0.823 |
| `bollard` | 13 | 17 | 0.890 | 0.941 | **0.941** | 0.906 |
| `stairs` | 237 | 339 | 0.847 | 0.917 | **0.938** | 0.701 |
| `planter` | 25 | 37 | 0.897 | 0.943 | **0.935** | 0.760 |
| `bus` | 100 | 150 | 0.822 | 0.873 | **0.909** | 0.688 |
| `car` | 557 | 1,003 | 0.852 | 0.850 | **0.903** | 0.631 |
| `truck` | 134 | 159 | 0.880 | 0.836 | **0.899** | 0.696 |
| `person` | 347 | 1,033 | 0.752 | 0.841 | **0.868** | 0.564 |
| `crosswalk` | 317 | 429 | 0.809 | 0.783 | **0.807** | 0.584 |
| `bicycle` | 88 | 95 | 0.824 | 0.716 | 0.784 | 0.618 |
| `standing_sign` | 84 | 114 | 0.662 | 0.772 | 0.770 | 0.523 |
| `motorcycle` | 51 | 82 | 0.690 | 0.720 | 0.752 | 0.517 |
| `pole` | 71 | 85 | 0.689 | 0.443 | 0.500 | 0.275 |
| `road_maintenance` | 105 | 131 | 0.816 | 0.351 | 0.409 | 0.245 |
| `pothole` | 455 | 480 | 0.299 | 0.267 | 0.190 | 0.071 |

---

## 4. 系統前後端整合與檔案異動

| 檔案 | 異動與功能說明 |
| :--- | :--- |
| [yolov8n_19cls_best.pt](file:///c:/VisualAssist_System/yolo_test/yolov8n_19cls_best.pt) | 雲端微調產出之最佳 PyTorch 權重（`6.21 MB`）。 |
| [yolov8n.onnx](file:///c:/VisualAssist_System/mobile_app/public/models/yolov8n.onnx) | 匯出並部署至手機端的 ONNX 模型（`12.2 MB`，輸入 `[1, 3, 640, 640]`，輸出 `[1, 23, 8400]`）。 |
| [edgeDetector.ts](file:///c:/VisualAssist_System/mobile_app/src/services/edgeDetector.ts) | 1. 依輸出通道數自動切換 `COCO_CLASSES`（84）與 `CUSTOM_19_CLASSES`（23）。<br>2. 新增 `applyTemporalFilter()` 連續 2 幀（`IoU >= 0.25`）防閃爍濾波。<br>3. 新增 `evaluatePathAlignment()` 計算導盲磚／斑馬線水平偏移，並將導引類固定標為 `safe`。 |
| [App.tsx](file:///c:/VisualAssist_System/mobile_app/src/App.tsx) | 在中央安全錐無碰撞威脅時，以 8 秒冷卻柔和播報路徑對齊提示，維持安全優先級。 |
| [run_test.py](file:///c:/VisualAssist_System/yolo_test/run_test.py) | 新增 `--video` 與 `--min-hits`（預設 2），支援 `.mp4` 影片串流與連續幀濾波實測。 |
| [prepare_rod_dataset.py](file:///c:/VisualAssist_System/yolo_test/prepare_rod_dataset.py) | ROD-Dataset 自動下載（支援 `--skip-download`）、過濾背景框與 19 類映射腳本。 |
| [train_custom.py](file:///c:/VisualAssist_System/yolo_test/train_custom.py) | 本機 19 類微調訓練腳本（含正則化與戶外 HSV 增強參數）。 |
| [export_onnx.bat](file:///c:/VisualAssist_System/yolo_test/export_onnx.bat) | 支援傳入自訂 `.pt` 路徑一鍵轉出固定形狀 ONNX 並覆蓋至 `mobile_app/public/models/yolov8n.onnx`。 |
| [custom_hazards.yaml](file:///c:/VisualAssist_System/yolo_test/custom_hazards.yaml) | 19 類視障街景微調類別設定檔。 |

---

## 5. 驗證狀態與後續待辦

### 已完成驗證
* `npx tsc --noEmit`（`mobile_app/`）：`TypeScript: No errors found`（exit 0）。
* `onnxruntime` 本地載入檢查：確認 `yolov8n.onnx` 輸入為 `[1, 3, 640, 640]`、輸出為 `[1, 23, 8400]`。
* `python yolo_test\run_test.py --help`：影片測試與連續幀濾波參數載入通過。
* 簡報同步產出：Canva 10 頁進度簡報「DEWANS 整合進度」（`DAHdl_IWiUo`）。

### 後續優化方向
1. **弱項類別與台灣街景補強**：從驗證數據可見 `pothole`（mAP@50 19.0%）、`road_maintenance`（40.9%）與 `pole`（50.0%）仍有提升空間，且 `tree_pit`、`streetlight`、`tactile_paving` 尚未納入訓練樣本；後續可混入 `qweawq/Blind-road-and-crosswalk-dataset` 與 ESP32-S3 實拍台灣騎樓／路面影像進行第二輪微調。
2. **實機影片與手機推論延遲實測**：使用 ESP32-S3 實錄行走影片透過 `python yolo_test\run_test.py --model yolo_test\yolov8n_19cls_best --video <影片>` 驗證時序濾波與路徑對齊表現，並實測手機 PWA 端推論 FPS。
