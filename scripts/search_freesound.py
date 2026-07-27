"""Utility script to search and download sound effects from Freesound.org using API v2.

Uses the credentials stored in keys.env at the project root.
"""

import argparse
import json
import os
import urllib.parse
import urllib.request
from typing import Any, Dict


def load_env(path: str) -> Dict[str, str]:
    """Parse a simple key-value env file without third-party dependencies."""
    env = {}
    if not os.path.exists(path):
        return env
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip()
    return env


def search_freesound(query: str, api_key: str) -> Dict[str, Any]:
    """Perform a text search on the Freesound API."""
    params = {
        "query": query,
        "token": api_key,
        "fields": "id,name,description,previews,license",
        "page_size": "10",
    }
    url = f"https://freesound.org/apiv2/search/text/?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "PointAndClickEngine/0.1"})

    with urllib.request.urlopen(req) as response:
        if response.status == 200:
            return json.loads(response.read().decode("utf-8"))
        raise RuntimeError(f"API request failed with status: {response.status}")


def download_preview(preview_url: str, dest_path: str) -> None:
    """Download a preview audio file from Freesound."""
    req = urllib.request.Request(preview_url, headers={"User-Agent": "PointAndClickEngine/0.1"})
    with urllib.request.urlopen(req) as response:
        if response.status == 200:
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            with open(dest_path, "wb") as f:
                f.write(response.read())
            print(f"Successfully downloaded sound to: {dest_path}")
        else:
            raise RuntimeError(f"Download failed with status: {response.status}")


def main() -> None:
    """Entry point for the search script."""
    parser = argparse.ArgumentParser(description="Search and download sounds from Freesound.org")
    parser.add_argument("query", type=str, nargs="?", help="The search query (e.g., 'door creak')")
    parser.add_argument("--download-id", type=str, help="Freesound ID of the sound to download directly")
    parser.add_argument("--output", type=str, help="Destination filename for download (saved in assets/audio/)")

    args = parser.parse_args()

    # Load environment keys
    env = load_env("keys.env")
    api_key = env.get("FREESOUND_ORG_CLIENT_KEY")

    if not api_key:
        print("Error: FREESOUND_ORG_CLIENT_KEY not found in keys.env.")
        print("Please ensure keys.env exists in the project root and is populated.")
        return

    # Direct download workflow
    if args.download_id:
        sound_id = args.download_id
        # First retrieve sound info to get preview URL
        url = f"https://freesound.org/apiv2/sounds/{sound_id}/?token={api_key}"
        req = urllib.request.Request(url, headers={"User-Agent": "PointAndClickEngine/0.1"})
        try:
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode("utf-8"))
                previews = data.get("previews", {})
                preview_url = previews.get("preview-hq-mp3")
                if not preview_url:
                    print("Error: No preview URL found for this sound ID.")
                    return
                name = data.get("name", f"sound_{sound_id}")
                filename = args.output or f"{sound_id}_{name.replace(' ', '_')}.mp3"
                # Remove invalid chars from filename
                filename = "".join(c for c in filename if c.isalnum() or c in (".", "_", "-"))
                dest = os.path.join("assets", "audio", filename)
                download_preview(preview_url, dest)
        except Exception as e:
            print(f"Error fetching/downloading sound: {e}")
        return

    if not args.query:
        parser.print_help()
        return

    print(f"Searching Freesound for: '{args.query}'...\n")
    try:
        results = search_freesound(args.query, api_key)
        sounds = results.get("results", [])
        if not sounds:
            print("No sounds found matching the query.")
            return

        print(f"{'ID':<10} | {'License':<25} | {'Name':<40}")
        print("-" * 81)
        for sound in sounds:
            name = sound.get("name", "Unknown")[:40]
            license_url = sound.get("license", "Unknown")
            # Extract short license name from URL
            license_name = license_url.split("/")[-2] if "/" in license_url else license_url
            print(f"{sound.get('id'):<10} | {license_name:<25} | {name:<40}")

        print("\nTo download a preview, run:")
        print(f"  poetry run python scripts/search_freesound.py --download-id <ID> --output <filename.mp3>")
    except Exception as e:
        print(f"Error executing search: {e}")


if __name__ == "__main__":
    main()
