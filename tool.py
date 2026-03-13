import fitz
import cv2
import os
import csv
import argparse
import numpy as np
from PIL import Image

def process_pdf(pdf_path, image_path):
    doc = fitz.open(pdf_path)
    for page_num in range(len(doc)):
        page = doc[page_num]
        pix = page.get_pixmap(matrix=fitz.Matrix(3, 3)) 
        img_pil = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img_pil.save(image_path)
    doc.close()

def sort_faces(faces, row_threshold=100):
    if not faces: return []
    faces = sorted(faces, key=lambda box: box[1])
    rows = []
    current_row = []
    for face in faces:
        if not current_row:
            current_row.append(face)
        else:
            avg_y = np.mean([f[1] for f in current_row])
            if abs(face[1] - avg_y) <= row_threshold:
                current_row.append(face)
            else:
                rows.append(current_row)
                current_row = [face]
    if current_row: rows.append(current_row)
    
    sorted_faces = []
    for row in rows:
        row = sorted(row, key=lambda box: box[0])
        sorted_faces.extend(row)
    return sorted_faces

def manual_fix(image, current_faces, expected_count):
    """
    進階半自動修補工具：
    - [滑鼠左鍵]: 新增人臉框
    - [滑鼠右鍵]: 刪除現有的人臉框 (不論是自動還是手動的)
    - [w/s/a/d]: 調整預覽框的高度與寬度
    - [z]: 撤銷上一步
    - [c]: 確認並完成
    """
    h_orig, w_orig = image.shape[:2]
    
    # --- 縮放顯示邏輯 ---
    # 取得螢幕解析度參考值（假設一般螢幕為 1080p，設定顯示高度為 800）
    display_h = 800
    scale = display_h / h_orig if h_orig > display_h else 1.0
    display_w = int(w_orig * scale)
    
    fixed_faces = [list(f) for f in current_faces]
    curr_w, curr_h = (150, 150) # 預設大小
    if fixed_faces:
        curr_w = int(np.mean([f[2] for f in fixed_faces]))
        curr_h = int(np.mean([f[3] for f in fixed_faces]))

    mouse_pos = [0, 0]

    def click_event(event, x, y, flags, param):
        nonlocal mouse_pos, fixed_faces
        # 將顯示座標轉回原始圖座標
        real_x, real_y = int(x / scale), int(y / scale)
        mouse_pos[0], mouse_pos[1] = real_x, real_y

        if event == cv2.EVENT_LBUTTONDOWN:
            # 新增框
            new_f = [real_x - curr_w//2, real_y - curr_h//2, curr_w, curr_h]
            fixed_faces.append(new_f)
        elif event == cv2.EVENT_RBUTTONDOWN:
            # 刪除框：尋找距離點擊處最近的框並移除
            for i, (fx, fy, fw, fh) in enumerate(fixed_faces):
                if fx < real_x < fx + fw and fy < real_y < fy + fh:
                    fixed_faces.pop(i)
                    print(f"已刪除框 #{i+1}")
                    break

    cv2.namedWindow("Manual Fix Mode", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Manual Fix Mode", display_w, display_h)
    cv2.setMouseCallback("Manual Fix Mode", click_event)

    print("\n[進階操作說明]")
    print(f"● 圖片已自動縮放至 {int(scale*100)}% 顯示，不影響儲存畫質")
    print("● 【滑鼠左鍵】: 新增框 | 【滑鼠右鍵】: 刪除誤抓的框")
    print("● 【W / S】: 調整高 | 【A / D】: 調整寬")
    print("● 【C】: 確認 (需與名單人數相符)")

    while True:
        # 繪製畫面時使用副本
        temp_view = image.copy()
        
        for i, (x, y, w, h) in enumerate(fixed_faces):
            # 畫出所有框
            cv2.rectangle(temp_view, (int(x), int(y)), (int(x+w), int(y+h)), (0, 255, 0), 3)
            cv2.putText(temp_view, f"#{i+1}", (int(x), int(y-10)), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)

        # 畫出黃色預覽框 (下一個點擊會產生的樣子)
        px, py = mouse_pos[0] - curr_w//2, mouse_pos[1] - curr_h//2
        cv2.rectangle(temp_view, (px, py), (px + curr_w, py + curr_h), (0, 255, 255), 2)
        
        # 顯示狀態
        status = f"Faces: {len(fixed_faces)}/{expected_count} | Size: {curr_w}x{curr_h} | Press 'C' to Finish"
        cv2.putText(temp_view, status, (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)

        # 縮放後顯示
        show_img = cv2.resize(temp_view, (display_w, display_h))
        cv2.imshow("Manual Fix Mode", show_img)
        
        key = cv2.waitKey(10) & 0xFF
        if key == ord('w'): curr_h += 10
        elif key == ord('s'): curr_h = max(10, curr_h - 10)
        elif key == ord('d'): curr_w += 10
        elif key == ord('a'): curr_w = max(10, curr_w - 10)
        elif key == ord('c'):
            if len(fixed_faces) == expected_count: break
            else: print(f"數量不符: {len(fixed_faces)}/{expected_count}")

    cv2.destroyAllWindows()
    return fixed_faces

def generate_face(info_list, image_path, output_folder):
    image = cv2.imread(image_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    # 自動偵測
    detected_faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=15)
    faces = list(detected_faces)

    # Semi-Auto 檢查
    if len(faces) != len(info_list):
        faces = manual_fix(image, faces, len(info_list))

    # 排序 (確保補點後的順序正確)
    sorted_faces = sort_faces(faces)

    print(f"最終處理 {len(sorted_faces)} 張人臉")

    for i, (info, (x, y, w, h)) in enumerate(zip(info_list, sorted_faces)):
        padding_top = int(0.4 * h)
        padding_sides = int(0.2 * w)
        padding_bottom = int(0.2 * h)

        x1, y1 = max(x - padding_sides, 0), max(y - padding_top, 0)
        x2, y2 = min(x + w + padding_sides, image.shape[1]), min(y + h + padding_bottom, image.shape[0])

        face = image[y1:y2, x1:x2]
        face_filename = os.path.join(output_folder, f"{i+1}_{info}.png")
        cv2.imwrite(face_filename, face)
        print(f"已儲存 {i+1}: {face_filename}")

def get_info(info_path):
    info_list = []
    with open(info_path, newline='', encoding='utf-8') as file:
        reader = csv.reader(file)
        for row in reader:
            if row: info_list.append(row[0])
    return info_list

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf_path", type=str, required=True)
    parser.add_argument("--info_path", type=str, default="./data.csv")
    args = parser.parse_args()

    pdf_name = os.path.basename(args.pdf_path).split('.')[0]
    output_folder = f"./faces/{pdf_name}"
    image_path = os.path.join(output_folder, "temp_img.png")
    os.makedirs(output_folder, exist_ok=True)

    info_list = get_info(args.info_path)
    process_pdf(args.pdf_path, image_path)
    generate_face(info_list, image_path, output_folder)