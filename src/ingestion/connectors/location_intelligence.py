import re

INDIAN_CITIES = {
    "Bengaluru": ["bengaluru", "bangalore"],
    "Mumbai": ["mumbai", "bombay"],
    "Delhi": ["delhi", "new delhi"],
    "Gurugram": ["gurugram", "gurgaon"],
    "Noida": ["noida"],
    "Hyderabad": ["hyderabad", "secunderabad"],
    "Chennai": ["chennai", "madras"],
    "Pune": ["pune"],
    "Kolkata": ["kolkata", "calcutta"],
    "Ahmedabad": ["ahmedabad"],
    "Surat": ["surat"],
    "Rajkot": ["rajkot"],
    "Vadodara": ["vadodara", "baroda"],
    "Jaipur": ["jaipur"],
    "Kochi": ["kochi", "cochin"],
    "Thiruvananthapuram": ["thiruvananthapuram", "trivandrum"],
    "Coimbatore": ["coimbatore"],
    "Indore": ["indore"],
    "Chandigarh": ["chandigarh"],
    "Lucknow": ["lucknow"],
    "Bhubaneswar": ["bhubaneswar"],
    "Nagpur": ["nagpur"],
    "Mysuru": ["mysuru", "mysore"],
    "Visakhapatnam": ["visakhapatnam", "vizag"],
    "Navi Mumbai": ["navi mumbai"],
    "Vijayawada": ["vijayawada", "vijaywada"]
}

FOREIGN_LOCATIONS = [
    "usa", "united states", "uk", "united kingdom",
    "canada", "singapore", "germany", "australia",
    "dubai", "uae", "london", "new york",
    "san francisco", "seattle", "toronto",
    "japan", "china", "france", "pakistan",
    "netherlands", "ireland", "egypt", "johannesburg",
    "south africa", "vietnam"
]


def contains_term(text, term):
    return bool(re.search(
        r"(?<!\w)" + re.escape(term) + r"(?!\w)",
        text,
        re.IGNORECASE
    ))


def classify_location(job):
    country = str(job.get("country") or "").strip().lower()

    locations = [
        job.get("location") or "",
        *(job.get("all_locations") or [])
    ]

    text = " | ".join(
        location for location in locations
        if isinstance(location, str)
    ).lower()

    cities = []

    for city, aliases in INDIAN_CITIES.items():
        if any(contains_term(text, alias) for alias in aliases):
            cities.append(city)

    if "Navi Mumbai" in cities and "Mumbai" in cities:
        cities.remove("Mumbai")

    india_country = country in {"in", "ind", "india"}
    india_text = contains_term(text, "india")

    foreign_text = any(
        contains_term(text, term)
        for term in FOREIGN_LOCATIONS
    )

    foreign_country = bool(country) and not india_country

    india_evidence = india_country or india_text or bool(cities)
    foreign_evidence = foreign_country or foreign_text

    if india_evidence and foreign_evidence:
        status = "Review"
        reason = "Mixed or conflicting location evidence"

    elif india_evidence:
        status = "India"
        reason = "Country or Indian location match"

    elif foreign_evidence:
        status = "Outside India"
        reason = "Foreign location match"

    else:
        status = "Unknown"
        reason = "Insufficient location evidence"

    if cities:
        city = ", ".join(cities)
    elif status == "India" and (
        job.get("work_mode") == "Remote"
        or contains_term(text, "remote")
    ):
        city = "Remote (India)"
    else:
        city = "Unknown"

    return {
        "india_status": status,
        "normalized_city": city,
        "location_evidence": reason
    }

