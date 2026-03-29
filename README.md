# PDF Face Extractor & Auto-Naming Tool

這是一個基於 Python 的自動化工具，旨在從 PDF 文件中高效地提取人臉、進行標準化裁切，並根據 CSV 名單自動命名。特別適用於處理大批量的學員名冊、員工證件照等任務。

## 🎯 專案目的
在處理包含多張人臉的 PDF 時，手動裁切與命名極其耗時且容易出錯。本專案結合了 **AI 自動偵測**與**互動式人工校正**，確保在各種複雜情況下（如偵測遺漏或順序錯誤）都能產出準確且命名稱職的頭像照片。

## 🚀 核心功能與運作機制
1. **高畫質轉換**：使用 `PyMuPDF` 將 PDF 頁面轉為高解析度影像，確保裁切出的頭像清晰。
2. **AI 自動偵測**：預設使用 OpenCV Haar Cascades 進行初步人臉定位。
3. **智慧排序演算法**：內建「行偵測」邏輯，依據座標自動對齊人臉順序（由左至右、由上而下），確保與 CSV 名單一一對應。
4. **照片數量不符時的修正機制**：
   - 當自動偵測的人臉數與 CSV 名單不符時，系統會自動啟動 **Manual Fix Mode (半自動修補工具)**。
   - 提供直覺的 GUI 介面，讓使用者透過滑鼠與鍵盤即時補點或刪除誤抓的框。

---

# How to run the code
You need to create **"data.csv"** containing the filenames for the images to be extracted. If the PDF contains 10 images, you should list 10 corresponding names in `data.csv`.

## Pre-requisites
- **Install dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## Run the code
1. **Run the code to generate edited faces**
    ```bash
    python tool.py --pdf_path=<path_to_pdf> --info_path=<path_to_data.csv>
    ```
    - **Example command**
        ```bash
        python tool.py --pdf_path=./data/1.pdf --info_path=./data/data.csv
        ```

2. **Manual Fix Mode Operations (if triggered)**
   若偵測數量不符，請在視窗中使用以下操作：
   - `滑鼠左鍵`: 新增人臉框
   - `滑鼠右鍵`: 刪除誤抓的框
   - `W / S`: 調整預覽框的 **高度**
   - `A / D`: 調整預覽框的 **寬度**
   - `C`: 確認並完成 (僅在數量與名單相符時允許存檔)
   <p align="center">
     <img src="./assets/example.png" width="200"/>
   </p>

3. **Optional: Fix filename**
   After finishing the job, run `rename_png.py` to fix the filename:
    ```bash
    python rename_png.py
    ```

## 技術棧 (Tech Stack)
- **Image Processing**: OpenCV, Pillow
- **PDF Processing**: PyMuPDF (fitz)
- **Data Handling**: NumPy, CSV