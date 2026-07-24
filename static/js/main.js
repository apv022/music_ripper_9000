/**
 * Music Ripper 9000 - Alpine.js Frontend Logic
 * Handles all client-side interactions: search, browse, stream, and download.
 * Communicates with the Flask backend via fetch API.
 */

function musicRipperApp() {
    return {
        // === State ===
        searchQuery: '',           // Current text in search input
        currentQuery: '',          // The query that produced current results
        activeGenre: '',           // Currently selected browse genre
        results: [],               // Array of search result objects
        isLoading: false,          // Loading spinner state
        streamUrl: '',             // URL for audio stream
        currentTrack: '',          // Currently playing track title
        showPlayer: false,         // Whether the audio player modal is visible

        // === Methods ===

        /**
         * Perform a search using the backend API.
         * @param {string} query - The search term
         */
        async doSearch(query) {
            // Validate input
            if (!query || !query.trim()) {
                alert('Please enter a search term or select a genre');
                return;
            }

            // Update state
            this.isLoading = true;
            this.currentQuery = query.trim();
            this.activeGenre = '';
            this.searchQuery = '';

            try {
                // Send POST request to Flask /search endpoint
                const response = await fetch('/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ query: this.currentQuery })
                });

                const data = await response.json();

                if (response.ok) {
                    this.results = data.results || [];
                } else {
                    console.error('Search error:', data.error);
                    alert('Search failed: ' + (data.error || 'Unknown error'));
                    this.results = [];
                }

            } catch (error) {
                console.error('Network error:', error);
                alert('Could not connect to server. Make sure the app is running.');
                this.results = [];
            } finally {
                this.isLoading = false;
            }
        },

        /**
         * Browse music by a preset genre/mood.
         * @param {string} genre - The genre search term
         */
        browseGenre(genre) {
            this.activeGenre = genre;
            this.doSearch(genre);
        },

        /**
         * Stream a song by getting its audio URL from the backend.
         * @param {string} videoId - YouTube video ID
         * @param {string} title - Song title for display
         */
        async streamSong(videoId, title) {
            try {
                const response = await fetch(`/stream/${videoId}`);
                const data = await response.json();

                if (response.ok && data.stream_url) {
                    this.streamUrl = data.stream_url;
                    this.currentTrack = title;
                    this.showPlayer = true;
                } else {
                    alert('Could not stream this track. Try downloading instead.');
                }
            } catch (error) {
                console.error('Stream error:', error);
                alert('Streaming failed. Check your connection.');
            }
        },

        /**
         * Download a song as MP3.
         * Initiates a file download in the browser.
         * @param {string} videoId - YouTube video ID
         * @param {string} title - Song title for the notification
         */
        downloadSong(videoId, title) {
            // Create a temporary anchor element to trigger download
            const downloadUrl = `/download/${videoId}`;

            // Show a brief notification
            const originalText = event.target.textContent;
            event.target.textContent = '⏳ Downloading...';
            event.target.disabled = true;

            // Trigger the download
            window.location.href = downloadUrl;

            // Reset button after a short delay
            setTimeout(() => {
                event.target.textContent = originalText;
                event.target.disabled = false;
            }, 2000);
        },

        /**
         * Close the audio player modal and stop playback.
         */
        closePlayer() {
            this.showPlayer = false;
            this.streamUrl = '';
            this.currentTrack = '';
        }
    };
}