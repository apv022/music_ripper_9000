"""
MusicRipper Module
Handles all YouTube Music interactions using yt-dlp.
Encapsulates search, audio extraction, and download functionality.
"""

import yt_dlp
import os
import tempfile

class MusicRipper:
    """
    Core class for interacting with YouTube Music via yt-dlp.
    Handles searching, streaming URL extraction, and downloading.
    """

    def __init__(self):
        """Initialize the MusicRipper with default output template."""
        # Set default download location to system temp directory
        self.download_dir = tempfile.gettempdir()

    def search_youtube(self, query, max_results=10):
        """
        Search YouTube for music based on a query string.

        Args:
            query (str): Search term (song name, artist, genre, etc.)
            max_results (int): Maximum number of results to return

        Returns:
            list: List of dictionaries containing video info
                  Each dict has: id, title, url, duration
        """
        # Configure yt-dlp options for search only (no download)
        ydl_opts = {
            'format': 'bestaudio/best',
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,      # Only get metadata, not full video info
            'skip_download': True,     # Don't download anything
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # yt-dlp natively supports YouTube search with 'ytsearch' prefix
            search_query = f"ytsearch{max_results}:{query}"
            info = ydl.extract_info(search_query, download=False)

            # Parse results into a clean format for the frontend
            results = []
            for entry in info.get('entries', []):
                if entry:  # Skip any None entries
                    results.append({
                        'id': entry.get('id', ''),
                        'title': entry.get('title', 'Unknown Title'),
                        'url': f"https://www.youtube.com/watch?v={entry.get('id', '')}",
                        'duration': self._format_duration(entry.get('duration', 0))
                    })

            return results

    def get_audio_url(self, video_id):
        """
        Extract the direct audio stream URL for a given video.

        Args:
            video_id (str): YouTube video ID

        Returns:
            str: Direct URL to the audio stream, or None if extraction fails
        """
        ydl_opts = {
            'format': 'bestaudio/best',
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                # Extract full video info to get the streaming URL
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                info = ydl.extract_info(video_url, download=False)

                # Get the best audio format URL
                formats = info.get('formats', [])
                audio_formats = [f for f in formats if f.get('acodec') != 'none']

                if audio_formats:
                    # Return the URL of the best quality audio
                    return audio_formats[-1].get('url')
                else:
                    # Fallback: use the generic URL
                    return info.get('url')

            except Exception as e:
                print(f"Error extracting audio URL: {e}")
                return None

    def download_audio(self, video_id, output_path=None):
        """
        Download and convert a YouTube video to MP3.

        Args:
            video_id (str): YouTube video ID
            output_path (str, optional): Custom download path.
                                         Defaults to temp directory.

        Returns:
            str: Path to the downloaded MP3 file, or None on failure
        """
        if output_path is None:
            output_path = self.download_dir

        # Configure yt-dlp to download and convert to MP3
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            try:
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                info = ydl.extract_info(video_url, download=True)

                # Construct the expected MP3 filename
                title = info.get('title', 'unknown')
                # Clean filename of invalid characters
                safe_title = "".join(
                    c for c in title if c.isalnum() or c in (' ', '-', '_')
                ).rstrip()
                mp3_path = os.path.join(output_path, f"{safe_title}.mp3")

                if os.path.exists(mp3_path):
                    return mp3_path
                else:
                    # Try to find any MP3 created
                    for file in os.listdir(output_path):
                        if file.endswith('.mp3') and safe_title[:20] in file:
                            return os.path.join(output_path, file)
                    return None

            except Exception as e:
                print(f"Error downloading audio: {e}")
                return None

    def get_video_info(self, video_id):
        """
        Get detailed info about a specific video.

        Args:
            video_id (str): YouTube video ID

        Returns:
            dict: Video metadata including title, duration, thumbnail, etc.
        """
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            info = ydl.extract_info(video_url, download=False)

            return {
                'id': info.get('id', ''),
                'title': info.get('title', 'Unknown'),
                'duration': self._format_duration(info.get('duration', 0)),
                'thumbnail': info.get('thumbnail', ''),
                'uploader': info.get('uploader', 'Unknown Artist'),
            }

    def _format_duration(self, seconds):
        """
        Format duration from seconds to MM:SS format.

        Args:
            seconds (int): Duration in seconds

        Returns:
            str: Formatted duration string (e.g., "3:45")
        """
        if not seconds:
            return "0:00"
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}:{secs:02d}"
