# 猛獸派對自動釣魚腳本 (Party Animals Automatic Fishing)

這是一個基於 Python 與 OpenCV 圖像辨識技術設計的《猛獸派對》（Party Animals）自動釣魚輔助腳本。本工具透過畫面偵測，自動進行起竿、拋竿、等魚、收線以及結算等操作，旨在減少重複性操作。

> **免責聲明：**
> 本專案僅供學術交流與技術研究使用。使用自動化腳本可能違反遊戲的使用者協定，並存在帳號受限或封禁的風險。請使用者自行評估並承擔使用風險，作者對此不承擔任何法律責任或損失。

---

## 功能特點

- **圖像比對辨識**：使用 OpenCV 進行畫面比對，辨識釣魚狀態、咬鉤時機及結算畫面。
- **自動持竿檢查**：偵測到角色未手持魚竿時，會自動呼叫武器輪盤（預設 `C` 鍵）並移動滑鼠選取釣竿。
- **雙執行緒收線**：在魚上鉤時，啟動獨立執行緒進行高頻率點擊模擬，提升收魚判定機率。
- **一鍵暫停功能**：執行期間按下 `鍵盤 = 鍵` 即可隨時暫停或恢復腳本。暫停時會自動嘗試收竿一次，避免角色原地發呆。
- **防誤觸保護**：透過角色指標辨識（`you_indicator.png`），確認遊戲視窗處於可運作狀態，防止在切換視窗時誤操作。

---

## 專案結構

請確保您的專案目錄結構如下所示：

```text
├── image/
│   ├── caught.png               # 捕獲魚隻結算畫面圖示
│   ├── exclamation.png          # 魚隻咬鉤時出現的驚嘆號
│   ├── F_fishing_ui.png         # 畫面提示可按 F 釣魚之 UI 
│   ├── first_caught.png         # 首次捕獲新魚隻之結算畫面圖示
│   ├── fishing_active_ui.png    # 釣魚進行中（拋竿後等待）的 UI 狀態
│   ├── rod_icon.png             # 呼叫 C 輪盤時的釣竿圖示
│   ├── unused.png               # 備用圖示
│   └── you_indicator.png        # 辨識本尊角色或遊戲介面是否正常的指標
├── venv/                        # Python 虛擬環境（可選）
├── .gitignore
├── main.py                      # 腳本主程式
└── requirements.txt             # 依賴套件清單
```

> **注意**：由於不同使用者的螢幕解析度、遊戲畫質與顯示比例不同，若腳本無法正常偵測，建議您在遊戲中自行截圖並替換 `image/` 資料夾內的對應範本圖片。

---

## 安裝步驟

### 1. 複製本專案
```bash
git clone https://github.com/Wzx0110/Party-Animal-Automatic-Fishing.git
cd Party-Animal-Automatic-Fishing
```

### 2. 安裝依賴套件
建議使用 Python 3.8 以上版本。在終端機中執行以下指令安裝所需套件：
```bash
pip install -r requirements.txt
```

*若無 `requirements.txt`，可手動安裝以下主要套件：*
```bash
pip install opencv-python numpy pyautogui pydirectinput keyboard
```

---

## 使用說明

1. **遊戲設定**：
   - 建議將遊戲設定為**視窗化**或**無邊框視窗模式**。
   - 請確保釣竿已配置在您的輪盤快捷鍵上。

2. **執行腳本**：
   - 以系統管理員權限執行終端機（因 `keyboard` 與 `pydirectinput` 在某些系統上需要高權限以模擬輸入）：
     ```bash
     python main.py
     ```
   - 執行後，腳本會提示您在 **5 秒內**切換回遊戲畫面。

3. **控制快捷鍵**：
   - `鍵盤 = 鍵`：暫停／恢復腳本。

---

## 授權條款

本專案採用 [MIT License](LICENSE) 授權。
