from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class User(BaseModel):
    username: str
    password: str
    role: str 

class UserLogin(BaseModel):
    username: str
    password: str

class Product(BaseModel):
    name: str
    quantity: int
    unit: str
    expiration_date: str
    min_stock: int
    category: str
    location: str

# ДАННЫЕ В ПАМЯТИ
users_db = {}
products = {
    0: {"name": "g", "quantity": 10, "unit": "шт", "expiration_date": "2024-12-31", "min_stock": 5, "category": "Овощи", "location": "Холодильник"},
    1: {"name": "f", "quantity": 10, "unit": "шт", "expiration_date": "2024-12-31", "min_stock": 5, "category": "Овощи", "location": "Холодильник"},
    2: {"name": "h", "quantity": 10, "unit": "шт", "expiration_date": "2024-12-31", "min_stock": 5, "category": "Овощи", "location": "Холодильник"},
    3: {"name": "s", "quantity": 10, "unit": "шт", "expiration_date": "2024-12-31", "min_stock": 5, "category": "Овощи", "location": "Холодильник"}
}

# АУТЕНТИФИКАЦИЯ
@app.post("/register")
def register(user: User):
    if user.username in users_db:
        raise HTTPException(status_code=400, detail="Пользователь уже существует")
    
    if user.role not in ["admin", "user"]:
        raise HTTPException(status_code=400, detail="Роль должна быть 'admin' или 'user'")
    
    users_db[user.username] = {
        "password": user.password,
        "role": user.role
    }
    return {"message": "Пользователь успешно зарегистрирован", "username": user.username, "role": user.role}

@app.post("/login")
def login(user: UserLogin):
    if user.username not in users_db:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")
    
    stored_user = users_db[user.username]
    if stored_user["password"] != user.password:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")
    
    return {
        "message": "Успешный вход",
        "username": user.username,
        "role": stored_user["role"],
        "token": f"token_{user.username}"  
    }

# ПРОДУКТЫ
@app.get("/")
def get_all_products():
    return products

@app.post("/product")
def create_product(product: Product):
    new_id = max(products.keys()) + 1 if products else 0
    new_product = {
        "name": product.name,
        "quantity": product.quantity,
        "unit": product.unit,
        "expiration_date": product.expiration_date,
        "min_stock": product.min_stock,
        "category": product.category,
        "location": product.location
    }
    products[new_id] = new_product
    return new_product

@app.delete("/product/{product_id}")
def delete_product(product_id: int):
    if product_id in products:
        del products[product_id]
        return {"message": "Product deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="Product not found")

@app.put("/product/{product_id}")
def update_product(product_id: int, product: Product):
    if product_id in products:
        updated_product = {
            "name": product.name,
            "quantity": product.quantity,
            "unit": product.unit,
            "expiration_date": product.expiration_date,
            "min_stock": product.min_stock,
            "category": product.category,
            "location": product.location
        }
        products[product_id] = updated_product
        return updated_product
    else:
        raise HTTPException(status_code=404, detail="Product not found")