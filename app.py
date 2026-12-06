from flask import Flask, render_template, request


def create_app() -> Flask:
    app = Flask(__name__)

    managers = [
        {
            "name": "David G",
            "role": "Head coach"
        },
        {
            "name": "Adrian M",
            "role": "Assistant coach"
        },
    ]

    players = [
        {
            "name": "Miguel",
            "age": "16",
            "Usual position": "Goalkeeper"
        },
        {
            "name": "Nicolas C",
            "age": "18",
            "Usual position": "Midfielder"
        },
        {
            "name": "Gonzalo",
            "age": "16",
            "Usual position": "Midfielder"
        },
        {
            "name": "Jaime",
            "age": "17",
            "Usual position": "Defender"
        },
        {
            "name": "Inigo",
            "age": "18",
            "Usual position": "Forward"
        },
        {
            "name": "Martin D",
            "age": "17",
            "Usual position": "Defender"
        },
        {
            "name": "Hugo E",
            "age": "18",
            "Usual position": "Goalkeeper"
        },
        {
            "name": "Arthur",
            "age": "17",
            "Usual position": "Forward"
        },
        {
            "name": "Alejandro",
            "age": "17",
            "Usual position": "Midfielder"
        },
        {
            "name": "Victor",
            "age": "18",
            "Usual position": "Defender"
        },
        {
            "name": "Casto",
            "age": "18",
            "Usual position": "Forward"
        },
        {
            "name": "Esteban",
            "age": "18",
            "Usual position": "Midfielder"
        },
        {
            "name": "Hugo L",
            "age": "18",
            "Usual position": "Forward"
        },
        {
            "name": "Sergio",
            "age": "18",
            "Usual position": "Midfielder"
        },
        {
            "name": "Mateo",
            "age": "17",
            "Usual position": "Defender"
        },
        {
            "name": "Roman",
            "age": "17",
            "Usual position": "Defender"
        },
        {
            "name": "Pedro",
            "age": "17",
            "Usual position": "Forward"
        },
        {
            "name": "Bruno M",
            "age": "16",
            "Usual position": "Forward"
        },
        {
            "name": "Max",
            "age": "18",
            "Usual position": "Forward"
        },
        {
            "name": "Ivan",
            "age": "17",
            "Usual position": "Defender"
        },
        {
            "name": "Martin P",
            "age": "18",
            "Usual position": "Forward"
        },
        {
            "name": "Alonso",
            "age": "18",
            "Usual position": "Midfielder"
        },
        {
            "name": "Nicolas R",
            "age": "17",
            "Usual position": "Midfielder"
        },
        {
            "name": "Bruno S",
            "age": "17",
            "Usual position": "Forward"
        },
        {
            "name": "Alexis",
            "age": "17",
            "Usual position": "Defender"
        },
    ]
    goalkeepers = [
        {
            "name": "Miguel",
            "age": "16",
            "Usual position": "Goalkeeper",
        },
        {
            "name": "Hugo E",
            "age": "18",
            "Usual position": "Goalkeeper",
        },
        {
            "name": "Martin D",
            "age": "17",
            "Usual position": "Goalkeeper",
        },
        {
            "name": "Inigo",
            "age": "18",
            "Usual position": "Goalkeeper",
        }
    ]
    features = [
        "Ability for the manager to view and manage player information.",
        "Ability for the manager to know who are the best players in the team in order for him to prepare the matches correctly.",
        "Ability for the manager to choose the best players for his starting XI.",
    ]

    page_cards = {
        "information": {
            "title": "Information",
            "heading": "What managers need to know before the upcoming matches",
            "description": (
                "Check player data,physical attributes and state, overall and latest performances, and other key information to help him design the best starting XI possible."
            ),
        },
        "home": {
            "title": "Home",
            "heading": "Players' latest saved data hub",
            "description": (
                "Keep players' information up to date, in order to make good decisions, and plan and design the starting XI for the upcoming matches"
            ),
        },
        "help": {
            "title": "Help",
            "heading": "Need help using the app",
            "description": (
                "Use this page as a quick starting point for search tips, filters, and "
                "other common user questions."
            ),
        },

        "more": {
            "title": "More",
            "heading": "Extra space for future matches' tools",
            "description": (
                "This placeholder page keeps the template valid and gives you room to "
                "add and update any more features and data later on."
            ),
        },

        "menu": {
            "title": "Menu",
            "heading": "Quick navigation",
            "description": (
                "Jump between the player search, information pages, and saved data "
                "and your notes."
            ),
        },
    }

    nav_items = [
        ("index", "Home"),
        ("information", "Information"),
        ("help_page", "Help"),
        ("more", "More"),
        ("menu", "Menu")
    ]

    @app.context_processor
    def inject_navigation():
        return {"nav_items": nav_items, "active_endpoint": request.endpoint}

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            players=players,
            managers=managers,
            goalkeepers=goalkeepers,
            features=features,
            page_cards=page_cards,
        )

    @app.route("/information")
    def information():
        return render_template("information.html", page=page_cards["information"])

    @app.route("/help")
    def help_page():
        return render_template("help.html", page=page_cards["help"])

    @app.route("/more")
    def more():
        return render_template("more.html", page=page_cards["more"])

    @app.route("/menu")
    def menu():
        return render_template("menu.html", page=page_cards["menu"])

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)