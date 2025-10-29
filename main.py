import yt_dlp

def get_formats(url):
    """Fetch available formats and return list of useful info."""
    ydl_opts = {"quiet": True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        all_formats = info.get("formats", [])

        print(f"\n🎬 Title: {info.get('title')}")
        print(f"📺 Uploader: {info.get('uploader')}")
        print("📦 Available Formats:\n")

        listed = []
        for f in all_formats:
            # Skip formats without file size or without audio/video info
            size = f.get("filesize") or f.get("filesize_approx")
            if not size:
                continue

            # Determine type
            if f.get("vcodec") == "none":
                ftype = "Audio"
                res = f.get("abr", "N/A")
            else:
                ftype = "Video"
                res = f.get("height", "N/A")

            ext = f.get("ext", "N/A")
            size_mb = size / (1024 * 1024)
            fmt_id = f.get("format_id")
            listed.append({
                "id": fmt_id,
                "type": ftype,
                "res": res,
                "ext": ext,
                "size": size_mb
            })

        # Print formatted list
        for i, f in enumerate(listed):
            label = f"{f['res']}p" if f['type'] == "Video" else f"{f['res']} kbps"
            print(f"{i:>2}. {f['type']:6} | {label:10} | {f['ext']:4} | {f['size']:6.1f} MB | id: {f['id']}")

        return listed

def download_selected(url, fmt_id, ftype):
    """Download the selected format."""
    # Choose download rule
    if ftype == "Audio":
        fmt = fmt_id
        merge = None
    else:
        # Combine selected video with best audio
        fmt = f"{fmt_id}+bestaudio/best"
        merge = "mp4"

    ydl_opts = {
        "format": fmt,
        "merge_output_format": merge,
        "outtmpl": "%(title)s.%(ext)s",
        "progress_hooks": [progress_hook],
        "quiet": False,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

def progress_hook(d):
    """Print progress info."""
    if d["status"] == "downloading":
        percent = d.get("_percent_str", "").strip()
        speed = d.get("_speed_str", "")
        eta = d.get("_eta_str", "")
        print(f"\r⬇️  {percent} | Speed: {speed} | ETA: {eta}", end="")
    elif d["status"] == "finished":
        print("\n✅ Download complete! Merging if needed...")

if __name__ == "__main__":
    url = input("🔗 Enter YouTube URL: ").strip()
    formats = get_formats(url)

    choice = input("\nEnter the number of the format you want to download: ").strip()
    while not choice.isdigit() or int(choice) not in range(len(formats)):
        choice = input("❌ Invalid choice. Try again: ").strip()

    selected = formats[int(choice)]
    print(f"\n➡️  Downloading {selected['type']} ({selected['res']})...")
    download_selected(url, selected["id"], selected["type"])
    print("\n🎉 All done! File saved in current folder.")
