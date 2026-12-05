# The World in One Image — Sunday, 6 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/haidildariell/news-image-20261206-v1/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/haidildariell/news-image-20261206-v1/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

One 1024x1024 newspaper page summarising the world's news for
Sunday, 6 December 2026: the Reko Diq mine rescue in Pakistan,
Gambia's election, the South China Sea, Bitcoin, India, Indonesia,
UNESCO, sport, and more — plus Also Today, a UTC timeline, and
Day in Numbers.

Bounty: https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1

## How it works

`main.py` is a single self-contained Python program (standard library
only at runtime). It embeds a subset of DejaVu Sans as a compressed
base64 blob, parses the TrueType outlines from memory with its own
parser, rasterises glyphs with 2x supersampling, draws every
illustration from vector shapes with its own rasteriser, encodes the
PNG by hand (zlib + struct), and writes only `/output/entry.png`.

## Run

```sh
python3 main.py
```

Output: `/output/entry.png` (1024x1024, under 1 MiB, deterministic —
two runs produce byte-identical files).

## License

MIT — see `LICENSE`.
