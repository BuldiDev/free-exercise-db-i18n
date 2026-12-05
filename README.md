# free-exercise-db-i18n

A fork of [yuhonas/free-exercise-db](https://github.com/yuhonas/free-exercise-db) that adds translations and small web-ready images. The original data (876 exercises, English) is untouched. Translations live next to it, so upstream changes are easy to pull in.

Italian is done. Other languages are welcome, see below.

## What's here

- `exercises/` – upstream exercise files and original JPG images, unchanged
- `i18n/<lang>/` – one translation pack per language
- `dist/exercises.json` – the upstream English file
- `dist/exercises.<lang>.json` – exercises merged with a translation, built by script
- `dist/images/<width>/<id>/<n>.webp` – thumbnails at 120, 240 and 480 px wide, plus `manifest.json` with file sizes
- `scripts/` – build, check and thumbnail tools (Python 3, Pillow for images)

## Using it in an app

Everything in `dist/` is published as a static site, so you can fetch it from any web or mobile app:

```
https://buldidev.github.io/free-exercise-db-i18n/exercises.it.json
https://buldidev.github.io/free-exercise-db-i18n/images/240/3_4_Sit-Up/0.webp
```

GitHub Pages sends permissive CORS headers, so a plain `fetch` works from the browser too.

```js
const base = "https://buldidev.github.io/free-exercise-db-i18n";
const list = await (await fetch(`${base}/exercises.it.json`)).json();

const ex = list[0];
console.log(ex.name, ex.labels.primaryMuscles);   // "Sit-up a 3/4", ["addominali"]
const thumb = `${base}/images/120/${ex.id}/0.webp`; // small one for lists
const big   = `${base}/images/480/${ex.id}/0.webp`; // detail view
```

Each translated record has the same fields as upstream. `name` and `instructions` are translated. Enum fields (`force`, `level`, `equipment`, `primaryMuscles`...) keep their English values so your filters keep working, and a `labels` object holds the display text:

```json
{
  "id": "3_4_Sit-Up",
  "name": "Sit-up a 3/4",
  "equipment": "body only",
  "labels": { "equipment": "corpo libero", "primaryMuscles": ["addominali"] }
}
```

Which size to load: 120 px for lists and grids, 240 px for cards, 480 px for the detail screen. The WebP files are about a third of the size of the original JPGs at 480 px, and much less at the smaller sizes. If you'd rather not depend on GitHub Pages, copy `dist/` to your own storage or CDN, the layout is the same.

## Adding a language

```
python3 scripts/i18n.py new de      # creates i18n/de/ with English placeholders
# translate the values in names.json, sentences.json and labels.json
python3 scripts/i18n.py check de    # lists what is still missing
python3 scripts/i18n.py build de    # writes dist/exercises.de.json
```

- `names.json` maps exercise id to name
- `sentences.json` maps each English instruction sentence to its translation. Many sentences repeat across exercises, so there are 3026 of them instead of about 3700.
- `labels.json` has the display text for equipment, muscles, level and so on

If a translation is missing, the build falls back to the English text. `python3 scripts/i18n.py missing de` prints only the entries still to do, handy for splitting the work.

To rebuild the thumbnails: `python3 scripts/thumbnails.py`.

## Translation notes

The Italian pack was translated sentence by sentence and then reviewed by several independent passes. Gym terms that Italian gyms use as they are (clean, snatch, jerk, curl, push-up, kettlebell) are left in English. Pounds, feet and inches are converted to kg and cm. If you spot a mistake, open an issue or send a pull request against the pack file.

## License and credits

Released under the [Unlicense](LICENSE.md), same as upstream, so do what you like with it.

All the exercise data and images come from [free-exercise-db](https://github.com/yuhonas/free-exercise-db) by yuhonas, which itself started from the dataset by Ollie Jennings. Image rights are as declared upstream. Thumbnails here are resized copies of those images.
