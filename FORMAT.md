# Format of drinks.json

The app downloads `drinks.json` from the `main` branch about once a week. If anything in the file breaks a
rule below, the app ignores the whole file and keeps the list it has, so run the checker before publishing:

    python3 check.py drinks.json

| Field | Meaning |
|---|---|
| `format` | Always `1`. |
| `version` | Whole number. Raise it by one for every published change. The app ignores a file whose version isn't higher than the one it has. |
| `updated` | Date of the change, `YYYY-MM-DD`. Shown in the app's settings. |
| `ingredients` | What cocktails are made of: `id`, `name`, `abv` (percent, 0 to 80), `caloriesPerOunce` (0 to 260, per US fluid ounce). |
| `drinks` | The drinks, described below. |

Every drink has an `id`, a `name`, a `category` (`beer`, `wine`, `spirit`, `cocktail` or `seltzer`) and an `icon`.
It then has one of these:

- `ounces` (US fluid ounces in one serving, 0.3 to 40), `abv` (percent, 0 to 80) and `calories` (per serving, 0 to 1500)
- `recipe`, a list of `ingredientID` and `ounces`. The app works out the size, strength and calories, which must
  land in the same ranges.

A drink can also have:

| Field | Meaning |
|---|---|
| `estimated` | `true` when `calories` was worked out from size and strength. Leave it out when the figure is published. |
| `brewery` | The brewery's name as people look for it, such as `Summit`, spelled the same on all its beers. The app groups beers by it. |

Calories can't be less than 90% of what the alcohol alone contains, which is about 1.63 per fluid ounce for each 1% ABV.

**Ids are permanent.** Favorites and past entries point at them, so never rename or reuse one. They can't start with
`custom-`. An update can add or correct a drink but can't remove one, because the app lays the file over its built-in list.
Correcting a drink never changes drinks people have already logged.

Icons: `mug`, `pint`, `stout`, `can`, `bottle`, `seltzer`, `wine-red`, `wine-white`, `wine-rose`, `flute`, `shot`,
`shot-amber`, `rocks`, `rocks-red`, `highball`, `highball-cola`, `highball-red`, `tropical`, `martini`, `martini-red`,
`martini-coffee`, `margarita`, `copper`.
