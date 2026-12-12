import os
import math
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for


PLAYER_STAT_FIELDS = (
    {
        "name": "number",
        "label": "Squad number",
        "kind": "integer",
        "source_labels": ("number",),
        "nullable": True,
        "default": "",
    },
    {
        "name": "goals",
        "label": "Goals",
        "kind": "integer",
        "source_labels": ("goals",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "goals_conceded",
        "label": "Goals conceded (goalkeeper)",
        "kind": "integer",
        "source_labels": ("goals conceded", "goalkeepers goals conceded"),
        "nullable": True,
        "default": "",
    },
    {
        "name": "goals_conceded_while_playing",
        "label": "Goals conceded while playing",
        "kind": "integer",
        "source_labels": (
            "goals conceded while being playing on the pitch",
            "players goals conceded while playing",
        ),
        "nullable": True,
        "default": "",
    },
    {
        "name": "matches_played",
        "label": "Matches played",
        "kind": "integer",
        "source_labels": ("matches played",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "goal_average_rate",
        "label": "Goal average rate",
        "kind": "decimal",
        "source_labels": ("goal average rate",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "yellow_cards",
        "label": "Yellow cards",
        "kind": "integer",
        "source_labels": ("yellow cards",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "red_cards",
        "label": "Red cards",
        "kind": "integer",
        "source_labels": ("red cards",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "minutes_played",
        "label": "Minutes played",
        "kind": "integer",
        "source_labels": ("minutes played",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "called_up",
        "label": "Called up",
        "kind": "integer",
        "source_labels": ("called up",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "starting_xi",
        "label": "Starting XI",
        "kind": "integer",
        "source_labels": ("starting xi",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "substituted_in",
        "label": "Substituted in",
        "kind": "integer",
        "source_labels": ("substituted in",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "mvp_awards",
        "label": "MVP awards",
        "kind": "integer",
        "source_labels": ("mvp awards",),
        "nullable": False,
        "default": 0,
    },
    {
        "name": "global_rating",
        "label": "Global rating",
        "kind": "decimal",
        "source_labels": ("global rating", "global ratings"),
        "nullable": True,
        "default": "",
    },
    {
        "name": "global_ranking",
        "label": "Global ranking",
        "kind": "integer",
        "source_labels": ("global ranking", "global ratings ranking"),
        "nullable": True,
        "default": "",
    },
)


def create_app(test_config=None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "players.sqlite3"),
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "local-development-key"),
    )
    if test_config:
        app.config.update(test_config)
    database_directory = os.path.dirname(app.config["DATABASE"])
    if database_directory:
        os.makedirs(database_directory, exist_ok=True)

    managers = [
        {"name": "David G", "role": "Head coach"},
        {"name": "Adrian M", "role": "Assistant coach"},
    ]

    players = [
        {"name": "Miguel", "age": "16", "Usual position": "Goalkeeper"},
        {"name": "Nicolas C", "age": "18", "Usual position": "Midfielder"},
        {"name": "Gonzalo", "age": "16", "Usual position": "Midfielder"},
        {"name": "Jaime", "age": "17", "Usual position": "Defender"},
        {"name": "Inigo", "age": "18", "Usual position": "Forward"},
        {"name": "Martin D", "age": "17", "Usual position": "Defender"},
        {"name": "Hugo E", "age": "18", "Usual position": "Goalkeeper"},
        {"name": "Arthur", "age": "17", "Usual position": "Forward"},
        {"name": "Alejandro", "age": "17", "Usual position": "Midfielder"},
        {"name": "Victor", "age": "18", "Usual position": "Defender"},
        {"name": "Casto", "age": "18", "Usual position": "Forward"},
        {"name": "Esteban", "age": "18", "Usual position": "Midfielder"},
        {"name": "Hugo L", "age": "18", "Usual position": "Forward"},
        {"name": "Sergio", "age": "18", "Usual position": "Midfielder"},
        {"name": "Mateo", "age": "17", "Usual position": "Defender"},
        {"name": "Roman", "age": "17", "Usual position": "Defender"},
        {"name": "Pedro", "age": "17", "Usual position": "Forward"},
        {"name": "Bruno M", "age": "16", "Usual position": "Forward"},
        {"name": "Max", "age": "18", "Usual position": "Forward"},
        {"name": "Ivan", "age": "17", "Usual position": "Defender"},
        {"name": "Martin P", "age": "18", "Usual position": "Forward"},
        {"name": "Alonso", "age": "18", "Usual position": "Midfielder"},
        {"name": "Nicolas R", "age": "17", "Usual position": "Midfielder"},
        {"name": "Bruno S", "age": "17", "Usual position": "Forward"},
        {"name": "Alexis", "age": "17", "Usual position": "Defender"},
    ]

    positions = ("Goalkeeper", "Defender", "Midfielder", "Forward")
    stat_columns = ",\n".join(
        f"{field['name']} {'REAL' if field['kind'] == 'decimal' else 'INTEGER'}"
        + (
            ""
            if field["nullable"]
            else f" NOT NULL DEFAULT {field['default']}"
        )
        for field in PLAYER_STAT_FIELDS
    )

    with sqlite3.connect(app.config["DATABASE"]) as database:
        database.execute(
            f"""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL CHECK (age > 0),
                position TEXT NOT NULL,
                {stat_columns}
            )
            """
        )
        existing_columns = {
            column[1]
            for column in database.execute("PRAGMA table_info(players)")
        }
        for field in PLAYER_STAT_FIELDS:
            if field["name"] not in existing_columns:
                column_type = "REAL" if field["kind"] == "decimal" else "INTEGER"
                default = (
                    ""
                    if field["nullable"]
                    else f" NOT NULL DEFAULT {field['default']}"
                )
                database.execute(
                    f"ALTER TABLE players ADD COLUMN "
                    f"{field['name']} {column_type}{default}"
                )
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS app_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        database.execute(
            """
            CREATE TABLE IF NOT EXISTS fixtures (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                opponent TEXT NOT NULL DEFAULT '',
                competition TEXT NOT NULL DEFAULT '',
                match_date TEXT NOT NULL,
                kickoff_time TEXT NOT NULL DEFAULT '00:00',
                home_away TEXT NOT NULL DEFAULT '',
                venue TEXT NOT NULL DEFAULT '',
                our_score INTEGER,
                opponent_score INTEGER,
                kind TEXT NOT NULL DEFAULT 'Match',
                title TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'upcoming',
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        existing_fixture_columns = {
            column[1]
            for column in database.execute("PRAGMA table_info(fixtures)")
        }
        fixture_migrations = {
            "opponent": "TEXT NOT NULL DEFAULT ''",
            "competition": "TEXT NOT NULL DEFAULT ''",
            "match_date": "TEXT NOT NULL DEFAULT '1970-01-01'",
            "kickoff_time": "TEXT NOT NULL DEFAULT '00:00'",
            "home_away": "TEXT NOT NULL DEFAULT ''",
            "venue": "TEXT NOT NULL DEFAULT ''",
            "our_score": "INTEGER",
            "opponent_score": "INTEGER",
            "kind": "TEXT NOT NULL DEFAULT 'Match'",
            "title": "TEXT NOT NULL DEFAULT ''",
            "status": "TEXT NOT NULL DEFAULT 'upcoming'",
            "notes": "TEXT NOT NULL DEFAULT ''",
            "created_at": "TEXT",
        }
        for column, definition in fixture_migrations.items():
            if column not in existing_fixture_columns:
                database.execute(
                    f"ALTER TABLE fixtures ADD COLUMN {column} {definition}"
                )
        if "fixture_datetime" in existing_fixture_columns:
            database.execute(
                """
                UPDATE fixtures
                SET match_date = substr(fixture_datetime, 1, 10),
                    kickoff_time = substr(fixture_datetime, 12, 5)
                """
            )
        if "status" not in existing_fixture_columns:
            database.execute(
                """
                UPDATE fixtures
                SET status = CASE
                    WHEN our_score IS NOT NULL AND opponent_score IS NOT NULL
                    THEN 'completed'
                    ELSE 'upcoming'
                END
                """
            )
        database.execute(
            """
            UPDATE fixtures
            SET title = opponent
            WHERE title = ''
            """
        )
        database.execute(
            """
            UPDATE fixtures
            SET created_at = match_date || 'T' || kickoff_time
            WHERE created_at IS NULL
            """
        )
        initialized = database.execute(
            "SELECT value FROM app_meta WHERE key = 'players_seeded'"
        ).fetchone()
        if initialized is None:
            database.executemany(
                "INSERT INTO players (name, age, position) VALUES (?, ?, ?)",
                [
                    (player["name"], int(player["age"]), player["Usual position"])
                    for player in players
                ],
            )
            database.execute(
                "INSERT INTO app_meta (key, value) VALUES ('players_seeded', '1')"
            )
        stats_imported = database.execute(
            "SELECT value FROM app_meta WHERE key = 'player_stats_imported'"
        ).fetchone()
        if stats_imported is None:
            stats_path = Path(__file__).with_name("stats.txt")
            if not stats_path.is_file():
                raise FileNotFoundError(
                    f"Cannot import player statistics: {stats_path} was not found."
                )

            records = []
            for line_number, raw_line in enumerate(
                stats_path.read_text(encoding="utf-8-sig").splitlines(),
                start=1,
            ):
                line = raw_line.strip()
                if not line or "," not in line:
                    continue
                cells = [cell.strip() for cell in line.split(",")]
                name = cells[0]
                values = {}
                for cell in cells[1:]:
                    if ":" in cell:
                        label, value = cell.split(":", 1)
                        key = " ".join(label.lower().split())
                        values[key] = value.strip()

                record = {"name": name}
                for field in PLAYER_STAT_FIELDS:
                    raw_value = next(
                        (
                            values[label]
                            for label in field["source_labels"]
                            if label in values
                        ),
                        None,
                    )
                    if raw_value is None or raw_value == "":
                        record[field["name"]] = field["default"] if not field["nullable"] else None
                        continue

                    try:
                        if field["kind"] == "integer":
                            value = int(raw_value)
                        else:
                            if raw_value[:2].lower() == "o.":
                                raw_value = "0." + raw_value[2:]
                            value = float(raw_value.replace(",", "."))
                            if not math.isfinite(value):
                                raise ValueError
                        if value < 0:
                            raise ValueError
                    except ValueError as error:
                        raise ValueError(
                            f"Invalid {field['label']} for {name} "
                            f"on stats.txt line {line_number}: {raw_value!r}"
                        ) from error
                    record[field["name"]] = value
                records.append(record)

            if not records:
                raise ValueError("No player statistics were found in stats.txt.")

            update_columns = ", ".join(
                f"{field['name']} = ?" for field in PLAYER_STAT_FIELDS
            )
            for record in records:
                values = [
                    record[field["name"]] for field in PLAYER_STAT_FIELDS
                ]
                cursor = database.execute(
                    f"UPDATE players SET {update_columns} "
                    "WHERE name = ? COLLATE NOCASE",
                    (*values, record["name"]),
                )
                if cursor.rowcount == 0:
                    raise ValueError(
                        f"Player {record['name']!r} in stats.txt does not "
                        "match an existing player record."
                    )
            database.execute(
                "INSERT INTO app_meta (key, value) "
                "VALUES ('player_stats_imported', '1')"
            )

    def get_db():
        if "database" not in g:
            g.database = sqlite3.connect(app.config["DATABASE"])
            g.database.row_factory = sqlite3.Row
        return g.database

    @app.teardown_appcontext
    def close_db(_error=None):
        database = g.pop("database", None)
        if database is not None:
            database.close()

    def get_player_form_data():
        name = request.form.get("name", "").strip()
        age_value = request.form.get("age", "").strip()
        position = request.form.get("position", "")

        try:
            age = int(age_value)
        except ValueError:
            age = 0

        if not name:
            flash("Enter a player name.", "error")
            return None
        if not 1 <= age <= 120:
            flash("Enter an age between 1 and 120.", "error")
            return None
        if position not in positions:
            flash("Choose a valid playing position.", "error")
            return None

        player = {"name": name, "age": age, "position": position}
        for field in PLAYER_STAT_FIELDS:
            raw_value = request.form.get(field["name"], "").strip()
            if not raw_value:
                if field["nullable"]:
                    player[field["name"]] = None
                    continue
                flash(f"Enter a value for {field['label'].lower()}.", "error")
                return None

            try:
                value = (
                    int(raw_value)
                    if field["kind"] == "integer"
                    else float(raw_value)
                )
                if field["kind"] == "decimal" and not math.isfinite(value):
                    raise ValueError
                if value < 0:
                    raise ValueError
            except ValueError:
                flash(
                    f"Enter a valid non-negative value for "
                    f"{field['label'].lower()}.",
                    "error",
                )
                return None
            player[field["name"]] = value
        return player

    def get_fixture_form_data():
        kind = request.form.get("kind", "")
        title = request.form.get("title", "").strip()
        match_datetime = request.form.get("match_datetime", "").strip()
        competition = request.form.get("competition", "").strip()
        home_away = request.form.get("home_away", "")
        venue = request.form.get("venue", "").strip()
        status = request.form.get("status", "")
        our_score_value = request.form.get("our_score", "").strip()
        opponent_score_value = request.form.get("opponent_score", "").strip()
        notes = request.form.get("notes", "").strip()

        if kind not in ("Match", "Event", "News", "Club update"):
            flash("Choose a valid club update type.", "error")
            return None
        if not title:
            flash("Enter a title or opponent.", "error")
            return None
        try:
            match_time = datetime.fromisoformat(match_datetime)
        except ValueError:
            flash("Enter a valid date and time.", "error")
            return None
        if kind == "Match" and home_away not in ("Home", "Away"):
            flash("Choose whether the match is home or away.", "error")
            return None
        if kind in ("Match", "Event") and status not in ("upcoming", "completed"):
            flash("Choose whether it is upcoming or completed.", "error")
            return None
        if kind in ("News", "Club update") and status != "published":
            flash("News and club updates must be marked as published.", "error")
            return None

        if kind == "Match" and bool(our_score_value) != bool(opponent_score_value):
            flash("Enter both scores, or leave both blank.", "error")
            return None
        if kind == "Match" and status == "completed" and not our_score_value:
            flash("Enter both scores for a completed result.", "error")
            return None

        try:
            our_score = (
                int(our_score_value)
                if kind == "Match" and our_score_value
                else None
            )
            opponent_score = (
                int(opponent_score_value)
                if kind == "Match" and opponent_score_value
                else None
            )
            if (
                our_score is not None
                and (our_score < 0 or opponent_score < 0)
            ):
                raise ValueError
        except ValueError:
            flash("Scores must be whole numbers of zero or more.", "error")
            return None

        if kind == "Match" and status == "upcoming" and our_score is not None:
            flash("Clear the scores for an upcoming fixture.", "error")
            return None

        return {
            "kind": kind,
            "title": title,
            "opponent": title if kind == "Match" else "",
            "match_date": match_time.date().isoformat(),
            "kickoff_time": match_time.strftime("%H:%M"),
            "competition": competition,
            "home_away": home_away if kind == "Match" else "Home",
            "venue": venue,
            "status": status,
            "our_score": our_score,
            "opponent_score": opponent_score,
            "notes": notes,
            "created_at": datetime.now().isoformat(timespec="seconds"),
        }

    features = [
        "Ability for the manager to view and manage player information.",
        "Ability for the manager to know who are the best players in the team in order for him to prepare the matches correctly.",
        "Ability for the manager to choose the best players for his starting XI.",
    ]

    page_cards = {
        "information": {
            "title": "Info",
            "heading": "What managers need to know before the upcoming matches",
            "description": "Check player data, physical attributes and state, overall and latest performances, and other key information to help him design the best starting XI possible.",
        },
        "home": {
            "title": "Home",
            "heading": "Players' latest saved data hub",
            "description": "Keep players' information up to date, in order to make good decisions, and plan and design the starting XI for the upcoming matches.",
        },
        "help": {
            "title": "Help",
            "heading": "Need help using the app",
            "description": "Use this page as a quick starting point for search tips, filters, and other common user questions.",
        },
    
        "more": {
            "title": "More",
            "heading": "Club updates",
            "description": "A compact place for fixtures, results, events, and club news.",
        },
        "menu": {
            "title": "Menu",
            "heading": "Quick navigation",
            "description": "Jump between the player search, info pages, and saved data and your notes.",
        },
    }

    nav_items = [
        ("index", "Home"),
        ("information", "Info"),
        ("help", "Help"),
        ("more", "More"),
        ("menu", "Menu")
    ]

    @app.context_processor
    def inject_navigation():
        return {"nav_items": nav_items, "active_endpoint": request.endpoint}

    @app.route("/")
    def index():
        database = get_db()
        search = request.args.get("q", "").strip()
        selected_id = request.args.get("player_id", type=int)
        manage_mode = request.args.get("mode")
        if manage_mode not in ("search", "add"):
            manage_mode = "search" if search or selected_id is not None else None

        if search:
            players = database.execute(
                """
                SELECT *, position AS 'Usual position'
                FROM players
                WHERE name LIKE ? COLLATE NOCASE
                ORDER BY name COLLATE NOCASE
                """,
                (f"%{search}%",),
            ).fetchall()
        else:
            players = database.execute(
                """
                SELECT *, position AS 'Usual position'
                FROM players
                ORDER BY name COLLATE NOCASE
                """
            ).fetchall()
        goalkeepers = database.execute(
            """
            SELECT name, age, position AS 'Usual position'
            FROM players
            WHERE position = 'Goalkeeper'
            ORDER BY name COLLATE NOCASE
            """
        ).fetchall()
        selected_player = None
        if selected_id is not None:
            selected_player = database.execute(
                "SELECT * FROM players WHERE id = ?",
                (selected_id,),
            ).fetchone()

        return render_template(
            "index.html",
            players=players,
            managers=managers,
            goalkeepers=goalkeepers,
            features=features,
            page_cards=page_cards,
            positions=positions,
            player_stat_fields=PLAYER_STAT_FIELDS,
            selected_player=selected_player,
            search=search,
            manage_mode=manage_mode,
        )

    @app.post("/players")
    def add_player():
        player = get_player_form_data()
        if player is None:
            return redirect(url_for("index", mode="add"))

        database = get_db()
        columns = ["name", "age", "position"] + [
            field["name"] for field in PLAYER_STAT_FIELDS
        ]
        database.execute(
            f"INSERT INTO players ({', '.join(columns)}) "
            f"VALUES ({', '.join('?' for _ in columns)})",
            tuple(player[column] for column in columns),
        )
        database.commit()
        flash("Player added.", "success")
        return redirect(url_for("index", mode="add"))

    @app.post("/players/<int:player_id>/update")
    def update_player(player_id):
        player = get_player_form_data()
        search = request.args.get("q", "").strip()
        if player is None:
            return redirect(
                url_for("index", player_id=player_id, q=search, mode="search")
            )

        database = get_db()
        columns = ["name", "age", "position"] + [
            field["name"] for field in PLAYER_STAT_FIELDS
        ]
        updates = ", ".join(f"{column} = ?" for column in columns)
        cursor = database.execute(
            f"UPDATE players SET {updates} WHERE id = ?",
            (*[player[column] for column in columns], player_id),
        )
        database.commit()
        if cursor.rowcount == 0:
            flash("That player could not be found.", "error")
            return redirect(url_for("index"))
        flash("Player updated.", "success")
        return redirect(
            url_for("index", player_id=player_id, q=search, mode="search")
        )

    @app.post("/players/<int:player_id>/delete")
    def delete_player(player_id):
        database = get_db()
        search = request.args.get("q", "").strip()
        cursor = database.execute("DELETE FROM players WHERE id = ?", (player_id,))
        database.commit()
        if cursor.rowcount == 0:
            flash("That player could not be found.", "error")
        else:
            flash("Player deleted.", "success")
        return redirect(url_for("index", q=search, mode="search"))

    @app.get("/fixtures")
    def fixtures_redirect():
        return redirect(url_for("more"))

    @app.route("/more")
    def more():
        database = get_db()
        current_time = datetime.now().isoformat(timespec="minutes")
        upcoming = database.execute(
            """
            SELECT * FROM fixtures
            WHERE kind = 'Match' AND status = 'upcoming'
                AND (match_date || 'T' || COALESCE(kickoff_time, '00:00')) >= ?
            ORDER BY match_date ASC, kickoff_time ASC
            LIMIT 2
            """,
            (current_time,),
        ).fetchall()
        latest_results = database.execute(
            """
            SELECT * FROM fixtures
            WHERE kind = 'Match' AND status = 'completed'
            ORDER BY match_date DESC, kickoff_time DESC
            LIMIT 2
            """
        ).fetchall()
        club_updates = database.execute(
            """
            SELECT * FROM fixtures
            WHERE kind != 'Match'
            ORDER BY created_at DESC, id DESC
            LIMIT 4
            """
        ).fetchall()
        all_fixtures = database.execute(
            """
            SELECT * FROM fixtures
            ORDER BY match_date DESC, kickoff_time DESC, id DESC
            """
        ).fetchall()
        edit_id = request.args.get("edit_id", type=int)
        selected_fixture = None
        if edit_id is not None:
            selected_fixture = database.execute(
                "SELECT * FROM fixtures WHERE id = ?",
                (edit_id,),
            ).fetchone()

        def display_fixture(fixture):
            item = dict(fixture)
            item["display_datetime"] = datetime.strptime(
                f"{item['match_date']}T{item['kickoff_time'] or '00:00'}",
                "%Y-%m-%dT%H:%M",
            ).strftime("%d %b %Y, %H:%M")
            return item

        return render_template(
            "more.html",
            page=page_cards["more"],
            upcoming=[display_fixture(item) for item in upcoming],
            latest_results=[display_fixture(item) for item in latest_results],
            club_updates=[display_fixture(item) for item in club_updates],
            fixtures=[display_fixture(item) for item in all_fixtures],
            selected_fixture=selected_fixture,
        )

    @app.post("/fixtures")
    def add_fixture():
        fixture = get_fixture_form_data()
        if fixture is None:
            return redirect(url_for("more"))

        database = get_db()
        database.execute(
            """
            INSERT INTO fixtures (
                kind, title, opponent, match_date, kickoff_time, competition,
                home_away, venue, status, our_score, opponent_score, notes,
                created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            tuple(fixture.values()),
        )
        database.commit()
        flash("Club update added.", "success")
        return redirect(url_for("more"))

    @app.post("/fixtures/<int:fixture_id>/update")
    def update_fixture(fixture_id):
        fixture = get_fixture_form_data()
        if fixture is None:
            return redirect(url_for("more", edit_id=fixture_id))

        database = get_db()
        cursor = database.execute(
            """
            UPDATE fixtures
            SET kind = ?, title = ?, opponent = ?, match_date = ?,
                kickoff_time = ?, competition = ?, home_away = ?, venue = ?,
                status = ?, our_score = ?, opponent_score = ?, notes = ?,
                created_at = ?
            WHERE id = ?
            """,
            (*fixture.values(), fixture_id),
        )
        database.commit()
        if cursor.rowcount == 0:
            flash("That club update could not be found.", "error")
            return redirect(url_for("more"))
        flash("Club update saved.", "success")
        return redirect(url_for("more"))

    @app.post("/fixtures/<int:fixture_id>/delete")
    def delete_fixture(fixture_id):
        database = get_db()
        cursor = database.execute("DELETE FROM fixtures WHERE id = ?", (fixture_id,))
        database.commit()
        if cursor.rowcount == 0:
            flash("That club update could not be found.", "error")
        else:
            flash("Club update deleted.", "success")
        return redirect(url_for("more"))

    @app.route("/information")
    def information():
        return render_template("information.html", page=page_cards["information"])

    @app.route("/help")
    def help():
        return render_template("help.html", page=page_cards["help"])

    @app.route("/menu")
    def menu():
        return render_template("menu.html", page=page_cards["menu"])

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)