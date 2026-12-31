
import pandas as pd
import yt_dlp
from pathlib import Path

# CSV file ka naam
CSV_FILE = r"C:\Users\laptop\Desktop\Fast_Api\instagram_comedy_links.csv"

# Download folder
DOWNLOAD_FOLDER = Path("downloads")
DOWNLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

# CSV read karo (header nahi hai)
df = pd.read_csv(
    CSV_FILE,
    header=None,
    encoding="utf-8-sig"
)

# Ek-ek Instagram URL download karo
for index, row in df.iterrows():

    url = str(row.iloc[0]).strip()

    # Empty URL skip karo
    if not url or url.lower() == "nan":
        continue

    print(f"\nDownloading {index + 1}: {url}")

    options = {
        "outtmpl": str(
            DOWNLOAD_FOLDER / f"reel_{index + 1}.%(ext)s"
        ),
        "format": "best",
        "noplaylist": True,
        "retries": 3,
        "ignoreerrors": False
    }

    try:
        with yt_dlp.YoutubeDL(options) as downloader:
            downloader.download([url])

        print(f"Successfully downloaded: {index + 1}")

    except Exception as error:
        print(f"Download failed: {url}")
        print("Error:", error)

print("\nAll Instagram links processed!")
