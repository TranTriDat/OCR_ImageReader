import os
import sys
import easyocr
from PIL import Image
import numpy as np
import re

def convert_with_easyocr(image_path: str):
    if not os.path.exists(image_path):
        print(f"\n[ERROR] Input image not found at '{image_path}'.")
        sys.exit(1)

    try:
        # --- Step 1 - Open and resize the image if it's too large ---
        img = Image.open(image_path)

        # Define a maximum dimension (width or height) for the image.
        # 2000px is a safe value that preserves quality while reducing memory usage.
        max_dimension = 2000
        width, height = img.size

        # If the image's width or height is larger than the max dimension, resize it.
        if width > max_dimension or height > max_dimension:
            img.thumbnail((max_dimension, max_dimension))

        # Convert the (potentially resized) PIL image object to a NumPy array,
        # which is the ideal format for easyocr.
        image_for_ocr = np.array(img)

        # --- Step 2: Initialize the EasyOCR Reader ---
        reader = easyocr.Reader(['vi', 'en'])

        # --- Step 3: Read Text from the In-Memory Image ---
        results = reader.readtext(image_for_ocr, paragraph=True)

        # --- Step 4: Combine the Results and Save to File ---
        extracted_text = "\n\n".join([result[1] for result in results])
        print('text: '+extracted_text)
        return extracted_text

    except Exception as e:
        print(f"\n[ERROR] An unexpected error occurred: {e}")
        print("\n--- Troubleshooting ---")
        print("If you still encounter a memory error, try reducing the 'max_dimension' value in the script.")
        print("Ensure you have installed all packages from requirements.txt")

def clean_department(dept_string):
    cleaned_dept = re.sub(r'^(FIS|BA|RA)\s*', '', dept_string, flags=re.IGNORECASE).strip()
    cleaned_dept = cleaned_dept.strip(' /')
    cleaned_dept = re.sub(r'\s*HCM$', '', cleaned_dept, flags=re.IGNORECASE).strip()
    
    if not cleaned_dept:
        return dept_string
    return cleaned_dept

def convert_to_unaccented(text):
    """
    Chuyển đổi chuỗi tiếng Việt có dấu thành không dấu.
    """
    patterns = {
        '[àáảãạăằắẳẵặâầấẩẫậ]': 'a',
        '[đ]': 'd',
        '[èéẻẽẹêềếểễệ]': 'e',
        '[ìíỉĩị]': 'i',
        '[òóỏõọôồốổỗộơờớởỡợ]': 'o',
        '[ùúủũụưừứửữự]': 'u',
        '[ỳýỷỹỵ]': 'y'
    }
    
    output = text.lower() # Chuyển sang chữ thường để xử lý
    for regex, replacement in patterns.items():
        output = re.sub(regex, replacement, output)
    
    # Capitalize lại tên (viết hoa chữ cái đầu mỗi từ)
    return ' '.join(word.capitalize() for word in output.split())

def extract_handover_info(text):
    """
    Trích xuất thông tin chi tiết từ văn bản bàn giao tài sản.
    
    Args:
        text (str): Một chuỗi đa dòng chứa nội dung của biên bản bàn giao.

    Returns:
        tuple: (dict, list)
            - dict: Một từ điển chứa các thông tin đã được trích xuất.
            - list: Một danh sách các thông báo debug.
              Trả về None nếu không tìm thấy các mẫu cần thiết.
    """
    # Khởi tạo
    extracted_data = {}
    debug_messages = []

    # --- 1. Trích xuất tên ---
    pattern_names = re.compile(
        r"1\.?\s*Bên bàn giao:\s*Ông[J/]?Bà:[\s\d]*(.*?)"     # 1. Bắt tên người giao (non-greedy)
        r"\s*(?=2\.?|Bộ phận:)"                              # 2. Neo kết thúc (nhìn về phía trước)
        r".*?"                                               # 3. Bỏ qua junk
        r"2\.?\s*Bên nhận bàn giao:\s*Ông[J/]?Bà:[\s\d]*(.*?)" # 4. Bắt tên người nhận (non-greedy)
        r"\s*(?=3\.?|Bộ phận:)",       
        re.IGNORECASE | re.DOTALL
    )

    match_names = pattern_names.search(text)
    
    if match_names:
        sender_name = match_names.group(1).strip()
        receiver_name = match_names.group(2).strip()
        extracted_data["bên_bàn_giao"] = {"họ_tên": sender_name}
        extracted_data["bên_nhận_bàn_giao"] = {"họ_tên": receiver_name}
    else:
        debug_messages.append("[Debug] Không tìm thấy mẫu tên (match_names).")
        extracted_data["bên_bàn_giao"] = {"họ_tên": ''}
        extracted_data["bên_nhận_bàn_giao"] = {"họ_tên": ''}

    # --- 2. Trích xuất bộ phận ---
    pattern_department = re.compile(r"Bộ phận:\s*([A-Z /]+)")

    matches_departments = pattern_department.findall(text)
    print(matches_departments)
    if len(matches_departments) >= 2:
        sender_dept_raw = matches_departments[0].strip() 
        receiver_dept_raw = matches_departments[1].strip() 
        
        if "bên_bàn_giao" in extracted_data:
            extracted_data["bên_bàn_giao"]["bộ_phận"] = clean_department(sender_dept_raw)
        if "bên_nhận_bàn_giao" in extracted_data:
            extracted_data["bên_nhận_bàn_giao"]["bộ_phận"] = clean_department(receiver_dept_raw)
    else:
        debug_messages.append(f"[Debug] Chỉ tìm thấy {len(matches_departments)} bộ phận, cần 2.")
        extracted_data["bên_bàn_giao"]["bộ_phận"] = ''
        extracted_data["bên_nhận_bàn_giao"]["bộ_phận"] = ''

    # --- 3. Trích xuất ngày ---
    pattern_date = re.compile(r"ngày\s+(\d{2})\s+tháng\s+(\d{2})\s+năm\s+(\d{4})", re.DOTALL)
    match_date = pattern_date.search(text)
    
    if match_date:
        day = match_date.group(1)
        month = match_date.group(2)
        year = match_date.group(3)
        extracted_data["ngày_bàn_giao"] = f"{year}{month}{day}"
    else:
        debug_messages.append("[Debug] Không tìm thấy mẫu ngày (match_date).")
        extracted_data["ngày_bàn_giao"] = ""


    # --- 4. Trích xuất chi tiết tài sản ---
    pattern_asset_detail = re.compile(
        r"Ghi chú"           # 1. Tìm tiêu đề cột "Ghi chú"
        r".*?"               # 2. Bỏ qua mọi thứ...
        r"\n\s*1\.?\s*\n+"   # 3. ...cho đến khi gặp dòng "1." (hoặc "1")
        r"\s*([^\n]+?)\s*\n",# 4. Lấy dòng văn bản tiếp theo (chi tiết tài sản)
        re.IGNORECASE | re.DOTALL
    )
    match_asset_detail = pattern_asset_detail.search(text)
    
    if match_asset_detail:
        asset_detail_raw = match_asset_detail.group(1).strip()
        asset_detail_clean = asset_detail_raw.replace("l", "")
        asset_detail_clean = asset_detail_clean.replace("/", "")
        extracted_data["chi_tiết_tài_sản"] = asset_detail_clean
    else:
        debug_messages.append("[Debug] Không tìm thấy mẫu tài sản (match_asset_detail).")
        extracted_data["chi_tiết_tài_sản"] = ''


    return extracted_data, debug_messages
