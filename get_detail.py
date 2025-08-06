import requests
from bs4 import BeautifulSoup
import unicodedata
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import time
import re
import json
import pandas as pd
import csv

def get_price(source):
    try:
        # Tìm div chứa giá
        price_location = source.find('div', class_="price-product")
        if not price_location:
            return None
        price_tag = price_location.find('p', class_="price")
        if not price_tag:
            return None
        price_text = price_tag.text.strip()
        
        # print(f"Giá trị gốc: {price_text}")
        
        # Chuẩn hóa chuỗi
        price_text = unicodedata.normalize('NFC', price_text)
        
        # Ký hiệu ₫ (Unicode U+20AB)
        dong_symbol = unicodedata.normalize('NFC', '₫')
        
        # Kiểm tra ký hiệu ₫
        if dong_symbol in price_text:
            # Loại bỏ ký hiệu ₫ và các dấu chấm (dấu phân cách hàng nghìn)
            price_cleaned = price_text.replace(dong_symbol, '').replace('.', '').strip()
            return float(price_cleaned)
        else:
            print(f"Không tìm thấy ký hiệu '₫' trong giá: {price_text}")
            return None
    except Exception as e:
        print(f"Lỗi khi xử lý giá: {e}")
        return None

def get_storage(url):
    try:
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Chạy không giao diện
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        # Khởi tạo trình duyệt
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
        driver.get(url)  # Mở URL của trang web

        # Đợi cho các storage-item xuất hiện
        storage_items = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, 'div.storage-item.attribute-item'))
        )

        if not storage_items:
            print("Không tìm thấy storage-item nào.")
            driver.quit()
            return None

        # Danh sách kết quả
        storage_prices = []

        # Chuẩn hóa ký hiệu ₫
        dong_symbol = unicodedata.normalize('NFC', '₫')

        # Nhấn vào từng storage và lấy giá
        for item in storage_items:
            storage_text = item.text.strip()  # Lấy tên storage (ví dụ: "4-128GB")

            # Nhấn vào storage item
            item.click()
            time.sleep(1)  # Đợi 1 giây để giá cập nhật (tùy thuộc vào trang web)

            # Lấy giá sau khi nhấn
            price_tag = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'p.price'))
            )
            price_text = price_tag.text.strip()
            # print(f"Giá sau khi nhấn vào {storage_text}: {price_text}")

            # Xử lý giá
            price = None
            if price_text and dong_symbol in price_text:
                price_cleaned = price_text.replace(dong_symbol, '').replace('.', '').strip()
                price = float(price_cleaned)
            storage_text = storage_text.split('-')
            if len(storage_text) == 1:
                if 'GB' in storage_text[0]:
                    rom = storage_text[0].replace('GB', '').strip()
                    ram = None
                elif 'TB' in storage_text[0]:
                    rom = int(storage_text[0].replace('TB', '').strip()) * 1024  
                    ram = None
                else:
                    ram = storage_text[0].strip()
                    rom = None
            else:
                ram = storage_text[0].strip()
                rom = storage_text[1].replace('GB', '').strip() if len(storage_text) > 1 else None
            storage_prices.append({
                'ram': ram,
                'rom': rom,
                'price': price
            })

        driver.quit()
        return storage_prices

    except Exception as e:
        print(f"Lỗi: {e}")
        driver.quit()
        return None

def get_brand(source):
    try:
        brand_tags = source.find_all('span', attrs={"itemprop": "name"})
        if brand_tags:

            brand_name = brand_tags[1].text.strip()
            return brand_name.split(' ')[0]  
        else:
            print("Không tìm thấy thương hiệu.")
            return None
    except Exception as e:
        print(f"Lỗi khi lấy thương hiệu: {e}")
        return None
    

def get_bettery(source):
    try:
        phone_info_div = source.find('div', class_="product-info-content")
        items = phone_info_div.find_all('tr')
        for item in items:
            td = item.find_all('td')
            if len(td) >= 2 and td[0].text.strip() == "Dung lượng pin:":
                content = td[1].text.strip()
                lines = content.split('\n')

                # Dòng đầu là dung lượng pin
                battery_capacity_line = lines[0].strip()
                battery_match = re.search(r'(\d+)\s*mAh', battery_capacity_line)
                battery_capacity = int(battery_match.group(1)) if battery_match else None

                # Tìm công suất sạc nhanh
                charging_power = None
                for line in lines:
                    charge_match = re.search(r'(\d+)\s*W', line)
                    if charge_match:
                        charging_power = int(charge_match.group(1))
                        break

                return battery_capacity, charging_power

        print("Không tìm thấy thông tin pin.")
        return None
    except Exception as e:
        print(f"Lỗi khi lấy dung lượng pin: {e}")
        return None
    
def get_cpu(source):
    try:
        phone_info_div = source.find('div', class_="product-info-content")
        items = phone_info_div.find_all('tr')
        for item in items:
            td = item.find_all('td')
            if len(td) >= 2 and td[0].text.strip() == "CPU:":
                content = td[1].text.strip()
                content = content.split('\n')[0].strip() 
                return content
        print("Không tìm thấy thông tin CPU.")
        return None
    except Exception as e:
        print(f"Lỗi khi lấy thông tin CPU: {e}")
        return None
    
def get_aspect(source):
    try:
        aspect = source.find('div', class_="aspect-list")
        if not aspect:
            return 0
        return 1
    except Exception as e:
        print(f"Lỗi khi lấy thông tin màu sắc: {e}")
        return 0

# def get_phone_details(url):
#     # Send GET request to the URL
#     response = requests.get(url)
#     soup = BeautifulSoup(response.content, 'html.parser')
#     print(get_storage(url))

# # # Example usage
# url = "https://mobilecity.vn/dien-thoai/xiaomi-redmi-note-13-gia-re.html"
# get_phone_details(url)

if __name__ == "__main__":
    # Đọc file JSON chứa danh sách link điện thoại
    with open('data/phone_links.json', 'r', encoding='utf-8') as f:
        phone_links = json.load(f)

    # Danh sách kết quả
    results = []
    count = 0
    # phone_links = phone_links[:100]  # Chỉ lấy 10 sản phẩm đầu tiên để kiểm tra
    for phone in phone_links:
        url = phone['link']
        name = phone['name']
        print(f"Đang xử lý:{count} {name} - {url}")
        count += 1
        try:
            # Gửi yêu cầu HTTP
            response = requests.get(url, timeout=10)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'html.parser')

            # Gọi các hàm phân tích HTML
            brand = get_brand(soup)
            price = get_price(soup)
            if price is None:
                continue  # Bỏ qua sản phẩm này nếu không có giá
            storage_info = get_storage(url)
            battery, charging = get_bettery(soup)
            cpu = get_cpu(soup)
            aspect = get_aspect(soup)

            # Lưu từng cấu hình lưu trữ (vì mỗi loại lưu trữ có thể giá khác nhau)
            if storage_info:
                for item in storage_info:
                    results.append({
                        'Name': name,
                        'Brand': brand,
                        'CPU': cpu,
                        'Battery(mAh)': battery,
                        'Changing(W)': charging,
                        'Ram': item['ram'],
                        'Rom': item['rom'],
                        'Aspect': aspect,
                        'Price': item['price']
                    })
            else:
                results.append({
                    'Name': name,
                    'Brand': brand,
                    'CPU': cpu,
                    'Battery(mAh)': battery,
                    'Changing(W)': charging,
                    'Ram': None,
                    'Rom': None,
                    'Aspect': aspect,
                    'Price': price
                })

        except Exception as e:
            print(f"Lỗi khi xử lý {url}: {e}")
            continue

    df = pd.DataFrame(results)

    output_file = 'data/phone_data.csv'
    df.to_csv(output_file, index=False, encoding='utf-8-sig')

    print(f"✅ Đã lưu dữ liệu vào: {output_file}")
