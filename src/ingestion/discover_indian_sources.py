import requests

companies = {
    "Razorpay": "razorpay",
    "PhonePe": "phonepe",
    "Groww": "groww",
    "CRED": "cred",
    "Meesho": "meesho",
    "Swiggy": "swiggy",
    "Zepto": "zepto",
    "Freshworks": "freshworks",
    "Postman": "postman",
    "BrowserStack": "browserstack",
    "Chargebee": "chargebee",
    "InMobi": "inmobi",
    "CoinSwitch": "coinswitch",
    "Dream11": "dream11",
    "Whatfix": "whatfix"
}

print("HIRLY - Indian Job Source Discovery")
print("=" * 65)

for company, token in companies.items():
    url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs"

    try:
        response = requests.get(url, timeout=15)

        if response.status_code == 200:
            jobs = response.json().get("jobs", [])
            print(f"[FOUND] {company}: {len(jobs)} jobs")
        else:
            print(f"[UNAVAILABLE] {company}: HTTP {response.status_code}")

    except requests.RequestException as error:
        print(f"[ERROR] {company}: {error}")

print("=" * 65)
print("Source discovery completed.")
