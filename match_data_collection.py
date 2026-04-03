import json
import time
import base64
import requests
import datetime
import numpy as np
import pandas as pd
import cryptography.hazmat.backends
import cryptography.hazmat.primitives.ciphers
import cryptography.hazmat.primitives.ciphers.algorithms
import cryptography.hazmat.primitives.ciphers.modes
import cryptography.hazmat.primitives.padding

from lxml import html


def formatDate(t):
    """
    Returns a formatted form of the 'lastModified' key from the encrypted data object.
    """

    t_tstamp = datetime.datetime.utcfromtimestamp(t / 1000)
    n = t_tstamp.day
    r = int(str(n if n >= 10 else "0" + str(n))[::-1])
    i = t_tstamp.year
    a = int(str(i)[::-1])
    o = (
        np.base_repr(int(str(t), base=16), 36).lower()
        + np.base_repr((i + a) * (n + r), 24).lower()
    )
    s = len(o)
    if s < 14:
        o += "0" * (14 - s)
    elif s > 14:
        o = o[:14]
    return "#" + o + "$"


def decode(data):
    """
    Decrypting algorithm for encrypted ATP match statistics data.

    Credit: Github/Stackoverflow user Gabjauf
    """
    e = formatDate(data["lastModified"])
    n = e.encode()
    r = e.upper().encode()
    cipher = cryptography.hazmat.primitives.ciphers.Cipher(
        cryptography.hazmat.primitives.ciphers.algorithms.AES(n),
        cryptography.hazmat.primitives.ciphers.modes.CBC(r),
        backend=cryptography.hazmat.backends.default_backend(),
    )
    decryptor = cipher.decryptor()
    i = decryptor.update(base64.b64decode(data["response"])) + decryptor.finalize()
    unpadder = cryptography.hazmat.primitives.padding.PKCS7(128).unpadder()
    # return json.loads(unpadder.update(i) + unpadder.finalize().decode('utf-8'))
    return json.loads(i.decode("utf-8").replace(i.decode("utf-8")[-1], ""))


def build_url_list(csv):
    """
    Returns a list of dictionaries containing urls for the ATPTour api endpoint for our data.
    """
    df = pd.read_csv(csv)

    tourneys = list(df["tourney_id"])
    tourney_dates = [i.split("-")[0] for i in tourneys]
    tourney_ids = [i.split("-")[1] for i in tourneys]
    matches = list(df["match_num"].apply(lambda x: str(int(x))))

    if len(tourney_ids) != len(tourney_dates) or len(tourney_ids) != len(matches):
        print("build_url_list tournament id, date, or match list don't match in length")
        quit()

    BASE = "https://itp-atp-sls.infosys-platforms.com/static/prod/stats-plus"

    urls = [
        {
            f"{date}_{tid}_{match}": f"{BASE}/{date}/{tid}/MS{match.zfill(3)}/keystats.json"
        }
        for date, tid, match in zip(tourney_dates, tourney_ids, matches)
    ]

    return urls


# Get the urls
urls = build_url_list("match_data/combined_data.csv")

# Loop through all of them
for i in urls:

    # Get the url from the dictionary
    url = list(i.values())[0]

    r = requests.get(url)

    # Make sure response 200
    if r.status_code != 200:
        print(f"{url} got {r.status_code}")
        continue

    # Make sure it contains data. Some data doesn't exist or something
    try:
        infosys_data = r.json()
    except Exception as e:
        print(f"{url} threw {e}")
        continue

    # Decode da data
    data = decode(infosys_data)

    # Get the relavent information needed to save the data. Match num, year, and tournament
    file = list(i.keys())[0]

    filename = f"match_data/json_data/{file}.json"

    with open(filename, "w") as json_file:
        json.dump(data, json_file, indent=4)

    # Yurrrr data is saved fr fr
    print(f"File saved to: {filename}")

    time.sleep(2)

# Other stuff for later maybe. Lowkey would be sick to get data from court vision and rally analysis. Da oligarchy overloards keeps giving me 404 the second I try and scrape it doe

# Hawkeye Structure
# year = "2023"
# tournament = "580"
# match = "127"
# url = f"https://www.atptour.com/-/Hawkeye/MatchStats/Complete/{year}/{tournament}/ms{match}"

# Key Stats
# url = "https://itp-atp-sls.infosys-platforms.com/static/prod/stats-plus/2026/404/MS020/keystats.json"

# Service Stats Leaderboard
# url = "https://www.atptour.com/en/-/www/StatsLeaderboard/serve/52week/all/all/false?v=1"

url = "https://www.atptour.com/en/-/www/activity/sgl/s0ag/?v=1"  # Jannik Sinner
url = "https://www.atptour.com/en/-/www/activity/sgl/a0e2/?v=1"  # Carlos Alcaraz
url = "https://www.atptour.com/en/-/www/activity/sgl/d643/?v=1"  # Novak Djokovic
