#!/usr/bin/env python3
"""Generate full documentary voice-over via Fish Audio API using a trained voice clone."""
import os
import sys
import time
import json
import argparse
import urllib.request
import subprocess

DEFAULT_REF_ID = "a6608bde39ae462394702d55a5e8b961"  # Suara Saya


def main():
    parser = argparse.ArgumentParser(description="Generate VO via Fish Audio API")
    parser.add_argument("script_txt", help="Path to clean narration text file")
    parser.add_argument("out_mp3", help="Output merged MP3 path")
    parser.add_argument("--ref-id", default=DEFAULT_REF_ID, help="Fish Audio reference_id")
    parser.add_argument("--model", default="s2.1-pro-free", help="Fish Audio model header")
    args = parser.parse_args()

    api_key = os.environ["FISH_AUDIO_API_KEY"].strip()
    work_dir = os.path.join(os.path.dirname(os.path.abspath(args.out_mp3)), "chunks")
    os.makedirs(work_dir, exist_ok=True)

    with open(args.script_txt, "r", encoding="utf-8") as f:
        paras = [p.strip() for p in f.read().split("\n\n") if p.strip()]

    chunks, buf, wc = [], [], 0
    for p in paras:
        pw = len(p.split())
        if wc + pw > 130 and buf:
            chunks.append(" ".join(buf))
            buf, wc = [p], pw
        else:
            buf.append(p)
            wc += pw
    if buf:
        chunks.append(" ".join(buf))

    chunk_files = []
    for idx, text in enumerate(chunks, 1):
        out_p = os.path.join(work_dir, f"chunk_{idx:03d}.mp3")
        if os.path.exists(out_p) and os.path.getsize(out_p) > 5000:
            chunk_files.append(out_p)
            continue
        payload = json.dumps({
            "text": text,
            "reference_id": args.ref_id,
            "format": "mp3",
            "mp3_bitrate": 192,
        }).encode("utf-8")
        for attempt in range(4):
            try:
                req = urllib.request.Request(
                    "https://api.fish.audio/v1/tts",
                    data=payload,
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json",
                        "model": args.model,
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=90) as r:
                    audio = r.read()
                if len(audio) > 5000:
                    with open(out_p, "wb") as f:
                        f.write(audio)
                    print(f"Chunk {idx:02d}/{len(chunks)} OK")
                    chunk_files.append(out_p)
                    break
            except Exception as e:
                print(f"Chunk {idx:02d} retry {attempt + 1}: {e}")
                time.sleep(3 * (attempt + 1))
        else:
            raise RuntimeError(f"Failed chunk {idx}")
        time.sleep(0.8)

    sil = os.path.join(work_dir, "sil_350ms.mp3")
    subprocess.check_call(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.35", "-q:a", "4", sil],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    concat_txt = os.path.join(work_dir, "concat.txt")
    with open(concat_txt, "w") as f:
        for i, cf in enumerate(chunk_files):
            f.write(f"file '{cf}'\n")
            if i < len(chunk_files) - 1:
                f.write(f"file '{sil}'\n")

    subprocess.check_call(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "44100", args.out_mp3,
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    print(f"VO READY: {args.out_mp3}")


if __name__ == "__main__":
    main()
