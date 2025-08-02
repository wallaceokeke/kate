# Kate: The Jovial Music Companion

Kate is your AI-powered, voice-controlled music recommender and companion. She learns your moods, music tastes, and behaviors, and gets better at suggesting music the more you use her. Kate is always ready to chat, play music, and adapt to your needs—just say her name!

## Features

- **Voice-activated**: Say "Kate" to start a conversation.
- **Continuous listening**: Give commands like "volume up", "volume down", "next", "close tab", or "skip ad" at any time.
- **Personalized**: Kate remembers your moods, song types, and adapts suggestions using reinforcement learning.
- **Natural, jovial conversation**: Kate is expressive, friendly, and always tries to cheer you up.
- **System volume control**: Adjust your laptop's volume with your voice.
- **YouTube ad skipping**: Kate tries to skip ads for you automatically.
- **User profiles**: Each user gets a private, secure profile and history.

## Getting Started

1. **Install dependencies:**
    ```sh
    pip install pyttsx3 speechrecognition transformers pycaw comtypes pyautogui pygetwindow
    ```
2. **(Optional) For ad skipping:**  
   Place a screenshot of the YouTube "Skip Ad" button as `skip_ad_button.png` in your project folder.

3. **Run Kate:**
    ```sh
    python recommender.py
    ```

## Usage

- Say "Kate" to wake her up.
- Tell her your mood and preferred song type.
- Use commands like:
    - "volume up" / "volume down"
    - "next" (for another song)
    - "close tab"
    - "skip ad"
    - "help" (to hear available commands)

## Ad Blocking

Kate currently uses screen automation to skip ads.  
**For a better experience, you can install a browser ad blocker extension (like uBlock Origin) in your browser.**  
*Full ad blocking via code is not possible due to YouTube's restrictions and terms of service.*

## Scaling & YouTube API Integration

- **Scaling:**  
  - Modular codebase allows for easy addition of new features (e.g., Spotify, Apple Music).
  - User data is stored per user; can be migrated to a database for multi-user or cloud support.
  - For more advanced recommendations, integrate with music APIs.

- **YouTube API Integration:**  
  - To search and play music directly (without opening browser tabs), you can use the [YouTube Data API v3](https://developers.google.com/youtube/v3).
  - **Steps:**
    1. Go to [Google Cloud Console](https://console.cloud.google.com/).
    2. Create a new project.
    3. Enable the YouTube Data API v3 for your project.
    4. Create an API key (or OAuth credentials).
    5. Use the `google-api-python-client` library:
        ```sh
        pip install google-api-python-client
        ```
    6. Example code to search for a song:
        ```python
        from googleapiclient.discovery import build

        api_key = "YOUR_API_KEY"
        youtube = build('youtube', 'v3', developerKey=api_key)
        request = youtube.search().list(
            q="Happy Pharrell Williams",
            part="snippet",
            type="video",
            maxResults=1
        )
        response = request.execute()
        video_id = response['items'][0]['id']['videoId']
        url = f"https://www.youtube.com/watch?v={video_id}"
        ```
    7. Use this URL to play the song as before.

## Contributing

Pull requests are welcome! For major changes, please open an issue first.

## License

MIT