from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
import json

def get_link():
    # Cấu hình Chrome Options
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Chạy không giao diện
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    # Khởi tạo driver với ChromeDriverManager
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    # URL của trang
    base_url = "https://mobilecity.vn/dien-thoai"
    driver.get(base_url)

    # Chờ trang tải ban đầu
    time.sleep(5)

    # Nhấn nút "Xem thêm điện thoại"
    for i in range(100):
        try:
            # Tìm nút "Xem thêm điện thoại" bằng id
            view_more_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "product_view_more"))
            )
            view_more_button.click()
            print(f"Đã nhấn nút 'Xem thêm điện thoại' lần {i+1}")
            time.sleep(3)  # Chờ dữ liệu mới tải xong
        except Exception as e:
            print(f"Không thể nhấn nút 'Xem thêm điện thoại' lần {i+1}: {e}")
            break

    # Lấy tất cả sản phẩm sau khi đã tải thêm
    products = driver.find_elements(By.CLASS_NAME, "product-list-item")

    # Kiểm tra số lượng sản phẩm tìm được
    print(f"Tổng số sản phẩm tìm thấy: {len(products)}")

    # Duyệt qua từng sản phẩm và trích xuất tên và link sản phẩm
    phone_links = []
    for idx, product in enumerate(products, 1):
        try:
            # Lấy link sản phẩm từ thẻ <a> trong "mask"
            image_div = product.find_element(By.CLASS_NAME, "product-item-image")
            mask_div = image_div.find_element(By.CLASS_NAME, "mask") if image_div else None
            product_link_tag = mask_div.find_element(By.TAG_NAME, "a") if mask_div else None
            product_link = product_link_tag.get_attribute("href") if product_link_tag else "Không tìm thấy link sản phẩm"
            # Chuyển link tương đối thành link tuyệt đối
            if product_link.startswith("/"):
                product_link = "https://mobilecity.vn" + product_link

            # Lấy tên sản phẩm từ thẻ <p class="name"> trong "product-item-info"
            info_div = product.find_element(By.CLASS_NAME, "product-item-info")
            name_tag = info_div.find_element(By.CLASS_NAME, "name") if info_div else None
            product_name = name_tag.text if name_tag else "Không tìm thấy tên sản phẩm"

            print(f"Sản phẩm {idx}:")
            print(f"Tên sản phẩm: {product_name}")
            print(f"Link sản phẩm: {product_link}")
            print("-" * 50)

            # Thêm vào danh sách phone_links
            phone_links.append({
                'link': product_link,
                'name': product_name,
            })
        except Exception as e:
            print(f"Lỗi khi xử lý sản phẩm {idx}: {e}")



    # Đóng driver
    driver.quit()
    return phone_links

def save_phone_links(phone_links, data_dir='data'):
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    with open(os.path.join(data_dir, 'phone_links.json'), 'w', encoding='utf-8') as f:
        json.dump(phone_links, f, ensure_ascii=False, indent=4)


    # print(f"Đã lưu danh sách links vào file {os.path.join(data_dir, 'phone_links.json')}")

phone_links = get_link()
save_phone_links(phone_links)