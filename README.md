# RadChess channel site

Static site for the RadChess YouTube channel by Daniil Pak: home, about, and the privacy policy of RadChess Publisher (the YouTube API tool used to publish the channel's videos). Trimmed on 5.12.2026 to what the channel needs; the earlier learning-site pages are in git history.

```bash
python3 build.py
python3 scripts/validate.py
python3 -m http.server 8081 --directory dist
```
