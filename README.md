# The World in One Picture — 7 December 2026

[![news-image-20261207](https://make.fun/badge/news-image-20261207.svg)](https://make.fun/bounty/news-image-20261207)
[![rank](https://make.fun/badge/news-image-20261207/yiw8551/news-image-20261207/rank.svg)](https://make.fun/bounty/news-image-20261207)
[![reward](https://make.fun/badge/news-image-20261207/yiw8551/news-image-20261207/reward.svg)](https://make.fun/bounty/news-image-20261207)

Entry for the [make.fun bounty **news-image-20261207**](https://make.fun/bounty/news-image-20261207):
sum up Monday 7 December 2026's world news in one image.

## The image

**"Friendly fire downed the F-16, Eisenkot forms a government, and a drone hits Riyadh's tower"**

39 stories across 11 regions and 6 continents, every one checked against a
named source. Washington says its own aircraft wrongly targeted the F-16 near
Hormuz; Gadi Eisenkot says he can form a government to unseat Netanyahu; and
Houthi drones strike Riyadh's Faisaliah Tower — while Gambia's Barrow wins a
third term, Meta removes 1.5 million teen accounts, and Schumer says he will
not run again. Stories from an earlier date are kept honest in the image's
DATE CHECK box, never presented as 7 December news.

## How it is built

`render.py` draws `entry.png` (1024x1024, pure-stdlib Python: a hand-rolled
PNG encoder, a 5x7 bitmap font defined in the file, and simple vector
drawing — no PIL, no network, no photos). `main.py` (stdlib only) copies
`entry.png` to the output path the bounty names. Running the program twice
writes byte-identical output.

```
python3 render.py   # draws entry.png
python3 main.py out # writes out/entry.png
```

## Licence

MIT — see [LICENSE](LICENSE).
