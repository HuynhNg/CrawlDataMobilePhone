from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
import time

def get_link_fpt():
    chrome_options = Options()
    # chrome_options.add_argument("--headless")  # Tạm bỏ để kiểm tra
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    try:
        base_url = "https://fptshop.com.vn/dien-thoai"
        driver.get(base_url)

        print("Đang tải trang...")
        time.sleep(5)

        try:
            close_popup = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Đóng')]"))
            )
            close_popup.click()
            print("Đã đóng popup")
        except:
            pass

        # Kiểm tra sự tồn tại của nút "Xem thêm"
        try:
            view_more_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Xem thêm')]")
            print(f"Số nút 'Xem thêm' tìm thấy: {len(view_more_buttons)}")
            if view_more_buttons:
                for i, btn in enumerate(view_more_buttons):
                    print(f"Thuộc tính class của nút {i+1}: {btn.get_attribute('class')}")
        except Exception as e:
            print(f"Lỗi khi tìm nút 'Xem thêm': {e}")

        # Thử nhấn nút "Xem thêm"
        count = 0
        while True:
            try:
                view_more_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((
                        By.XPATH, "//button[contains(text(), 'Xem thêm') and contains(@class, 'px-4') and contains(@class, 'py-2')]"
                    ))
                )
                print("Nút hiển thị:", view_more_button.is_displayed())
                print("Nút khả dụng:", view_more_button.is_enabled())

                driver.execute_script("arguments[0].scrollIntoView(true);", view_more_button)
                time.sleep(1)

                actions = ActionChains(driver)
                actions.move_to_element(view_more_button).click().perform()
                count += 1
                print(f"Đã nhấn nút 'Xem thêm' lần {count}")
                time.sleep(3)

            except Exception as e:
                print(f"Không còn nút hoặc không thể nhấn: {e}")
                break

        # Cuộn trang nhiều lần để tải thêm dữ liệu
        last_height = driver.execute_script("return document.body.scrollHeight")
        for i in range(5):  # Cuộn tối đa 5 lần
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(5)  # Chờ lâu hơn để dữ liệu tải
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                print("Đã cuộn hết dữ liệu")
                break
            last_height = new_height
            print(f"Cuộn lần {i+1}, chiều cao mới: {new_height}")

        # Lấy danh sách sản phẩm
        product_container = driver.find_element(By.CLASS_NAME, "grow")
        list_phone = product_container.find_elements(By.CLASS_NAME, "ProductCard_brandCard__VQQT8")
        print(f"Tìm thấy {len(list_phone)} sản phẩm")

        for phone in list_phone:
            try:
                phone_link_container = phone.find_element(By.CLASS_NAME, "relative")
                phone_link = phone_link_container.find_element(By.TAG_NAME, "a").get_attribute("href")
                if phone_link.startswith("/"):
                    phone_link = "https://fptshop.com.vn" + phone_link
                print(phone_link)
            except Exception as e:
                print(f"Lỗi khi lấy link: {e}")

    finally:
        driver.quit()

get_link_fpt()