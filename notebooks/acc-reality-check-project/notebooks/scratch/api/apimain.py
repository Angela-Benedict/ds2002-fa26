import os
import sqlite3
from fastapi import FastAPI, HTTPException

# Locate the database in the same folder as this Python file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "acc.db")

# Create the FastAPI application
app = FastAPI(title="ACC Reality Check API")


# Function for running SQL queries against the database
def query(sql, params=()):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


# Basic homepage to confirm the API is running
@app.get("/")
def home():
    return {"message": "ACC Reality Check API is running"}

@app.get("/teams")
def get_teams():
    return query("""
        SELECT team_id, espn_name, torvik_name, is_acc
        FROM teams
        WHERE is_acc = 1
        ORDER BY espn_name
    """)

@app.get("/teams/{team}")
def get_team(team: str):

    team_info = query("""
        SELECT team_id, espn_name, torvik_name, is_acc
        FROM teams
        WHERE is_acc = 1
        AND (
            LOWER(espn_name) = LOWER(?)
            OR LOWER(torvik_name) = LOWER(?)
        )
        LIMIT 1
    """, (team, team))

    if not team_info:
        raise HTTPException(status_code=404, detail="Team not found")

    team_id = team_info[0]["team_id"]

    recent_games = query("""
        SELECT tg.game_id, tg.game_date, tg.site,
               opp.espn_name AS opponent,
               tg.pts_for, tg.pts_against, tg.margin
        FROM team_games tg
        LEFT JOIN teams opp ON tg.opponent_id = opp.team_id
        WHERE tg.team_id = ?
        ORDER BY tg.game_date DESC
        LIMIT 5
    """, (team_id,))

    return {
        "team": team_info[0],
        "recent_games": recent_games
    }

@app.get("/games")
def get_games(limit: int = 20):
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 100"
        )

    return query("""
        SELECT
            g.game_id,
            g.game_date,
            home.espn_name AS home_team,
            away.espn_name AS away_team,
            g.home_score,
            g.away_score,
            g.neutral_site
        FROM games g
        LEFT JOIN teams home ON g.home_team_id = home.team_id
        LEFT JOIN teams away ON g.away_team_id = away.team_id
        ORDER BY g.game_date DESC
        LIMIT ?
    """, (limit,))

@app.get("/players")
def get_players(limit: int = 50):
    if limit < 1 or limit > 200:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 200"
        )

    return query("""
        SELECT
            player_name,
            athlete_id,
            team_id,
            COUNT(*) AS games_played,
            ROUND(AVG(pts), 2) AS avg_points,
            ROUND(AVG(reb), 2) AS avg_rebounds,
            ROUND(AVG(ast), 2) AS avg_assists,
            ROUND(AVG(stl), 2) AS avg_steals,
            ROUND(AVG(blk), 2) AS avg_blocks
        FROM player_games
        GROUP BY athlete_id, player_name, team_id
        ORDER BY avg_points DESC
        LIMIT ?
    """, (limit,))

@app.get("/players/{team}")
def get_team_players(team: str, limit: int = 50):
    if limit < 1 or limit > 200:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 200"
        )

    return query("""
        SELECT
            player_name,
            athlete_id,
            team_id,
            COUNT(*) AS games_played,
            ROUND(AVG(pts), 2) AS avg_points,
            ROUND(AVG(reb), 2) AS avg_rebounds,
            ROUND(AVG(ast), 2) AS avg_assists,
            ROUND(AVG(stl), 2) AS avg_steals,
            ROUND(AVG(blk), 2) AS avg_blocks
        FROM player_games
        WHERE team_id = ?
        GROUP BY athlete_id, player_name, team_id
        ORDER BY avg_points DESC
        LIMIT ?
    """, (team, limit))

@app.get("/games/{game_id}")
def get_game(game_id: int):
    game = query("""
        SELECT
            g.game_id,
            g.game_date,
            home.espn_name AS home_team,
            away.espn_name AS away_team,
            g.home_score,
            g.away_score,
            g.neutral_site
        FROM games g
        LEFT JOIN teams home ON g.home_team_id = home.team_id
        LEFT JOIN teams away ON g.away_team_id = away.team_id
        WHERE g.game_id = ?
    """, (game_id,))

    if not game:
        raise HTTPException(
            status_code=404,
            detail="Game not found"
        )

    return game[0]

@app.get("/efficiency")
def get_efficiency():
    return query("""
        WITH latest AS (
            SELECT team, adjoe, adjde, adjt
            FROM ratings
            WHERE snapshot_date = (
                SELECT MAX(snapshot_date) FROM ratings
            )
        ),
        per_game AS (
            SELECT
                tg.team_id,
                tg.pts_for,
                tg.pts_against,
                (tg.possessions + opp.possessions) / 2.0 AS poss
            FROM team_games tg
            JOIN team_games opp
                ON opp.game_id = tg.game_id
                AND opp.team_id <> tg.team_id
        )
        SELECT
            t.torvik_name AS team,
            COUNT(*) AS games,
            ROUND(AVG(pg.poss), 1) AS poss_per_game,
            ROUND(
                100.0 * SUM(pg.pts_for) / SUM(pg.poss), 1
            ) AS raw_off_eff,
            ROUND(
                100.0 * SUM(pg.pts_against) / SUM(pg.poss), 1
            ) AS raw_def_eff,
            ROUND(l.adjoe, 1) AS adjoe,
            ROUND(l.adjde, 1) AS adjde,
            ROUND(l.adjt, 1) AS adjt
        FROM per_game pg
        JOIN teams t
            ON t.team_id = pg.team_id
        JOIN latest l
            ON l.team = t.torvik_name
        WHERE t.is_acc = 1
        GROUP BY t.team_id
        ORDER BY raw_off_eff DESC
    """)

@app.get("/ratings")
def get_ratings():
    return query("""
        SELECT team, snapshot_date, conf, record,
               adjoe, adjde, barthag, adjt, sos
        FROM ratings
        WHERE snapshot_date = (
            SELECT MAX(snapshot_date)
            FROM ratings
        )
        ORDER BY barthag DESC
    """)

@app.get("/database-check")
def database_check():
    tables = query(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )

    database_structure = {}

    for table in tables:
        table_name = table["name"]
        columns = query(f"PRAGMA table_info('{table_name}')")
        database_structure[table_name] = [
            column["name"] for column in columns
        ]

    return database_structure
