import pandas as pd


def read_analyze(path, title):

    df = pd.read_csv(path)
    df["times"] = df["timestamp_seconds"] - df["timestamp_seconds"].shift(1)
    df = df[df.times <= 4.0]
    print(title)
    print(df)
    print(f"Mean time for {title}: {df["times"].mean():.2f}")


read_analyze("/home/bread/Coding/Tennis/output/timestamps_illona.csv", "Illona")
read_analyze("/home/bread/Coding/Tennis/output/timestamps_kobus.csv", "Kobus")
read_analyze("/home/bread/Coding/Tennis/output/timestamps_sinner_sweeny.csv", "Pro")

# pro_df = pd.read_csv("/home/bread/Coding/Tennis/output/timestamps_sinner_sweeny.csv")
# df = pd.read_csv("/home/bread/Coding/Tennis/output/timestamps_kobus.csv")

# pro_df["times"] = pro_df["timestamp_seconds"] - pro_df["timestamp_seconds"].shift(1)
# df["times"] = df["timestamp_seconds"] - df["timestamp_seconds"].shift(1)

# print("Pro Times")
# print(pro_df)
# print(f"Pro Mean Time {pro_df["times"].mean()}")

# print("Our Times")
# print(df)
# print(f"Our Mean Time {df["times"].mean()}")