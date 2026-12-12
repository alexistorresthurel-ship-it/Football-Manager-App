import os
import math
import sqlite3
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
    }

    nav_items = [
        ("index", "Home"),
        ("information", "Info"),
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

    @app.route("/information")
    def information():
        return render_template("information.html", page=page_cards["information"])

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=5000)