import requests
import json

url = "http://localhost:8000/translate"
image_path = r"C:\Users\Aarya\.gemini\antigravity\brain\5afea37b-f169-4c16-b08a-e6270b9fc2a6\test_modi_image_1774509175362.png"

try:
    with open(image_path, "rb") as f:
        files = {"file": ("test_modi_image.png", f, "image/png")}
        response = requests.post(url, files=files)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
except Exception as e:
    print(f"Error: {e}")
