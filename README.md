# The Supply Line — Automated YouTube Documentary Studio

Repository resmi untuk otomatisasi produksi & publikasi channel YouTube dokumenter berbahasa Inggris **[The Supply Line](https://www.youtube.com/@thesupplylinedoc)** (`@thesupplylinedoc`).

## Arsitektur Pipeline (1 Perintah End-to-End)
1. **Naskah & Storytelling:** Naskah dokumenter berbahasa Inggris (12–20 menit, target RPM Tier 1 AS/UK/CA/AU).
2. **Voice Clone Otomatis (`scripts/generate_vo_fish.py`):** Menggunakan **Fish Audio API** (`model: s2.1-pro-free`) dengan model terlatih `Suara Saya`.
3. **Visual & Audio Sinematik:**
   * Footage asli aman (Public Domain / CC-BY) + Foto dokumenter HD (*Ken Burns*) + Animasi Motion Graphic 1080p + Chapter Cards.
   * **BGM Multi-Mood 4 Babak** + **Cinematic SFX** (*sub-bass boom* & *whoosh*).
4. **Backup Google Drive:** Tersimpan otomatis di `video/Video YouTube/<Judul Video>/` dan log di `LOG SCRIPT ANTIGRAFITY/`.
5. **Upload Otomatis ke YouTube (`scripts/upload_youtube.py`):** Resumable upload 1080p MP4 + Judul + Deskripsi + Chapters + Tags + Kategori + Custom Thumbnail via **YouTube Data API v3**.

## Environment Variables yang Dibutuhkan
* `FISH_AUDIO_API_KEY` — API key dari `fish.audio`
* `YOUTUBE_CLIENT_ID` — OAuth2 Client ID Google Cloud (YouTube Data API v3)
* `YOUTUBE_CLIENT_SECRET_RAW` — OAuth2 Client Secret
* `YOUTUBE_REFRESH_TOKEN_RAW` — OAuth2 Refresh Token akun channel `@thesupplylinedoc`

## Log Produksi Lengkap
Lihat **[CHAT_LOG_YOUTUBE.md](./CHAT_LOG_YOUTUBE.md)** untuk riwayat lengkap semua video, ID folder Drive, ID video YouTube, dan aturan produksi.
