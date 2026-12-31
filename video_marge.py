
import subprocess
import json
import shutil
from pathlib import Path

INPUT_FOLDER = Path(
    r"C:\Users\laptop\Desktop\Fast_Api\downloads"
)

TEMP_FOLDER = Path("temp")
OUTPUT_FOLDER = Path("output")

OUTPUT_FILE = OUTPUT_FOLDER / "final_comedy_video.mp4"

SUPPORTED_FORMATS = [
    ".mp4",
    ".mov",
    ".mkv",
    ".avi",
    ".webm"
]

# Instagram Reels / YouTube Shorts resolution
WIDTH = 1080
HEIGHT = 1920
FPS = 30


def run_command(command):

    result = subprocess.run(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr[-3000:])

    return result.stdout


def check_ffmpeg():

    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg is not installed!")

    if not shutil.which("ffprobe"):
        raise RuntimeError("FFprobe is not installed!")


def get_audio_status(video):

    command = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "a:0",
        "-show_entries", "stream=codec_type",
        "-of", "json",
        str(video)
    ]

    data = json.loads(run_command(command))

    return len(data.get("streams", [])) > 0


def process_video(video, output):

    has_audio = get_audio_status(video)

    command = [
        "ffmpeg",
        "-y",
        "-i", str(video)
    ]

    if not has_audio:

        command += [
            "-f", "lavfi",
            "-i",
            "anullsrc=channel_layout=stereo:sample_rate=44100"
        ]

    # Vertical 9:16 video processing
    video_filter = (
        f"scale={WIDTH}:{HEIGHT}:"
        "force_original_aspect_ratio=decrease,"
        f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:color=black,"
        f"fps={FPS},"
        "setsar=1,"
        "format=yuv420p"
    )

    command += [
        "-map", "0:v:0",

        "-map",
        "0:a:0" if has_audio else "1:a:0",

        "-vf", video_filter,

        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "21",

        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "44100",
        "-ac", "2",

        "-shortest",
        "-movflags", "+faststart",

        str(output)
    ]

    run_command(command)


def merge_videos(segments):

    concat_file = TEMP_FOLDER / "videos.txt"

    with open(
        concat_file,
        "w",
        encoding="utf-8"
    ) as file:

        for segment in segments:

            safe_path = (
                segment.resolve()
                .as_posix()
                .replace("'", "'\\''")
            )

            file.write(
                f"file '{safe_path}'\n"
            )

    command = [
        "ffmpeg",
        "-y",

        "-f", "concat",
        "-safe", "0",

        "-i", str(concat_file),

        "-c", "copy",

        "-movflags", "+faststart",

        str(OUTPUT_FILE)
    ]

    run_command(command)


def main():

    print("=" * 50)
    print("      VERTICAL SHORTS VIDEO MERGER")
    print("=" * 50)

    check_ffmpeg()

    INPUT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    TEMP_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT_FOLDER.mkdir(
        parents=True,
        exist_ok=True
    )

    videos = sorted(
        [
            video
            for video in INPUT_FOLDER.iterdir()
            if video.is_file()
            and video.suffix.lower() in SUPPORTED_FORMATS
        ],
        key=lambda x: x.name.lower()
    )

    if not videos:

        print("\nNo videos found!")
        return

    print(f"\nTotal videos found: {len(videos)}")

    segments = []

    for index, video in enumerate(videos, start=1):

        print(
            f"\nProcessing {index}/{len(videos)}: "
            f"{video.name}"
        )

        output = (
            TEMP_FOLDER /
            f"segment_{index:04d}.mp4"
        )

        try:

            process_video(video, output)

            segments.append(output)

            print("Successfully processed!")

        except Exception as error:

            print("Video skipped:", error)

    if not segments:

        print("\nNo videos could be processed.")
        return

    print("\nMerging all vertical videos...")

    try:

        merge_videos(segments)

        print("\n" + "=" * 50)
        print("VIDEO CREATED SUCCESSFULLY!")
        print("=" * 50)

        print("Total videos:", len(segments))
        print("Resolution: 1080 x 1920")
        print("Ratio: 9:16")
        print("FPS:", FPS)
        print("Output:", OUTPUT_FILE.resolve())

    except Exception as error:

        print("\nMerge failed:", error)


if __name__ == "__main__":

    main()
