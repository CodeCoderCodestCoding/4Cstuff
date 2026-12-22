import requests 

response = requests.post(
    "http://127.0.0.1:5000/feedback",
    json={
        "feedback": "dis very good game"
    }
)

print(response.status_code)
print(response.json())