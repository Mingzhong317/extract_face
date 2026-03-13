# How to run the code
You need to create **data.csv** by copying the ID from 排程.xlsx into it.
## Pre-requisites
- Install dependencies
    ```bash
    pip install -r requirements.txt
    ```

## Run the code
1. Run the code to generate edited faces
    ```bash
    python tool.py --pdf_path=<path_to_pdf> --info_path=<path_to_data.csv>
    ```
    - Example command
        ```bash
        python tool.py --pdf_path=./data/1.pdf --info_path=./data/data.csv
        ```
2. After finishing the job, run rename_png.py to fix the filename
    ```bash
    python rename_png.py
    ```