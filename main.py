from ocr_helper import *
from yolo_helper import *
import shutil
import argparse
import os

MODEL_PATH = "best.pt"
def handle_image(IMAGE_PATH: str, MODEL_PATH: str):
    check_signature = 'daky' if count_signature(IMAGE_PATH, MODEL_PATH) == 3 else 'chuaky'
    input_filename = convert_with_easyocr(IMAGE_PATH)
    info, error_message = extract_handover_info(input_filename)
    staff_name = ''
    staff_dept = ''
    side = ''
    if error_message:
       print(f"Error processing image {IMAGE_PATH}: {error_message}")
    
    # print(info)
    if info['bên_nhận_bàn_giao']['họ_tên'] == 'Nguyễn Xuân Định':
      side= "về"
      staff_name = info['bên_bàn_giao']['họ_tên']
      staff_dept = info['bên_bàn_giao']['bộ_phận']

    elif info['bên_bàn_giao']['họ_tên'] == 'Nguyễn Xuân Định':
      side= "đi"
      staff_name = info['bên_nhận_bàn_giao']['họ_tên']
      staff_dept = info['bên_nhận_bàn_giao']['bộ_phận']

    new_name = f"HCM {info['ngày_bàn_giao']} {info['chi_tiết_tài_sản']} - {staff_name} - {staff_dept} - {side} - {check_signature}.jpg"    

    return new_name, check_signature


def main():
    # Check and create output directories if they don't exist
    OUTPUT_daky = 'DAKY'
    OUTPUT_chuaky = 'CHUAKY'

    if not os.path.exists(OUTPUT_daky):
        os.makedirs(OUTPUT_daky)
        print(f"Directory '{OUTPUT_daky}' created.")
    else:
        print(f"Directory '{OUTPUT_daky}' already exists.")

    if not os.path.exists(OUTPUT_chuaky):
        os.makedirs(OUTPUT_chuaky)
        print(f"Directory '{OUTPUT_chuaky}' created.")
    else:
        print(f"Directory '{OUTPUT_chuaky}' already exists.")

    parser = argparse.ArgumentParser(description="Process images and classify them into DAKY/CHUAKY folders.")
    parser.add_argument('--raw_image', required=True, help='Path to folder containing raw images.')
    args = parser.parse_args()

    # raw_images = 'raw_images'
    raw_images = args.raw_images

    for image in os.listdir(raw_images):
        image_path = os.path.join(raw_images, image)
        new_name, check_signature = handle_image(image_path, MODEL_PATH)

        print(f"Processing image: {image_path} | Result: {check_signature} | New name: {new_name}")
        if check_signature == 'daky':
            daky_img = os.path.join(OUTPUT_daky, new_name)
            print(daky_img)
            shutil.copy2(image_path, daky_img)
        elif check_signature == 'chuaky':
            shutil.copy2(image_path,  os.path.join(OUTPUT_chuaky, new_name))

    print("Processing completed.")

if __name__ == "__main__":
    main()

# image_path = 'HCM 20220809_error.jpg'
# new_name, check_signature = handle_image(image_path, MODEL_PATH)
# print(f"Processing image: {image_path} | Result: {check_signature} | New name: {new_name}")

# staff_name = ''
# staff_dept = ''
# side = ''
# print(info)
# if info['bên_nhận_bàn_giao']['họ_tên'] == 'Nguyễn Xuân Định':
#   side= "về"
#   staff_name = info['bên_bàn_giao']['họ_tên']
#   staff_dept = info['bên_bàn_giao']['bộ_phận']

# elif info['bên_bàn_giao']['họ_tên'] == 'Nguyễn Xuân Định':
#   side= "đi"
#   staff_name = info['bên_nhận_bàn_giao']['họ_tên']
#   staff_dept = info['bên_nhận_bàn_giao']['bộ_phận']

# print("Tên nhân viên: ", staff_name)
# new_name = f"HCM {info['ngày_bàn_giao']} {info['chi_tiết_tài_sản']} - {staff_name} - {staff_dept} - {side} - {check_signature}.jpg"    
# print(new_name)