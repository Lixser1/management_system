import streamlit as st
import requests
import os
import json
from datetime import datetime, date

API_BASE_URL = "http://127.0.0.1:8000"

# ИНИЦИАЛИЗАЦИЯ SESSION STATE
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = None
if "role" not in st.session_state:
    st.session_state.role = None
if "token" not in st.session_state:
    st.session_state.token = None
if "needs_rerun" not in st.session_state:
    st.session_state.needs_rerun = False

# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
def save_to_json(data, filename="../data/history.json"):
    """Сохранить данные в JSON"""
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            try:
                existing_data = json.load(f)
            except json.JSONDecodeError:
                existing_data = []
    else:
        existing_data = []
    new_id = max([item.get("id", 0) for item in existing_data], default=0) + 1
    new_item = {"id": new_id, "data": data}
    existing_data.append(new_item)
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=4)

def logout():
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.role = None
    st.session_state.token = None

# ЭКРАН РЕГИСТРАЦИИ И ВХОДА
def auth_screen():
    st.title("Система управления складом")
    
    tab1, tab2 = st.tabs(["Вход", "Регистрация"])
    
    with tab1:
        st.subheader("Вход в систему")
        with st.form("login_form"):
            username = st.text_input("Имя пользователя", key="login_username")
            password = st.text_input("Пароль", type="password", key="login_password")
            submitted = st.form_submit_button("Войти")
            
            if submitted:
                if not username or not password:
                    st.error("Заполните все поля")
                else:
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/login",
                            json={"username": username, "password": password},
                            timeout=10
                        )
                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.authenticated = True
                            st.session_state.username = data["username"]
                            st.session_state.role = data["role"]
                            st.session_state.token = data["token"]
                            st.success("Успешный вход!")
                            st.rerun()
                        else:
                            st.error("Неверные учетные данные")
                    except Exception as e:
                        st.error(f"Ошибка подключения: {str(e)}")
    
    with tab2:
        st.subheader("Регистрация")
        with st.form("register_form"):
            username = st.text_input("Имя пользователя", key="reg_username")
            password = st.text_input("Пароль", type="password", key="reg_password")
            confirm_password = st.text_input("Повторите пароль", type="password", key="reg_confirm")
            role = st.radio("Роль", ["user", "admin"], key="reg_role")
            submitted = st.form_submit_button("Зарегистрироваться")
            
            if submitted:
                if not username or not password or not confirm_password:
                    st.error("Заполните все поля")
                elif password != confirm_password:
                    st.error("Пароли не совпадают")
                elif len(password) < 3:
                    st.error("Пароль должен быть не менее 3 символов")
                else:
                    try:
                        response = requests.post(
                            f"{API_BASE_URL}/register",
                            json={"username": username, "password": password, "role": role},
                            timeout=10
                        )
                        if response.status_code == 200:
                            st.success("Регистрация успешна! Теперь войдите в систему")
                        else:
                            error_data = response.json()
                            st.error(f"Ошибка: {error_data.get('detail', 'Неизвестная ошибка')}")
                    except Exception as e:
                        st.error(f"Ошибка подключения: {str(e)}")

# ИНТЕРФЕЙС АДМИНА
def admin_interface():
    col1, col2 = st.columns([5, 1])
    with col1:
        st.title("Админ Панель")
    with col2:
        if st.button("Выход"):
            logout()
            st.rerun()
    
    st.write(f"Пользователь: {st.session_state.username}")
    st.divider()
    
    # ФОРМА ДОБАВЛЕНИЯ ТОВАРА
    st.subheader("Добавить товар")
    with st.form("product_form"):
        name = st.text_input("Название товара")
        quantity = st.number_input("Количество", min_value=0, value=0)
        unit = st.text_input("Единица измерения", value="шт")
        expiration_date = st.date_input("Дата истечения")
        min_stock = st.number_input("Минимальный запас", min_value=0, value=5)
        category = st.text_input("Категория")
        location = st.text_input("Местоположение")
        submitted = st.form_submit_button("Добавить")
    
    if submitted:
        item = {
            "name": name,
            "quantity": int(quantity),
            "unit": unit,
            "expiration_date": expiration_date.isoformat(),
            "min_stock": int(min_stock),
            "category": category,
            "location": location
        }
        try:
            response = requests.post(f"{API_BASE_URL}/product", json=item, timeout=10)
            save_to_json(item)
            if response.status_code == 200:
                st.success("Продукт успешно добавлен!")
                st.session_state.needs_rerun = True
            else:
                st.error(f"Ошибка: {response.status_code}")
                st.write(response.text)
        except Exception as e:
            st.error(f"Ошибка: {str(e)}")
    
    st.divider()
    st.subheader("Список продуктов")
    
    toolbar_col1, toolbar_col2 = st.columns([1, 5])
    with toolbar_col1:
        if st.button("Обновить список"):
            st.session_state.needs_rerun = True
    with toolbar_col2:
        st.write("Нажмите 'Обновить список' для перезагрузки данных")
    
    # СПИСОК ТОВАРОВ
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=10)
        if response.status_code == 200:
            products_dict = response.json()
            today = date.today()
            
            if products_dict and isinstance(products_dict, dict):
                for k, p in products_dict.items():
                    try:
                        product_id = int(k)
                    except Exception:
                        product_id = k
                    
                    date_expiration = datetime.strptime(p["expiration_date"], "%Y-%m-%d").date()
                    
                    with st.container():
                        col1, col2, col3 = st.columns([3, 1, 1])
                        with col1:
                            st.write(f"**{p['name']}** - {p['quantity']} {p['unit']}")
                            st.caption(f"Категория: {p['category']} | Локация: {p['location']}")
                        with col2:
                            st.write(f"Срок: {date_expiration}")
                        with col3:
                            if st.button("Изменить", key=f"edit_btn_{product_id}"):
                                st.session_state[f"edit_{product_id}"] = True
                                st.session_state.needs_rerun = True
                            if st.button("Удалить", key=f"del_btn_{product_id}"):
                                try:
                                    del_resp = requests.delete(f"{API_BASE_URL}/product/{product_id}", timeout=10)
                                    if del_resp.status_code == 200:
                                        st.success("Продукт удалён")
                                    else:
                                        st.error(f"Ошибка удаления: {del_resp.status_code}")
                                        st.write(del_resp.text)
                                except Exception as e:
                                    st.error(f"Ошибка: {str(e)}")
                                st.session_state.needs_rerun = True
                        
                        if date_expiration < today:
                            days_expired = (today - date_expiration).days
                            st.error(f"ПРОСРОЧЕН! Срок истек {days_expired} дней назад")
                        if p["quantity"] < p["min_stock"]:
                            st.error(f"КРИТИЧНО! Осталось {p['quantity']} {p['unit']} (минимум: {p['min_stock']})")
                        
                        if st.session_state.get(f"edit_{product_id}", False):
                            with st.form(f"edit_form_{product_id}"):
                                name_e = st.text_input("Название товара", value=p.get("name", ""), key=f"name_{product_id}")
                                quantity_e = st.number_input("Количество", min_value=0, value=int(p.get("quantity", 0)), key=f"qty_{product_id}")
                                unit_e = st.text_input("Единица измерения", value=p.get("unit", "шт"), key=f"unit_{product_id}")
                                try:
                                    exp_default = datetime.strptime(p.get("expiration_date", "1970-01-01"), "%Y-%m-%d").date()
                                except Exception:
                                    exp_default = today
                                expiration_e = st.date_input("Дата истечения", value=exp_default, key=f"exp_{product_id}")
                                min_stock_e = st.number_input("Минимальный запас", min_value=0, value=int(p.get("min_stock", 0)), key=f"min_{product_id}")
                                category_e = st.text_input("Категория", value=p.get("category", ""), key=f"cat_{product_id}")
                                location_e = st.text_input("Местоположение", value=p.get("location", ""), key=f"loc_{product_id}")
                                save_edit = st.form_submit_button("Сохранить")
                                cancel = st.form_submit_button("Отмена")
                                
                                if save_edit:
                                    updated = {
                                        "name": name_e,
                                        "quantity": int(quantity_e),
                                        "unit": unit_e,
                                        "expiration_date": expiration_e.isoformat(),
                                        "min_stock": int(min_stock_e),
                                        "category": category_e,
                                        "location": location_e
                                    }
                                    try:
                                        put_resp = requests.put(f"{API_BASE_URL}/product/{product_id}", json=updated, timeout=10)
                                        if put_resp.status_code == 200:
                                            st.success("Продукт обновлён")
                                            st.session_state[f"edit_{product_id}"] = False
                                        else:
                                            st.error(f"Ошибка обновления: {put_resp.status_code}")
                                            st.write(put_resp.text)
                                    except Exception as e:
                                        st.error(f"Ошибка: {str(e)}")
                                    st.session_state.needs_rerun = True
                                if cancel:
                                    st.session_state[f"edit_{product_id}"] = False
                                    st.session_state.needs_rerun = True
                        
                        st.divider()
            else:
                st.info("Список продуктов пуст")
        else:
            st.error(f"Ошибка загрузки: {response.status_code}")
            st.write("Ответ сервера:", response.text)
    except Exception as e:
        st.error(f"Ошибка: {str(e)}")
    
    if st.session_state.get("needs_rerun"):
        st.session_state.needs_rerun = False
        st.rerun()

# ИНТЕРФЕЙС ПОЛЬЗОВАТЕЛЯ
def user_interface():
    col1, col2 = st.columns([5, 1])
    with col1:
        st.title("Список продуктов")
    with col2:
        if st.button("Выход"):
            logout()
            st.rerun()
    
    st.write(f"Пользователь: {st.session_state.username}")
    st.divider()
    
    if st.button("Обновить"):
        st.rerun()
    
    # ТАБЛИЦА ТОВАРОВ
    try:
        response = requests.get(f"{API_BASE_URL}/", timeout=10)
        if response.status_code == 200:
            products_dict = response.json()
            today = date.today()
            
            if products_dict and isinstance(products_dict, dict):
                products_list = []
                for k, p in products_dict.items():
                    date_expiration = datetime.strptime(p["expiration_date"], "%Y-%m-%d").date()
                    status = "Норма"
                    if date_expiration < today:
                        status = "Просрочен"
                    elif p["quantity"] < p["min_stock"]:
                        status = "Низкий запас"
                    
                    products_list.append({
                        "Название": p["name"],
                        "Количество": f"{p['quantity']} {p['unit']}",
                        "Категория": p["category"],
                        "Локация": p["location"],
                        "Срок": date_expiration.strftime("%Y-%m-%d"),
                        "Статус": status
                    })
                
                if products_list:
                    st.dataframe(products_list, use_container_width=True)
                else:
                    st.info("Товары не найдены")
            else:
                st.info("Товары не найдены")
        else:
            st.error(f"Ошибка загрузки: {response.status_code}")
    except Exception as e:
        st.error(f"Ошибка подключения: {str(e)}")

# ГЛАВНЫЙ ЭКРАН
def main():
    if not st.session_state.authenticated:
        auth_screen()
    else:
        if st.session_state.role == "admin":
            admin_interface()
        else:
            user_interface()

if __name__ == "__main__":
    main()