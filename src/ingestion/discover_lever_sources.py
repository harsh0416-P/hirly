import requests

companies = {
    "Razorpay": "razorpay",
    "PhonePe": "phonepe",
    "CRED": "cred",
    "Meesho": "meesho",
    "Swiggy": "swiggy",
    "Zepto": "zepto",
    "Freshworks": "freshworks",
    "Postman": "postman",
    "BrowserStack": "browserstack",
    "Chargebee": "chargebee",
    "CoinSwitch": "coinswitch",
    "Dream11": "dream11",
    "Whatfix": "whatfix",
    "CoinDCX": "coindcx",
    "Navi": "navi",
    "Juspay": "juspay"
}

print("HIRLY - Lever Source Discovery")
print("=" * 65)

for company, token in companies.items():
    url = f"https://api.lever.co/v0/postings/{token}"

    try:
        response = requests.get(
            url,
            params={"mode": "json"},
            timeout=15
        )

        if response.status_code == 200:
            jobs = response.json()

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
