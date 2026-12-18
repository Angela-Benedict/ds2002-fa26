# ACC Reality Check: Salt Squared

DS2002 · Fall 2026 capstone. We built a pipeline that pulls ACC men's basketball games from ESPN and team ratings from Barttorvik (Torvik), loads them into SQLite, answers six questions with SQL, and publishes the results through a FastAPI app on PythonAnywhere.

## Team

- Angela Benedict: ESPN pulls and box scores
- Aubin Barcheck: Torvik ratings and the team name crosswalk
- Nico Roppatte: API and PythonAnywhere
- Noor Imat: SQLite schema and queries

## Sources and pull dates

| Source | URL | Pulled |
|---|---|---|
| Torvik team ratings | https://barttorvik.com/2027_team_results.csv | Dec 2, Dec 12 and Dec 16, 2026 (saved by hand in `raw/`) |
| ESPN scoreboard (one request per date) | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=2&dates=20261212 | Dec 17, 2026 (games from Nov 1 to Dec 16, 2026) |
| ESPN game summaries (one request per game) | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary?event=401909570 | Dec 17, 2026 |

The Torvik CSV is downloaded by hand and saved in `raw/` as `2027_team_results_YYYY-MM-DD.csv`. The saved ESPN responses are in `espn_cache.zip`.

## How to run the notebook

1. Open `notebooks/2026_12_18_—Salt_Squared_ACC_Reality_Check_Final—_Template_.ipynb` in Google Colab.
2. Click **Runtime → Restart and run all**.
3. The notebook clones this repository so it can read `raw/` and `espn_cache.zip`, rebuilds `acc.db`, runs the six queries and draws the four charts.

Section 3 loads every table twice and checks that the row counts don't change, so rerunning the notebook never duplicates rows.

## Database tables (`acc.db`)

| Table | One row per | Primary key |
|---|---|---|
| `ratings` | Torvik team per snapshot date | `team`, `snapshot_date` |
| `games` | ESPN game | `game_id` |
| `team_games` | team per game, with box score totals and possessions | `game_id`, `team_id` |
| `player_games` | player per game | `game_id`, `athlete_id` |
| `teams` | ESPN team, with its Torvik name and an ACC flag | `team_id` |
| `team_crosswalk` | team name as spelled by one source | `source`, `name` |

Final row counts: ratings 1,095 · games 214 · team_games 428 · player_games 4,644 · teams 170 · team_crosswalk 331.

## API

Live address: https://nicoroppatte.pythonanywhere.com (interactive docs at `/docs`)

| Route | Returns |
|---|---|
| `/` | a check that the API is running |
| `/teams` | the 18 ACC teams |
| `/teams/{team}` | one ACC team and its five most recent games |
| `/games` | the most recent games (`?limit=`, up to 100) |
| `/games/{game_id}` | one game |
| `/players` | player averages, highest scorers first (`?limit=`, up to 200) |
| `/players/{team}` | player averages for one team |
| `/efficiency` | Q4: possessions and raw vs. adjusted efficiency for each ACC team |
| `/ratings` | the newest Torvik snapshot |
| `/database-check` | the tables and columns in `acc.db` |

The API code (`main.py`), its `requirements.txt` and a copy of `acc.db` are in `api/`.

## Reflection

The answers to the five reflection questions are in section 7 of the final notebook.

## Presentation

- Video: https://drive.google.com/file/d/1P59jfoUv9RiavUv2p7TBwK4IRH4vLdN5/view?usp=sharing
- Slides: https://canva.link/690wqolnqwzkrm6
