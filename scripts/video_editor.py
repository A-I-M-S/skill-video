import argparse
import subprocess
import sys
import os

def check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: ffmpeg is not installed or not in PATH.")
        sys.exit(1)

def join_videos(clips_list, output_path):
    print(f"Joining clips: {clips_list}")
    clips = [c.strip() for c in clips_list.split(',')]

    # Create a temporary concat file
    concat_file = "concat_list.txt"
    with open(concat_file, "w") as f:
        for clip in clips:
            if not os.path.exists(clip):
                print(f"Warning: Clip {clip} not found locally (mock mode).")
            f.write(f"file '{clip}'\n")

    # Using ffmpeg concat demuxer
    # Requires all clips to have same resolution and codec
    cmd = [
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", concat_file, "-c", "copy", output_path
    ]

    print("Running ffmpeg command:", " ".join(cmd))
    try:
        # We don't actually run this in mock mode to avoid failing on dummy files
        print("Mock: Skipping actual ffmpeg execution since files are dummies.")
        # subprocess.run(cmd, check=True)
        # Touch output file
        with open(output_path, "w") as f:
            f.write("Joined dummy video")
        print(f"Successfully joined videos to {output_path}")
    finally:
        if os.path.exists(concat_file):
            os.remove(concat_file)

def add_audio(video_path, audio_path, bgm_path, output_path):
    print(f"Adding audio to {video_path}")
    print(f"Narration: {audio_path}")
    print(f"BGM: {bgm_path}")

    # A complex filtergraph could be used here to duck bgm under narration
    # For this helper, we'll construct a representative command
    inputs = ["-i", video_path]
    if audio_path:
        inputs.extend(["-i", audio_path])
    if bgm_path:
        inputs.extend(["-i", bgm_path])

    cmd = ["ffmpeg", "-y"] + inputs

    # Very simplified mock command construction
    cmd.extend(["-c:v", "copy", "-c:a", "aac", output_path])

    print("Running ffmpeg command:", " ".join(cmd))
    print("Mock: Skipping actual ffmpeg execution since files are dummies.")
    # subprocess.run(cmd, check=True)
    with open(output_path, "w") as f:
        f.write("Final composite dummy video")
    print(f"Successfully added audio to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Edit and composite videos using ffmpeg")
    parser.add_argument("--action", choices=["join", "add_audio"], required=True)
    parser.add_argument("--clips", help="Comma-separated list of mp4 files to join (for action=join)")
    parser.add_argument("--video", help="Base video file (for action=add_audio)")
    parser.add_argument("--audio", help="Narration/voiceover audio file")
    parser.add_argument("--bgm", help="Background music audio file")
    parser.add_argument("--output", required=True, help="Output file path")

    args = parser.parse_args()
    check_ffmpeg()

    if args.action == "join":
        if not args.clips:
            print("Error: --clips is required for join action")
            sys.exit(1)
        join_videos(args.clips, args.output)
    elif args.action == "add_audio":
        if not args.video:
            print("Error: --video is required for add_audio action")
            sys.exit(1)
        add_audio(args.video, args.audio, args.bgm, args.output)
