# radanyachess.com

Static RadChess learning site by Daniil Pak. It keeps official FIDE ratings, online ratings and training content explicitly separated.

```bash
python3 build.py
python3 scripts/validate.py
python3 -m http.server 8081 --directory dist
```

The `What changed?` interaction is a labelled training position, not a claim about a played game. External form and analytics IDs live in `content/integrations.json`; disabled services fall back to `chess@radanya.com`.

