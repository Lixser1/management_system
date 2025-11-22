import qrcode
import os
import requests
import json

API_URL = "http://127.0.0.1:8000/"
QR_OUTPUT_DIR = "../data/qr"

def main():
    os.makedirs(QR_OUTPUT_DIR, exist_ok=True)
    
    response = requests.get(API_URL)
    response.raise_for_status()
    products = response.json()
    qr = qrcode.QRCode(
            version=None, 
            error_correction=qrcode.constants.ERROR_CORRECT_H, 
            box_size=10,
            border=4,
        )
    
    
    for product_id, product_data in products.items():
        qr_data = json.dumps({
            "id": product_id,
            "name": product_data["name"],
            "quantity": product_data["quantity"],
            "unit": product_data["unit"],
            "category": product_data["category"],
            "location": product_data["location"],
            "expiration_date": product_data["expiration_date"]
        }, ensure_ascii=False)
        qr.add_data(qr_data)
        qr.make(fit=True)
        safe_name = product_data["name"].replace(" ", "_").replace("/", "-")
        filename = f"qr_{product_id}_{safe_name}.png"
        filepath = os.path.join(QR_OUTPUT_DIR, filename)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(filepath)
        file_size = os.path.getsize(filepath)
        print(f"✓ [{product_id}] {product_data['name']} -> {filename} ({file_size} байт)")



if __name__ == "__main__":
    main()