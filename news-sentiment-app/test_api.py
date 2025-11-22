import requests

API_KEY = "459984d436cc4c5db93aecda814a11f4"

url = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={API_KEY}"
response = requests.get(url).json()

print("Status:", response.get("status"))
print("Total Results:", response.get("totalResults"))
