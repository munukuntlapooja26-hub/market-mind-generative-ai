import requests

API_KEY = "DTYFUOS9NRSJIPKH"

url = "https://www.alphavantage.co/query"

params = {
    "function": "GLOBAL_QUOTE",
    "symbol": "NVDA",
    "apikey": API_KEY
}

response = requests.get(url, params=params)

print("Status Code:", response.status_code)
print("Response:", response.json())