"""
Music Ripper 9000 - Flask Web Application
Main server file handling routes and request/response logic.
Provides search, stream, and download endpoints for YouTube Music.
"""

from flask import Flask, render_template, request, jsonify, send_file, abort
from ripper import MusicRipper
import os

# Initialize Flask app
app = Flask(__name__)

# Initialize the core music ripper class
ripper = MusicRipper()


@app.route('/')
def index():
    """
    Main page route.
    Renders the search/browse interface.
    """
    return render_template('index.html')


@app.route('/search', methods=['POST'])
def search():
    """
    Search endpoint.
    Accepts a JSON payload with a 'query' field.
    Returns matching YouTube music results as JSON.
    """
    data = request.get_json()

    if not data or 'query' not in data:
        return jsonify({'error': 'No search query provided'}), 400

    query = data['query'].strip()

    if not query:
        return jsonify({'error': 'Empty search query'}), 400

    # Search using the MusicRipper class
    results = ripper.search_youtube(query, max_results=10)

    return jsonify({
        'query': query,
        'results': results,
        'count': len(results)
    })


@app.route('/stream/<video_id>')
def stream(video_id):
    """
    Stream endpoint.
    Extracts and returns the direct audio stream URL for a video.
    The frontend can use this URL in an <audio> element.
    """
    if not video_id:
        abort(400, description="No video ID provided")

    audio_url = ripper.get_audio_url(video_id)

    if audio_url:
        return jsonify({
            'status': 'success',
            'video_id': video_id,
            'stream_url': audio_url
        })
    else:
        return jsonify({
            'status': 'error',
            'message': 'Could not extract audio stream'
        }), 500


@app.route('/download/<video_id>')
def download(video_id):
    """
    Download endpoint.
    Downloads the audio as MP3 and sends it to the browser.
    """
    if not video_id:
        abort(400, description="No video ID provided")

    # Download the audio file
    mp3_path = ripper.download_audio(video_id)

    if mp3_path and os.path.exists(mp3_path):
        try:
            # Send the file to the user's browser
            return send_file(
                mp3_path,
                as_attachment=True,
                download_name=os.path.basename(mp3_path),
                mimetype='audio/mpeg'
            )
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    else:
        return jsonify({
            'status': 'error',
            'message': 'Download failed. Make sure ffmpeg is installed.'
        }), 500


@app.route('/video/<video_id>')
def video_info(video_id):
    """
    Get detailed video information.
    """
    if not video_id:
        abort(400)

    info = ripper.get_video_info(video_id)
    return jsonify(info)


# Error handlers for better user experience
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Resource not found'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Run the Flask development server
    print("🎵 Music Ripper 9000 is starting...")
    print("🌐 Open http://127.0.0.1:5000 in your browser")
    app.run(debug=True, host='127.0.0.1', port=5000)