import requests
import time

URL = "https://api.tarkov.dev/graphql"

QUERY = """
{
  items {
    name
    avg24hPrice
  }
}
"""

# Preis- und Alias-Cache
PRICE_DATA = {}
ALIASES = {}

LAST_UPDATE = 0
UPDATE_INTERVAL = 600  # 10 Minuten


def update_prices():
    global PRICE_DATA, ALIASES, LAST_UPDATE

    try:
        response = requests.post(URL, json={"query": QUERY}, timeout=30)
        items = response.json()["data"]["items"]

        PRICE_DATA.clear()
        ALIASES.clear()

        for item in items:
            name = item["name"]
            price = item["avg24hPrice"]

            if not price:
                continue

            key = name.lower()
            PRICE_DATA[key] = price

            words = key.split()

            # Einzelne Wörter (min. 3 Buchstaben)
            for w in words:
                if len(w) >= 3:
                    ALIASES[w] = key

            # Wortkombinationen (2er)
            for i in range(len(words) - 1):
                combo = f"{words[i]} {words[i + 1]}"
                ALIASES[combo] = key

            # Vollständiger Name
            ALIASES[key] = key

        LAST_UPDATE = time.time()
        print(f"🔄 Preise aktualisiert ({len(PRICE_DATA)} Items, {len(ALIASES)} Aliase)")

    except Exception as e:
        print("⚠️ Preis-Update übersprungen:", e)


def search_items(query: str, limit: int = 5):
    query = query.lower().strip()
    results = []

    for alias, real_name in ALIASES.items():
        if query in alias and real_name not in results:
            results.append(real_name)

        if len(results) >= limit:
            break

    return results


def get_live_price(item_name: str):
    global LAST_UPDATE

    if time.time() - LAST_UPDATE > UPDATE_INTERVAL:
        update_prices()

    matches = search_items(item_name, limit=10)

    # ❌ Kein Treffer
    if not matches:
        return None

    # ❌ Mehrdeutig → kein Direktpreis
    if len(matches) > 1:
        return None

    # ✅ Genau ein Treffer
    return PRICE_DATA.get(matches[0])
