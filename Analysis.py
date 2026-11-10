from pathlib import Path
from typing import Any

STATS_FILE = Path(__file__).parent / "stats.txt"
STATS_FILE.touch(exist_ok=True)

class Player(object):
    def __init__(
        self,
        name: Any,
        number: Any | None = None,
        managers: list | None = None,
        players: list | None = None,
        players_goals_conceded_while_playing: int = 0,
        players_goals_conceded_while_playing_average_rate: float = 0,
        goalkeepers: list | None = None,
        goalkeepers_goals_conceded: int = 0,
        goalkeepers_goals_conceded_average_rate: float = 0,
        goals: int = 0,
        goalscorers_ranking: int = 0,
        goal_average_rate: float = 0,
        best_goal_average_rate_ranking: float = 0,
        matches: int = 0,
        yellow_cards: int = 0,
        red_cards: int = 0,
        minutes: int = 0,
        called_up: int = 0,
        starting_xi: int = 0,
        substituted_in: int = 0,
        MVP_awards: int = 0,
        global_ratings: float = 0,
        global_ratings_ranking: int = 0,
    ):
        self.managers = managers = ["David G", "Adrian M"]
        self.players = players = ["Miguel","Nicolas C","Gonzalo", "Jaime", "Inigo", "Martin D", "Hugo E", "Arthur", "Alejandro", "Victor", "Casto", "Esteban", "Hugo L",
                        "Sergio", "Mateo", "Roman", "Pedro","Bruno M","Max","Ivan","Martin P", "Alonso", "Nicolas R","Bruno S","Alexis"]
        self.goalkeepers = goalkeepers = ["Miguel","Hugo E", "Inigo", "Martin D"]

        self.name = name
        self.number = number
        self.managers = managers
        self.players = players
        self.players_goals_conceded_while_playing = players_goals_conceded_while_playing
        self.players_goals_conceded_while_playing_average_rate = players_goals_conceded_while_playing_average_rate
        self.goalkeepers = goalkeepers
        self.goalkeepers_goals_conceded = goalkeepers_goals_conceded
        self.goalkeepers_goals_conceded_average_rate = goalkeepers_goals_conceded_average_rate
        self.goals = goals
        self._goalscorers_ranking = goalscorers_ranking
        self._goal_average_rate = goal_average_rate
        self.best_goal_average_rate_ranking = best_goal_average_rate_ranking
        self.matches = matches
        self.yellow_cards = yellow_cards
        self.red_cards = red_cards
        self.minutes = minutes
        self.called_up = called_up
        self.starting_xi = starting_xi
        self.substituted_in = substituted_in
        self.MVP_awards = MVP_awards
        self.global_ratings = global_ratings
        self.global_ratings_ranking = global_ratings_ranking

    
    def managers(self):
        return self.managers
    def players(self):
        return self.players
    def goalkeepers(self):
        return self.goalkeepers
    def goals_conceded_while_playing_rate(self):
        if self.matches > 0:
            goals_conceded_while_playing_rate = self.players_goals_conceded_while_playing / self.matches
            return goals_conceded_while_playing_rate
        return 0
    def goals_conceded_average_rate(self):
            if self.name in self.goalkeepers:
                if self.matches > 0:
                    goals_conceded_average = self.goals_conceded / self.matches
                    return goals_conceded_average
            return 0
    def goalscorers_ranking(self, players=None):
        """Return this player's goalscorer rank, with tied goal totals sharing a rank."""
        if self.matches <= 0 or self.goals <= 0:
            return 0

        if players is None:
            return self._goalscorers_ranking or 1

        players_ahead = sum(
            1
            for player in players
            if player.matches > 0 and player.goals > self.goals
        )
        return players_ahead + 1
    
    def goal_average_rate(self):
        if self.matches > 0:
            goal_average = self.goals / self.matches
            return goal_average
        return 0
    def best_goal_average_rate(self):
        if self.matches > 0:
            best_goal_average = self.goals / self.matches
            return best_goal_average
        return 0
    def global_ratings(self):
        positive_stats = (
            self.goals
            + self.matches
            + self.minutes
            + self.called_up
            + self.starting_xi
            + self.MVP_awards
        )
        negative_stats = (
            self.yellow_cards
            + self.red_cards
            + self.substituted_in
        )
        global_ratings = (positive_stats - negative_stats) / 10
        return global_ratings
    def global_ratings_ranking(self):
        return self.global_ratings_ranking

    @staticmethod
    def _number(value, field_name, line_number):
        value = value.strip().replace(" ", "")
        value = value.replace(",", ".")
        try:
            number = float(value)
            if number.is_integer():
                number = int(number)
                return int(number)
            return number

        except (ValueError, AttributeError):
            if ValueError:
                raise ValueError(
                    f"Invalid number for '{field_name}' on line "
                    f"{line_number}: {value}. "
                    "Check the corresponding value in stats.txt."
                )
            if AttributeError:
                raise AttributeError(
                f"Invalid number for '{field_name}' on line "
                f"{line_number}: {value}. "
                "Check the corresponding value in stats.txt."
            )

class Analysis:
    def all_players(self):
        if not STATS_FILE.exists():
            raise FileNotFoundError(
                "Could not find stats.txt. "
                "Make sure stats.txt and Analysis.py are "
                "in the same folder."
            )

        players = []

        with open(STATS_FILE, "r", encoding="utf-8-sig") as f:
            for number, raw_line in enumerate(f, start=1):
                line = raw_line.strip()
                if not line:
                    continue

                fields = [
                    field.strip()
                    for field in line.split(",")
                ]

                name = fields[0].strip()
                if not name:
                    continue
                values = {}

                for field in fields[1:]:
                    if ":" not in field:
                        # Ignore fragments such as the second half
                        # of a decimal written with a comma.
                        continue

                    label, value = field.split(":", 1)

                    key = " ".join(
                        label.lower().strip().split()
                    )

                    values[key] = value.strip()

                def get_number(
                    *labels,
                    default=0,
                    current_values=values,
                    line_number=number,
                    player_name=name,
                ):
                    for label in labels:
                        if not label:
                            continue
                        else:
                            key = " ".join(
                                label.lower().strip().split()
                            )

                        if key in current_values:
                            return Player._number(
                                current_values[key],
                                label,
                                line_number
                            )
                        else:
                            raise ValueError(
                                f"Missing '{label}' for player "
                                f"'{player_name}' on line {line_number}. "
                                "Check the corresponding value in stats.txt."
                            )
                    return default

                player = Player(
                    name=name,
                    number=get_number("Number"),
                    managers=get_number("Managers"),
                    players=get_number("Players"),
                    players_goals_conceded_while_playing=get_number("Players Goals Conceded While Playing"),
                    players_goals_conceded_while_playing_rate=get_number("Players Goals Conceded While Playing Rate"),
                    goalkeepers=get_number("Goalkeepers"),
                    goalkeepers_goals_conceded=get_number("Goalkeepers Goals Conceded"),
                    goalkeepers_goals_conceded_rate=get_number("Goalkeepers Goals Conceded Rate"),
                    goals=get_number("Goals"),
                    goalscorers_ranking=get_number("Goalscorers Ranking"),
                    goal_average_rate=get_number("Goal Average Rate"),
                    best_goal_average_rate_ranking=get_number("Best Goal Average Rate Ranking"),
                    matches=get_number(
                        "Matches played",
                    ),
                    yellow_cards=get_number(
                        "Yellow cards",
                    ),
                    red_cards=get_number(
                        "Red cards",
                    ),
                    minutes=get_number(
                        "Minutes played",
                    ),
                    called_up=get_number(
                        "Called up",
                    ),
                    starting_xi=get_number(
                        "Starting XI",
                    ),
                    substituted_in=get_number(
                        "Substituted In",
                    ),
                    MVP_awards=get_number(
                        "MVP Awards",
                    ),
                    global_ratings=get_number(
                        "Global Ratings"
                    ),
                    global_ratings_ranking=get_number(
                        "Global Ratings Ranking",
                    ),
                )

                players.append(player)

        for player in players:
            if player.global_ranking < 0:
                raise ValueError(
                    f"Invalid global ranking for player '{player.name}': "
                    f"{player.global_ranking}. "
                    "Global ranking must be a non-negative integer between 0 and 10."
                )

        if not players:
            raise ValueError(
                "No player records were found in stats.txt. "
                "Check the file format."
            )

        return players

    def display_ranking(
        self,
        title,
        attribute,
        label,
        decimal_places=0,
    ):
        print(f"\n===== {title} =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        def get_value(player):
            value = getattr(player, attribute)
            return value() if callable(value) else value

        ranking = [
            player
            for player in players
            if get_value(player) > 0
        ]

        ranking.sort(
            key=get_value,
            reverse=True,
        )

        if not ranking:
            print(f"No {label} recorded yet.")
            return

        for player in ranking:
            value = f"{get_value(player):.{decimal_places}f}"
            print(f"{player.name} - {value} {label}")

    def display_players_names(self):
        print("\n===== PLAYERS NAMES =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            print(player.name)

    def display_players_numbers(self):
        print("\n===== PLAYERS NUMBERS =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.number is not None:
                print(f"{player.name} - Number: {player.number}")        

    def display_managers(self):
        print("\n===== MANAGERS =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        managers = set()
        for player in players:
            managers.update(player.managers)

        for manager in managers:
            print(manager)

    def display_players(self):
        print("\n===== PLAYERS =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            print(player.name)

    def display_players_goals_conceded_while_playing(self):
        print("\n===== PLAYERS GOALS CONCEDED WHILE PLAYING =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.goals_conceded_while_playing > 0:
                print(f"{player.name} - Goals Conceded While Playing: {player.goals_conceded_while_playing}")

    def display_players_goals_conceded_while_playing_rate(self):
        print("\n===== PLAYERS GOALS CONCEDED WHILE PLAYING RATE =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.goals_conceded_while_playing > 0 and player.matches > 0:
                rate = player.goals_conceded_while_playing / player.matches
                print(f"{player.name} - Goals Conceded While Playing Rate: {rate:.2f} per match")

    def display_goalkeepers(self):
        print("\n===== GOALKEEPERS =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.name in player.goalkeepers:
                print(player.name)
    def display_goalkeepers_goals_conceded(self):
        print("\n===== GOALKEEPERS GOALS CONCEDED =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.name in player.goalkeepers and player.goals_conceded > 0:
                print(f"{player.name} - Goals Conceded: {player.goals_conceded}")
    def display_goalkeepers_goals_conceded_rate(self):
        print("\n===== GOALKEEPERS GOALS CONCEDED RATE =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.name in player.goalkeepers and player.matches > 0:
                rate = player.goals_conceded / player.matches
                print(f"{player.name} - Goals Conceded Rate: {rate:.2f} per match")
    
    def display_players_goals(self):
        print("\n===== PLAYERS GOALS =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.goals > 0:
                print(f"{player.name} - Goals: {player.goals}")
    def display_goalscorers_ranking(self):
        self.display_ranking("GOALSCORERS RANKING", "goals", "goals")
    def display_goal_average_rate(self):
        self.display_ranking("GOAL AVERAGE RATE", "goal_average_rate", "goals per match", 2)
    def display_best_goal_average_ranking(self):
        self.display_ranking("BEST GOAL AVERAGE RANKING", "best_goal_average_rate_ranking", "goals per match", 2)
    def display_most_matches_played_ranking(self):
        self.display_ranking("MOST MATCHES PLAYED", "matches", "matches played")
    def display_most_yellow_cards_ranking(self):
        self.display_ranking("MOST YELLOW CARDS", "yellow_cards", "yellow cards")
    def display_most_red_cards_ranking(self):
        self.display_ranking("MOST RED CARDS", "red_cards", "red cards")
    def display_most_minutes_played_ranking(self):
        self.display_ranking("MOST MINUTES PLAYED", "minutes", "minutes")
    def display_called_up_ranking(self):
        self.display_ranking("CALLED UP", "called_up", "call-ups")
    def display_starting_xi_ranking(self):
        self.display_ranking("STARTING XI", "starting_xi", "starting appearances")
    def display_substituted_in_ranking(self):
        self.display_ranking("SUBSTITUTED IN", "substituted_in", "substitute appearances")
    def display_MVP_awards_ranking(self):
        self.display_ranking("MVP AWARDS", "MVP_awards", "MVP awards")
    def display_players_global_ratings(self):
        print("\n===== PLAYERS GLOBAL RATINGS =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        for player in players:
            if player.number is not None:
                rating = (((player.goals + player.matches + player.minutes + player.called_up + player.starting_xi + player.MVP_awards) - (player.yellow_cards + player.red_cards + player.substituted_in)) / 10)
        
            print(
                f"{player.name} - Global Ratings: {rating:.2f}"
            )

    def display_players_global_ratings_ranking(self):
        print("\n===== PLAYERS GLOBAL RATINGS RANKING =====")

        try:
            players = self.all_players()

        except (FileNotFoundError, ValueError) as e:
            print(f"Error: {e}")
            return

        if not players:
            print("No player records found.")
            return

        def calculate_rating(player):
            positive_stats = (
                player.goals
                + player.matches
                + player.minutes
                + player.called_up
                + player.starting_xi
                + player.MVP_awards
            )
            negative_stats = (
                player.yellow_cards
                + player.red_cards
                + player.substituted_in
            )
            return (positive_stats - negative_stats) / 10

        players.sort(key=calculate_rating, reverse=True)
        previous_rating = None
        rank = 0

        for position, player in enumerate(players, start=1):
            rating = calculate_rating(player)
            if rating != previous_rating:
                rank = position
                previous_rating = rating

            print(f"{rank}. {player.name} - Global Ratings: {rating:.2f}")


def update_all_player_data(user_input="Update all player data"):
    user_input = input("Enter a player name in order to be able to update their data or delete their record: ")
    players = Analysis().all_players()
    if not players:
        print("No player records found.")
        return
    if user_input == "":
        print("No player name entered.")
        return
    if user_input not in [player.name for player in players]:
        print(f"No player found with the name '{user_input}'.")
        return
    if user_input in [player.name for player in players]:
        player = next(player for player in players if player.name == user_input)
        print(f"Options for {player.name}:1. Update Player Data, 2. Delete Player Record")
        user_second_input = input("Enter your choice: ")
        if user_second_input == "1":
            player.name = input(f"Enter new name for {player.name} (current: {player.name}): ") or player.name
            player.number = int(input(f"Enter new number for {player.name} (current: {player.number}): ") or player.number)
            player.managers = input(f"Enter new managers for {player.name} (current: {', '.join(player.managers)}): ")
            player.players = input(f"Enter new players for {player.name} (current: {', '.join(player.players)}): ")
            player.players_goals_conceded_while_playing = int(input(f"Enter new players goals conceded while playing for {player.name} (current: {player.players_goals_conceded_while_playing}): ") or player.players_goals_conceded_while_playing)
            player.players_goals_conceded_while_playing_average_rate = float(input(f"Enter new players goals conceded while playing average rate for {player.name} (current: {player.players_goals_conceded_while_playing_average_rate():.2f}): ") or player.players_goals_conceded_while_playing_average_rate())
            player.goalkeepers = input(f"Enter new goalkeepers for {player.name} (current: {', '.join(player.goalkeepers)}): ")
            player.goals_conceded = int(input(f"Enter new goals conceded for {player.name} (current: {player.goals_conceded}): ") or player.goals_conceded)
            player.goals_conceded_while_playing_average_rate = float(input(f"Enter new goals conceded while playing average rate for {player.name} (current: {player.goals_conceded_while_playing_average_rate():.2f}): ") or player.goals_conceded_while_playing_average_rate())
            player.goals = int(input(f"Enter new goals for {player.name} (current: {player.goals}): ") or player.goals)
            player.goalscorers_ranking = int(input(f"Enter new goalscorers ranking for {player.name} (current: {player.goalscorers_ranking}): ") or player.goalscorers_ranking)
            player._goal_average_rate = float(input(f"Enter new goal average rate for {player.name} (current: {player.goal_average_rate():.2f}): ") or player.goal_average_rate())
            player.best_goal_average_rate_ranking = float(input(f"Enter new best goal average rate for {player.name} (current: {player.best_goal_average_rate():.2f}): ") or player.best_goal_average_rate())
            player.matches = int(input(f"Enter new matches played for {player.name} (current: {player.matches}): ") or player.matches)
            player.yellow_cards = int(input(f"Enter new yellow cards for {player.name} (current: {player.yellow_cards}): ") or player.yellow_cards)
            player.red_cards = int(input(f"Enter new red cards for {player.name} (current: {player.red_cards}): ") or player.red_cards)
            player.minutes = int(input(f"Enter new minutes played for {player.name} (current: {player.minutes}): ") or player.minutes)
            player.called_up = int(input(f"Enter new called up for {player.name} (current: {player.called_up}): ") or player.called_up)
            player.starting_xi = int(input(f"Enter new starting XI for {player.name} (current: {player.starting_xi}): ") or player.starting_xi)
            player.substituted_in = int(input(f"Enter new substituted in for {player.name} (current: {player.substituted_in}): ") or player.substituted_in)
            player.MVP_awards = int(input(f"Enter new MVP awards for {player.name} (current: {player.MVP_awards}): ") or player.MVP_awards)
            player.global_ratings = int(input(f"Enter new global ratings for {player.name} (current: {player.global_ratings}): ") or player.global_ratings)
            player.global_ratings_ranking = int(input(f"Enter new global ratings ranking for {player.name} (current: {player.global_ratings_ranking}): ") or player.global_ratings_ranking)
            print(f"{player.name}'s data has been updated.")
        elif user_second_input == "2":
            players.remove(player)
            print(f"{player.name}'s record has been deleted.")
user_input = ()
if user_input == "Update all player data":
    "Update all player data"
    
# Entry point logic moved to main.py for better maintainability.

def menu(user_input="menu"):
    analysis = Analysis()
    if user_input == "menu":
        user_input = input("Enter a player name in order to be able to view their data or delete their record: ")
    players = analysis.all_players()
    if not players:
        print("No player records found.")
        return
    if user_input == "":
        print("No player name entered.")
        return
    if user_input not in [player.name for player in players]:
        print(f"No player found with the name '{user_input}'.")
        return
    if user_input in [player.name for player in players]:
        player = [player for player in players if player.name == user_input][0]
        print(f"Options for {player.name}:1. View Player Data, 2.Delete Player Record")
        user_second_input = input("Enter your choice: ")
        if user_second_input == "1":
            print(f"Player Data for {player.name}:")
            print(f"Name: {player.name}")
            print(f"Number: {player.number}")
            print(f"Managers: {', '.join(player.managers)}")
            print(f"Players: {', '.join(player.players)}")
            print(f"Players goals conceded while playing: {player.goals_conceded_while_playing}")
            print(f"Players goals conceded while playing average rate: {player.goals_conceded_average_rate():.2f} per match")
            print(f"Goalkeepers: {', '.join(player.goalkeepers)}")
            print(f"Goalkeepers goals conceded: {player.goals_conceded}")
            print(f"Goalkeepers goals conceded average rate: {player.goals_conceded_average_rate():.2f} per match")
            print(f"Goals: {player.goals}")
            print(f"Goalscorers Ranking: {player.goalscorers_ranking}")
            print(f"Goal Average Rate: {player.goal_average_rate():.2f} per match")
            print(f"Best Goal Average Rate Ranking: {player.best_goal_average_rate():.2f} per match")
            print(f"Matches Played: {player.matches}")
            print(f"Yellow Cards: {player.yellow_cards}")
            print(f"Red Cards: {player.red_cards}")
            print(f"Minutes Played: {player.minutes}")
            print(f"Called Up: {player.called_up}")
            print(f"Starting XI: {player.starting_xi}")
            print(f"Substituted In: {player.substituted_in}")
            print(f"MVP Awards: {player.MVP_awards}")
            print(f"Global Ratings: {player.global_ratings}")
            print(f"Global Ratings Ranking: {player.global_rankings}")
        if user_second_input == "2":
            players.remove(player)
            print(f"{player.name}'s record has been deleted.")

    while True:
        print("\n===== PLAYER STATS MENU =====")
        print("Select an option:")
        print("1. Display Players Names")
        print("2. Display Players Numbers")
        print("3. Display Managers")
        print("4. Display Players")
        print("5. Display Players Goals Conceded While Playing")
        print("6. Display Players Goals Conceded While Playing Average Rate")
        print("7. Display Goalkeepers")
        print("8. Display Goalkeepers Goals Conceded")
        print("9. Display Goalkeepers Goals Conceded Average Rate")
        print("10. Display Players Goals")
        print("11. Display Goalscorers Ranking")
        print("12. Display Goal Average Rate")
        print("13. Display Best Goal Average Ranking")
        print("14. Display Most Matches Played Ranking")
        print("15. Display Most Yellow Cards Ranking")
        print("16. Display Most Red Cards Ranking")
        print("17. Display Most Minutes Played Ranking")
        print("18. Display Called Up Ranking")
        print("19. Display Starting XI Ranking")
        print("20. Display Substituted In Ranking")
        print("21. Display MVP Awards Ranking")
        print("22. Display Players Global Ratings")
        print("23. Display Players Global Ratings Ranking")
        print("0. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            analysis.display_players_names()
        elif choice == "2":
            analysis.display_players_numbers()
        elif choice == "3":
            analysis.display_managers()
        elif choice == "4":
            analysis.display_players()
        elif choice == "5":
            analysis.display_players_goals_conceded_while_playing()
        elif choice == "6":
            analysis.display_players_goals_conceded_while_playing_average_rate()
        elif choice == "7":
            analysis.display_goalkeepers()
        elif choice == "8":
            analysis.display_goalkeepers_goals_conceded()
        elif choice == "9":
            analysis.display_goalkeepers_goals_conceded_average_rate()
        elif choice == "10":
            analysis.display_players_goals()
        elif choice == "11":
            analysis.display_goalscorers_ranking()
        elif choice == "12":
            analysis.display_goal_average_rate()
        elif choice == "13":
            analysis.display_best_goal_average_ranking()
        elif choice == "14":
            analysis.display_most_matches_played_ranking()
        elif choice == "15":
            analysis.display_most_yellow_cards_ranking()
        elif choice == "16":
            analysis.display_most_red_cards_ranking()
        elif choice == "17":
            analysis.display_most_minutes_played_ranking()
        elif choice == "18":
            analysis.display_called_up_ranking()
        elif choice == "19":
            analysis.display_starting_xi_ranking()
        elif choice == "20":
            analysis.display_substituted_in_ranking()
        elif choice == "21":
            analysis.display_MVP_awards_ranking()
        elif choice == "22":
            analysis.display_players_global_ratings()
        elif choice == "23":
            analysis.display_players_global_ratings_ranking()
        elif choice == "0":
            print("Exiting menu.")
            break
        else:
            print("Invalid choice. Please try again.")
user_input = []
if user_input == "menu":
    "menu"