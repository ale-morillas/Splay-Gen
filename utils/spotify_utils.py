import json
from requests import post, get


# Create a playlist
def create_playlist(user_token, user_id):
    """
    Creates a new playlist for the user on Spotify.

    This function prompts the user for a playlist name and description, then makes
    a request to the Spotify Web API to create a new playlist for the specified user.
    The playlist is created as public, and the function returns the API response in JSON format.

    Args:
        user_token (str): The OAuth access token for authenticating the request.
        user_id (str): The Spotify user ID for which the playlist will be created.

    Returns:
        dict: The response from the Spotify API in JSON format, containing details about the newly created playlist.

    Error Handling:
        - If the playlist name is empty, the function will repeatedly prompt the user to provide a valid name.
    """

    while True:
        try:
            playlist_name = input("Playlist Name: ")
            if len(playlist_name) != 0:
                break
            raise ValueError
        except ValueError:
            print("Playlist should have a name. Try again!")

    description = input("Description: ")

    url = f"https://api.spotify.com/v1/users/{user_id}/playlists"
    headers = {
        "Authorization": "Bearer " + user_token,
        "Content-Type": "application/json",
    }
    data = json.dumps(
        {
            "name": f"{playlist_name}",
            "description": f"{description}",
            "public": True,
        }
    )

    result = post(url, headers=headers, data=data)
    result_json = json.loads(result.content)

    return result_json


# Add a song to playlist
def add_song(user_token, playlist_id, song_id):
    """
    Adds a song to a specified playlist on Spotify.

    This function sends a request to the Spotify Web API to add a song to an existing
    playlist using the provided playlist ID and song ID. It requires an OAuth access
    token for authentication.

    Args:
        user_token (str): The OAuth access token for authenticating the request.
        playlist_id (str): The ID of the playlist to which the song will be added.
        song_id (str): The ID of the song to be added to the playlist.

    Returns:
        dict: The response from the Spotify API in JSON format, indicating the result
              of the song addition process (e.g., success or failure).

    Note:
        - The song is added to the playlist by its URI, which is based on the song's Spotify ID.
        - Requires a valid OAuth access token for the user to interact with their playlists.
    """

    url = f"https://api.spotify.com/v1/playlists/{playlist_id}/tracks"
    uri = f"spotify:track:{song_id}"
    headers = {
        "Authorization": "Bearer " + user_token,
        "Content-Type": "application/json",
    }
    data = json.dumps({"uris": [uri]})

    result = post(url, headers=headers, data=data)
    result_json = json.loads(result.content)

    return result_json


# Search for a song
def search_song(user_token, song_name):
    """
    Searches for a song on Spotify by its name and returns its song ID.

    This function sends a request to the Spotify Web API to search for a song based on the
    provided song name. It retrieves the first matching track and returns its unique Spotify ID.

    Args:
        user_token (str): The OAuth access token for authenticating the request.
        song_name (str): The name of the song to search for on Spotify.

    Returns:
        str or None: The Spotify ID of the found song if it exists, otherwise `None`.

    Error Handling:
        - If no songs match the search query, the function prints "No song found" and returns `None`.

    Note:
        - This function only retrieves the first result from the search. The `limit=1` parameter ensures that only one result is returned.
        - Requires a valid OAuth access token for accessing the Spotify Web API.
    """

    url = "https://api.spotify.com/v1/search"
    headers = {
        "Authorization": "Bearer " + user_token,
        "Content-Type": "application/json",
    }
    query = f"?q={song_name}&type=track&limit=1"

    query_url = url + query
    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)["tracks"]["items"]

    if len(json_result) == 0:
        print("No song found")
        return None

    return json_result[0]["id"]
