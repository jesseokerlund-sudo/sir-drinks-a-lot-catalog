"""Applies the app's own rules to a drink list: python3 check.py drinks.json [previous.json]

With a second file, also checks that the version went up and that no drink or ingredient disappeared.
"""
import json
import sys

ICONS = set("""mug pint stout can bottle seltzer wine-red wine-white wine-rose flute shot shot-amber rocks rocks-red
highball highball-cola highball-red tropical martini martini-red martini-coffee margarita copper""".split())
CATEGORIES = {"beer", "wine", "spirit", "cocktail", "seltzer"}
ALCOHOL_CALORIES = 29.5735 * 0.789 * 7 / 100  # per fluid ounce for each 1% ABV


def problems(data):
    found = []

    def need(ok, text):
        if not ok:
            found.append(text)

    def number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool)

    need(data.get("format") == 1, "format must be 1")
    need(isinstance(data.get("version"), int) and data["version"] > 0, "version must be a whole number above 0")
    need(isinstance(data.get("updated"), str), "updated must be a date")
    need(bool(data.get("drinks")), "there are no drinks")

    ingredients = {}
    for item in data.get("ingredients", []):
        name = item.get("id")
        need(name and item.get("name"), f"ingredient {name}: needs an id and a name")
        need(name not in ingredients, f"ingredient {name}: repeated")
        need(number(item.get("abv")) and 0 <= item["abv"] <= 80, f"ingredient {name}: abv must be 0 to 80")
        need(number(item.get("caloriesPerOunce")) and 0 <= item["caloriesPerOunce"] <= 260,
             f"ingredient {name}: caloriesPerOunce must be 0 to 260")
        ingredients[name] = item
    if found:
        return found

    seen = set()
    for drink in data["drinks"]:
        name = drink.get("id")
        need(name and drink.get("name"), f"{name}: needs an id and a name")
        need(name not in seen, f"{name}: repeated")
        need(not str(name).startswith("custom-"), f"{name}: ids can't start with custom-")
        need(drink.get("category") in CATEGORIES, f"{name}: unknown category {drink.get('category')}")
        need(drink.get("icon") in ICONS, f"{name}: unknown icon {drink.get('icon')}")
        seen.add(name)
        need("estimated" not in drink or isinstance(drink["estimated"], bool), f"{name}: estimated must be true or false")
        need("brewery" not in drink or (isinstance(drink["brewery"], str) and drink["brewery"].strip()),
             f"{name}: brewery must be text")
        if "recipe" in drink:
            parts = drink["recipe"]
            missing = [p.get("ingredientID") for p in parts if p.get("ingredientID") not in ingredients]
            if missing or not parts or not all(number(p.get("ounces")) and p["ounces"] > 0 for p in parts):
                found.append(f"{name}: bad recipe {missing or ''}")
                continue
            ounces = sum(p["ounces"] for p in parts)
            abv = sum(p["ounces"] * ingredients[p["ingredientID"]]["abv"] for p in parts) / ounces
            calories = sum(p["ounces"] * ingredients[p["ingredientID"]]["caloriesPerOunce"] for p in parts)
        else:
            ounces, abv, calories = (drink.get(k) for k in ("ounces", "abv", "calories"))
            if not all(map(number, (ounces, abv, calories))):
                found.append(f"{name}: needs ounces, abv and calories, or a recipe")
                continue
        need(0.3 <= ounces <= 40, f"{name}: {ounces} oz is out of range")
        need(0 <= abv <= 80, f"{name}: {abv}% is out of range")
        need(0 <= calories <= 1500, f"{name}: {calories} calories is out of range")
        need(calories >= ounces * abv * ALCOHOL_CALORIES * 0.9, f"{name}: fewer calories than its alcohol contains")
    return found


def main():
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    found = problems(data)
    if len(sys.argv) > 2:
        old = json.load(open(sys.argv[2], encoding="utf-8"))
        if data["version"] <= old["version"]:
            found.append(f"version must be above {old['version']}")
        for kind in ("drinks", "ingredients"):
            gone = {x["id"] for x in old[kind]} - {x["id"] for x in data[kind]}
            if gone:
                found.append(f"{kind} removed: {', '.join(sorted(gone))}")
    if found:
        sys.exit("\n".join(found))
    print(f"OK: version {data['version']}, {len(data['drinks'])} drinks, {len(data['ingredients'])} ingredients")


if __name__ == "__main__":
    main()
