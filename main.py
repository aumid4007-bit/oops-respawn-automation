import os
import random
import asyncio
from pathlib import Path

import edge_tts
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    CompositeVideoClip,
)

VOICE = "en-US-AriaNeural"
DURATION = 35

SCRIPTS = [
    "Okay, this game is already testing my patience. "
    "I had one simple mission: survive. And somehow, "
    "I turned it into a complete disaster. Wait, wait! "
    "I can still save this. Nope. Absolutely not. "
    "That was embarrassing. Let's pretend nobody saw that!",

    "I swear I had a plan. A very good plan, actually. "
    "Then this game happened. Why is everything attacking me? "
    "I'm trying my best here! Okay, stay calm. "
    "One more move and we might actually win. "
    "Oh no! I knew that was going to happen!",

    "Welcome back to another episode of me making "
    "questionable decisions. Everything was going perfectly. "
    "Well, almost perfectly. Look at that! "
    "I definitely meant to do that. Totally planned. "
    "Okay, let's try that again before anyone notices!"
]


async def make_voice(text, output):
    tts = edge_tts.Communicate(
        text,
        VOICE,
        rate="+8%"
    )
    await tts.save(output)


def main():
    folder = Path("assets/gameplay")
    output = Path("output")
    output.mkdir(exist_ok=True)

    videos = list(folder.glob("*.mp4"))

    if not videos:
        print("Add your own gameplay MP4 to assets/gameplay")
        return

    source = random.choice(videos)
    script = random.choice(SCRIPTS)

    voice_file = "voice.mp3"
    result_file = output / "oops_respawn_short.mp4"

    print("Creating female English voice...")
    asyncio.run(make_voice(script, voice_file))

    video = VideoFileClip(str(source))
    voice = AudioFileClip(voice_file)

    duration = min(DURATION, video.duration, voice.duration)

    video = video.subclip(0, duration)

    # Vertical 9:16 format
    video = video.resize(height=1920)

    if video.w > 1080:
        video = video.crop(
            x_center=video.w / 2,
            width=1080
        )

    if video.h > 1920:
        video = video.crop(
            y_center=video.h / 2,
            height=1920
        )

    voice = voice.subclip(0, duration)

    final = video.set_audio(voice)

    print("Rendering YouTube Short...")
    final.write_videofile(
        str(result_file),
        fps=30,
        codec="libx264",
        audio_codec="aac"
    )

    video.close()
    voice.close()
    final.close()

    print("DONE:", result_file)


if __name__ == "__main__":
    main()
