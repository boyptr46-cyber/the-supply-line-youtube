#!/usr/bin/env python3
"""Resumable YouTube Data API v3 uploader for video, metadata, and custom thumbnail."""
import os
import json
import argparse
import urllib.request
import urllib.parse


def get_access_token():
    cid = os.environ["YOUTUBE_CLIENT_ID"].strip()
    csec = os.environ["YOUTUBE_CLIENT_SECRET_RAW"].strip()
    rt = os.environ["YOUTUBE_REFRESH_TOKEN_RAW"].strip()
    req = urllib.request.Request(
        "https://oauth2.googleapis.com/token",
        data=urllib.parse.urlencode({
            "client_id": cid,
            "client_secret": csec,
            "refresh_token": rt,
            "grant_type": "refresh_token",
        }).encode(),
        method="POST",
    )
    return json.loads(urllib.request.urlopen(req, timeout=20).read())["access_token"]


def main():
    parser = argparse.ArgumentParser(description="Upload video + thumbnail to YouTube")
    parser.add_argument("video_mp4", help="Path to final 1080p MP4")
    parser.add_argument("metadata_json", help="Path to YouTube snippet/status JSON")
    parser.add_argument("--thumbnail", help="Optional path to 1280x720 JPG thumbnail")
    args = parser.parse_args()

    at = get_access_token()
    with open(args.metadata_json, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    fsize = os.path.getsize(args.video_mp4)
    init_req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        data=json.dumps(metadata).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {at}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(fsize),
            "X-Upload-Content-Type": "video/mp4",
        },
        method="POST",
    )
    with urllib.request.urlopen(init_req, timeout=30) as resp:
        upload_url = resp.headers["Location"]

    chunk = 16 * 1024 * 1024
    video_id = None
    with open(args.video_mp4, "rb") as vf:
        offset = 0
        while offset < fsize:
            data = vf.read(chunk)
            end = offset + len(data) - 1
            req = urllib.request.Request(
                upload_url,
                data=data,
                headers={
                    "Authorization": f"Bearer {at}",
                    "Content-Type": "video/mp4",
                    "Content-Length": str(len(data)),
                    "Content-Range": f"bytes {offset}-{end}/{fsize}",
                },
                method="PUT",
            )
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    video_id = json.loads(r.read()).get("id")
                    print(f"UPLOAD COMPLETE! Video ID: {video_id}")
            except urllib.error.HTTPError as e:
                if e.code == 308:
                    offset = end + 1
                else:
                    raise
            else:
                break

    if args.thumbnail and video_id:
        with open(args.thumbnail, "rb") as tf:
            tdata = tf.read()
        t_req = urllib.request.Request(
            f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media",
            data=tdata,
            headers={"Authorization": f"Bearer {at}", "Content-Type": "image/jpeg"},
            method="POST",
        )
        urllib.request.urlopen(t_req, timeout=30)
        print("THUMBNAIL UPLOADED: OK")

    print(f"STUDIO URL: https://studio.youtube.com/video/{video_id}/edit")


if __name__ == "__main__":
    main()
