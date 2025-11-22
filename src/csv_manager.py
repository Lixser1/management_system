import requests
import pandas as pd

def csv_manager():
    URL = "http://127.0.0.1:8000"
    response = requests.get(URL)
    response.raise_for_status()
    data = response.json()
    df = pd.DataFrame.from_dict(data, orient='index')
    df = df.reset_index(names='id') 

    df.to_csv('../data/products_utf8.csv', index=False, encoding='utf-8')
    df2 = pd.read_csv('../data/products_utf8.csv')

if __name__ == "__main__":
    csv_manager()