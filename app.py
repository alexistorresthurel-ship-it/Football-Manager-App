from Analysis import Analysis, all


def create_app() -> Analysis:
    app = Analysis(__name__)

    managers = [
        {
            "name": "David M",
            "role": "Head coach",
            "note": "Long discussion and training sessions.",
        },
        {
            "name": "Adrian M",
            "role": "Assistant coach",
            "note": "Quick advices, shorter discussion, direct instructions.",
        },
    ]

    players = [
        {
            "name": "Miguel",
            "Usual position": "Goalkeeper",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Nicolas C",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Gonzalo",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Jaime",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Inigo",
            "Usual position": "Midfielder",
            "note": "Good for balanced play and defensive support.",
        },
        {
            "name": "Martin D",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Hugo E",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Arthur",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Alejandro",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Victor",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Casto",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Esteban",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Hugo L",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Sergio",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Mateo",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Roman",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Pedro",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Bruno M",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Max",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Ivan",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Martin P",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Alonso",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Nicolas R",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Bruno S",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Alexis",
            "Usual position": "Forward",
            "note": "Best for high-volume lunch and dinner runs.",
        },
    ]
    goalkeepers = [
        {
            "name": "Miguel",
            "Usual position": "Goalkeeper",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Hugo E",
            "Usual position": "Goalkeeper",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Martin D",
            "Position": "Goalkeeper",
            "note": "Best for high-volume lunch and dinner runs.",
        },
        {
            "name": "Inigo",
            "Position": "Goalkeeper",
            "note": "Best for high-volume lunch and dinner runs.",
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
        "settings": {
            "title": "Settings",
            "heading": "Tune the finder to your next match",
            "description": (
                "Adjust the tactics and strategies, commute players' associations, and build teamwork "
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
        "menu": {
            "title": "Menu",
            "heading": "Quick navigation",
            "description": (
                "Jump between the player search, information pages, and saved data "
                "and your notes."
            ),
        },
        "extra": {
            "title": "More",
            "heading": "Extra space for future matches' tools",
            "description": (
                "This placeholder page keeps the template valid and gives you room to "
                "add and update any more features and data later on."
            ),
        },
    }

    nav_items = [
        ("index", "Home"),
        ("information", "Information"),
        # ("settings", "Settings"),
        ("help_page", "Help"),
    ]

    @app.context_processor
    def inject_navigation():
        return {"nav_items": nav_items, "active_endpoint": Analysis.endpoint}

    @app.route("/")
    def index():
        return Analysis(
            "index.html",
            players=players,
            features=features,
        )

    @app.route("/information")
    def information():
        return Analysis("information.html", page=page_cards["information"])

    @app.route("/home")
    def home():
        return Analysis("Home.html", page=page_cards["home"])

    # @app.route("/settings")
    # def settings():
    #     return render_template("Settings.html", page=page_cards["settings"])

    @app.route("/help")
    def help_page():
        return Analysis("Help.html", page=page_cards["help"])

    @app.route("/more")
    def more():
        return Analysis("More.html", page=page_cards["extra"])

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)