import json
import os

import matplotlib.pyplot as plt
import pandas as pd

# pd.set_option('display.max_rows', None)


class PlayerData:
    def __init__(self, winner, json_data, pandas_data, player):
        self.winner = winner
        self.json_data = json_data
        self.games_played = pandas_data["score"]

        self.player = player

    def parse_data(self):
        self.serve_rating = [
            "serve_rating",
            self.json_data["setStats"]["set0"][0][self.player],
        ]
        self.aces = ["aces", self.json_data["setStats"]["set0"][1][self.player]]
        self.double_faults = [
            "double_faults",
            self.json_data["setStats"]["set0"][2][self.player],
        ]
        self.first_serve = [
            "first_serve",
            self.json_data["setStats"]["set0"][3][self.player],
        ]
        self.first_srv_pts_won = [
            "first_srv_pts_won",
            self.json_data["setStats"]["set0"][4][self.player],
        ]
        self.first_srv_pts_won = [
            "first_srv_pts_won",
            self.json_data["setStats"]["set0"][5][self.player],
        ]
        self.break_points_saved = [
            "break_points_saved",
            self.json_data["setStats"]["set0"][6][self.player],
        ]
        self.service_games_played = [
            "service_games_played",
            self.json_data["setStats"]["set0"][7][self.player],
        ]
        self.return_rating = [
            "return_rating",
            self.json_data["setStats"]["set0"][8][self.player],
        ]
        self.first_return_pts_won = [
            "first_return_pts_won",
            self.json_data["setStats"]["set0"][9][self.player],
        ]
        self.second_return_pts_won = [
            "second_return_pts_won",
            self.json_data["setStats"]["set0"][10][self.player],
        ]
        self.break_points_converted = [
            "break_points_converted",
            self.json_data["setStats"]["set0"][11][self.player],
        ]
        self.return_games_played = [
            "return_games_played",
            self.json_data["setStats"]["set0"][12][self.player],
        ]
        self.net_points_won = [
            "net_points_won",
            self.json_data["setStats"]["set0"][13][self.player],
        ]
        self.winners = ["winners", self.json_data["setStats"]["set0"][14][self.player]]
        self.unforced_errors = [
            "unforced_errors",
            self.json_data["setStats"]["set0"][15][self.player],
        ]
        self.service_points_won = [
            "service_points_won",
            self.json_data["setStats"]["set0"][16][self.player],
        ]
        self.return_points_won = [
            "return_points_won",
            self.json_data["setStats"]["set0"][17][self.player],
        ]
        self.total_points_won = [
            "total_points_won",
            self.json_data["setStats"]["set0"][18][self.player],
        ]
        self.max_serve_speed = [
            "max_serve_speed",
            self.json_data["setStats"]["set0"][19][self.player],
        ]
        self.average_first_speed = [
            "average_first_speed",
            self.json_data["setStats"]["set0"][20][self.player],
        ]
        self.average_second_speed = [
            "average_second_speed",
            self.json_data["setStats"]["set0"][21][self.player],
        ]

    def validate_data(self):
        pass


def combine_json(folder_path, original_data):
    dir_list = os.listdir(folder_path)

    df = pd.read_csv(original_data)

    df.drop(
        [
            "w_ace",
            "w_df",
            "w_svpt",
            "w_1stIn",
            "w_1stWon",
            "w_2ndWon",
            "w_SvGms",
            "w_bpSaved",
            "w_bpFaced",
            "l_ace",
            "l_df",
            "l_svpt",
            "l_1stIn",
            "l_1stWon",
            "l_2ndWon",
            "l_SvGms",
            "l_bpSaved",
            "l_bpFaced",
        ],
        axis=1,
        inplace=True,
    )

    for file in dir_list:
        file_path = os.path.join(folder_path, file)

        with open(file_path, "r") as json_data:
            data = json.load(json_data)

        match_info = file.split(".")[0]
        year = match_info.split("_")[0]
        tournament = match_info.split("_")[1]
        match = float(match_info.split("_")[2])

        tourney_id = f"{year}-{tournament}"

        row = df[(df["tourney_id"] == tourney_id) & (df["match_num"] == match)]

        player1_name = (
            data["players"][0]["player1FirstName"]
            + " "
            + (data["players"][0]["player1LastName"]).title()
        )
        player2_name = (
            data["players"][1]["player1FirstName"]
            + " "
            + (data["players"][1]["player1LastName"]).title()
        )

        first_serve = data["setStats"]["set0"][3]["player1"]

        player_data1 = PlayerData("True", data, "player1", player1_name)
        player_data2 = PlayerData("True", data, "player2", player2_name)

        print(first_serve)

        # print(row["loser_name"].item() == player2_name)

        quit()

    pass


combine_json("match_data/json_data", "match_data/combined_data.csv")


data = ["w_SrvRating", "w_Aces", "w_DF", ""]

# df = pd.read_csv('match_data/atp_matches_2024.csv') #.dropna(subset = ['w_svpt'], inplace=True)

# first_serve_wl_ratio = 100 - ((df['l_1stWon']/df['w_1stWon']).mean() * 100)

# print(f"{first_serve_wl_ratio:.2f}%")
