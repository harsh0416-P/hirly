import requests

companies = {
    "Razorpay": "razorpay",
    "PhonePe": "phonepe",
    "Swiggy": "swiggy",
    "Zepto": "zepto",
    "Postman": "postman",
    "BrowserStack": "browserstack",
    "Chargebee": "chargebee",
    "CoinDCX": "coindcx",
    "Whatfix": "whatfix",
    "Juspay": "juspay",
    "Sarvam AI": "sarvam",
    "Composio": "composio",
    "Emergent": "emergent",
    "Atlan": "atlan",
    "Sprinto": "sprinto",
    "Deel": "deel",
    "Remote": "remote",
    "Rippling": "rippling"
}

print("HIRLY - Ashby Source Discovery")
print("=" * 65)

for company, token in companies.items():
    url = f"https://api.ashbyhq.com/posting-api/job-board/{token}"

    try:
        response = requests.get(url, timeout=15)

        if response.status_code == 200:
            data = response.json()
            jobs = data.get("jobs")

            if isinstance(jobs, list):
                print(f"[FOUND] {company}: {len(jobs)} jobs")
            else:
                print(f"[INVALID] {company}: Unexpected response")
        else:
            print(f"[UNAVAILABLE] {company}: HTTP {response.status_code}")

    except (requests.RequestException, ValueError) as error:
        print(f"[ERROR] {company}: {error}")

print("=" * 65)
print("Source discovery completed.")
