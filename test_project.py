import json
from unittest.mock import patch, MagicMock, mock_open
from utils.spotify_utils import create_playlist, add_song, search_song
from utils.openai_api import recommend_songs
from auth_code import get_auth_code, get_user_id, run_server
from project import main, run_splay, export_genres_list, animated_generating
import pytest


# spotify_utils.py test
# Mocking user input and API request
@patch('builtins.input', side_effect=["My Playlist", "Test Description"])
@patch('utils.spotify_utils.post')
def test_create_playlist(mock_post, mock_input):
    mock_response = {
        "id": "playlist_123",
        "name": "My Playlist",
        "description": "Test Description"
    }

    mock_post.return_value.content = json.dumps(mock_response)

    user_token = "test_token"
    user_id = "test_user"

    result = create_playlist(user_token, user_id)

    assert result["id"] == "playlist_123"
    assert result["name"] == "My Playlist"
    assert result["description"] == "Test Description"


# Mocking API request for adding a song to a playlist
@patch('utils.spotify_utils.post')
def test_add_song(mock_post):
    mock_response = {"snapshot_id": "snapshot_123"}

    mock_post.return_value.content = json.dumps(mock_response)

    user_token = "test_token"
    playlist_id = "playlist_123"
    song_id = "song_456"

    result = add_song(user_token, playlist_id, song_id)

    assert result["snapshot_id"] == "snapshot_123"


@patch('utils.spotify_utils.get')
def test_search_song(mock_get):
    mock_response = {
        "tracks": {
            "items": [
                {"id": "song_789"}
            ]
        }
    }

    mock_get.return_value.content = json.dumps(mock_response)

    user_token = "test_token"
    song_name = "Test Song"

    result = search_song(user_token, song_name)

    assert result == "song_789"


# openai_api.py test
# Mocking GPT-4 response for recommending songs
@patch('utils.openai_api.client.chat.completions.create')
def test_recommend_songs(mock_gpt):
    mock_response = "[\"Song 1\", \"Song 2\", \"Song 3\"]"
    mock_gpt.return_value.choices = [
        type("Choice", (object,), {"message": type("Message", (object,), {"content": mock_response})})
    ]

    number_of_songs = 3
    genre = "Rock"
    mood = "Happy"

    result = recommend_songs(number_of_songs, genre, mood)

    assert result == ["Song 1", "Song 2", "Song 3"]


# auth_code.py test
@pytest.fixture
def mock_auth_code():
    """Mock authentication code returned by Spotify."""
    return "mock_auth_code"

@pytest.fixture
def mock_access_token():
    """Mock access token returned by Spotify API."""
    return "mock_access_token"

@pytest.fixture
def mock_user_id():
    """Mock user ID returned by Spotify API."""
    return "mock_user_id"

@patch("auth_code.webbrowser.open")
@patch("auth_code.run_server")
def test_get_auth_code(mock_run_server, mock_webbrowser):
    """Test get_auth_code by simulating a successful authorization flow."""
    with patch("auth_code.auth_code", "mock_auth_code"):
        auth_code = get_auth_code()
        assert auth_code == "mock_auth_code"
        mock_webbrowser.assert_called_once()
        mock_run_server.assert_called_once()

@patch("auth_code.post")
@patch("auth_code.get")
def test_get_user_id(mock_get, mock_post, mock_auth_code, mock_user_id, mock_access_token):
    """Test get_user_id by simulating token exchange and user retrieval."""
    mock_post.return_value.json.return_value = {"access_token": mock_access_token}
    mock_get.return_value.json.return_value = {"id": mock_user_id}

    user_id, access_token = get_user_id(mock_auth_code)

    assert user_id == mock_user_id
    assert access_token == mock_access_token
    mock_post.assert_called_once()
    mock_get.assert_called_once()


# project.py test
# Mocking user input for main menu
def test_main():
    with patch("builtins.input", side_effect=["3"]):  # Selecting 'Run Splay-Gen'
        with patch("project.run_splay") as mock_run_splay:
            main()
            mock_run_splay.assert_called_once()

# Test run_splay function
def test_run_splay():
    available_genres = ["Pop", "Rock", "Jazz"]
    moods = ["Happy", "Sad", "Energetic"]

    with patch("builtins.input", side_effect=["Rock", "Happy", "10"]):
        with patch("project.create_playlist", return_value={"id": "123"}):
            with patch("project.recommend_songs", return_value=["song1", "song2"]):
                with patch("project.search_song", return_value="song_id_mock"):
                    with patch("project.add_song") as mock_add_song:
                        run_splay(available_genres, moods)
                        assert mock_add_song.call_count == 2

# Test exporting genres to CSV
def test_export_genres_list():
    test_genres = ["Rock", "Pop", "Jazz"]

    with patch("builtins.open", mock_open()) as mock_file:
        export_genres_list(test_genres)

    # Ensure open() was called with correct filename
    mock_file.assert_called_once_with("genres.csv", mode="w", newline="")

    # Get actual written content
    written_data = "".join(call.args[0] for call in mock_file().write.call_args_list)

    # Normalize line endings (\r\n → \n)
    written_data = written_data.replace("\r\n", "\n")

    # Expected CSV output
    expected_data = "number,genre\n1,Rock\n2,Pop\n3,Jazz\n"

    assert written_data == expected_data, f"Expected:\n{expected_data}\nGot:\n{written_data}"


# Test animated print
def test_animated_generating():
    with patch("sys.stdout.write") as mock_write:
        animated_generating()
        assert mock_write.call_count > 0