import json
import threading
import yt_dlp

_lock = threading.Lock()
_ydl = None
_ydl_key = None


def _get_ydl(quickjs_bin: str, cache_dir: str | None = None):
    global _ydl, _ydl_key
    key = (quickjs_bin, cache_dir)
    if _ydl is None or _ydl_key != key:
        opts = {
            "format": "bestaudio",
            "quiet": True,
            "no_warnings": True,
            "noplaylist": True,
            "js_runtimes": {"quickjs": {"path": quickjs_bin}},
        }
        if cache_dir:
            opts["cachedir"] = cache_dir
        _ydl = yt_dlp.YoutubeDL(opts)
        _ydl_key = key
    return _ydl


def download(quickjs_bin: str, video_id: str, cache_dir: str | None = None) -> str:
    with _lock:
        ydl = _get_ydl(quickjs_bin, cache_dir)
        info = ydl.extract_info(video_id, download=False)

    format_id = info.get("format_id")
    matched_format = None
    for fmt in info.get("formats") or ():
        if fmt.get("format_id") == format_id:
            matched_format = {
                "format_id": str(format_id),
                "url": fmt.get("url"),
                "abr": fmt.get("abr"),
            }
            break

    payload = {
        "id": info.get("id"),
        "format_id": str(format_id) if format_id is not None else None,
        "url": info.get("url"),
        "filesize": info.get("filesize") or info.get("filesize_approx"),
        "formats": [matched_format] if matched_format is not None else [],
    }
    return json.dumps(payload, separators=(",", ":"))


def upgrade(package_name):
    try:
        import ensurepip

        ensurepip.bootstrap()
    except Exception as e:
        print(f"Error running ensurepip: ${e}")

    try:
        import pip
        from pip._internal import main as pip_main

        pip_main(["install", "--upgrade", package_name])
        print(f"Successfully upgraded {package_name}")
    except Exception as e:
        print(f"Error upgrading package {package_name}: {e}")
