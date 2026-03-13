import os

# 設定 Result 資料夾的路徑
result_folder = "./faces"

for root, dirs, files in os.walk(result_folder):
    for file in files:
        if file.lower().endswith(".png") and "_" in file:
            # 取得底線後面的檔案名稱
            new_name = file.split('_', 1)[1].split('.png')[0] + '.jpg'
            src = os.path.join(root, file)
            dst = os.path.join(root, new_name)
            try:
                os.rename(src, dst)
                print(f"Renamed: {src} -> {dst}")
            except Exception as e:
                print(f"Error renaming {src}: {e}")
