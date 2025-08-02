from utils.spotify_utils import create_playlist, add_song, search_song
from auth_code import user_token, user_id
from utils.openai_api import recommend_songs
import json
import sys
import pyfiglet
import csv
import webbrowser
import time


def main():
    """
    Main function for Splay-Gen, a Spotify playlist generator.

    This function initializes the application, loads available genres from a JSON file,
    defines a list of moods, and presents a menu for user interaction. The user can:
        1. Download a list of available genres as a CSV file.
        2. View a list of available moods.
        3. Run the Splay-Gen playlist generator.

    Process:
        1. Defines a list of moods categorized by energy, relaxation, melancholy, drama,
           fun, and experimental vibes.
        2. Loads available genres from the "genres.json" file.
        3. Displays a welcome header using ASCII art.
        4. Presents a menu with options to:
            - Export the available genres to a CSV file.
            - Display the list of moods.
            - Start the playlist generation process.
        5. Calls `run_splay()` to generate a playlist based on user inputs.

    Error Handling:
        - If "genres.json" is missing or has an invalid format, the program exits
          with an error message.
        - If the user selects an invalid menu option, they are prompted to try again.

    Note:
        - This function requires external functions (`export_genres_list`, `run_splay`)
          and dependencies (`json`, `sys`, `pyfiglet`).
        - The Spotify playlist generation process is handled by `run_splay()`.

    """

    moods = [
        # Energetic & Motivational
        "Happy",
        "Energetic",
        "Uplifting",
        "Powerful",
        "Confident",
        # Relaxed & Calm
        "Chill",
        "Peaceful",
        "Ambient",
        "Meditative",
        "Dreamy",
        # Melancholic & Nostalgic
        "Sad",
        "Lonely",
        "Melancholic",
        "Heartbroken",
        "Cinematic",
        # Dramatic & Dark
        "Dark",
        "Mysterious",
        "Tense",
        "Aggressive",
        "Eerie",
        # Fun & Festive
        "Party",
        "Groovy",
        "Funky",
        "Tropical",
        "Carnival",
        # Explorers & Experimentalists
        "Futuristic",
        "Psychedelic",
        "Retro",
        "Lo-Fi",
        "Acoustic",
    ]

    # Getting the available genres
    try:
        with open("utils/genres.json", "r") as file:
            genres_data = json.load(file)
    except FileNotFoundError:
        print("Error: File not found!")
        sys.exit()
    except json.JSONDecodeError:
        print("Error: Invalid JSON format!")
        sys.exit()

    available_genres = []
    for genre in genres_data:
        available_genres.append(genre["name"])

    # Splay-Gen Header
    f = pyfiglet.figlet_format("SPLAY-GEN", font="slant")
    print(f)
    print(
        "Welcome to Splay-Gen, a Spotify Playlist Generator based in the genres you want to listen and your mood!!!"
    )

    # Menu
    while True:
        print("\nMenu: ")
        print("1- List of Available Genres")
        print("2- List of Available Moods")
        print("3- Run Splay-Gen")
        print("")
        try:
            option = input("Select an option: ")
            if option == "1":
                print(
                    "Due to the extension of the list, it will be downloaded to a csv file."
                )
                export_genres_list(available_genres)
                print("")
            elif option == "2":
                print("Moods:")
                for i, mood in enumerate(moods, start=1):
                    print(f"{i}- {mood}")
            elif option == "3":
                break
            else:
                raise ValueError
        except ValueError:
            print("Select a valid option!!")
            print("")

    run_splay(available_genres, moods)


def run_splay(available_genres, moods):
    """
    Runs the interactive process to create a Spotify playlist based on user preferences.

    This function prompts the user to select a music genre, a mood, and the number of songs
    they want in the playlist. It then generates a playlist using Spotify's API, retrieves
    recommended songs, and adds them to the playlist before opening it in the browser.

    Args:
        available_genres (list): A list of valid music genres the user can choose from.
        moods (list): A list of valid moods the user can choose from.

    Raises:
        ValueError: If the user enters an invalid genre, mood, or number of songs.

    Note:
        This function relies on external functions (`create_playlist`, `recommend_songs`,
        `animated_print`, `search_song`, and `add_song`), as well as the `user_token` and
        `user_id` variables, which must be defined elsewhere in the program.

    """

    # User Inputs
    # Genre
    while True:
        try:
            genre = input("Select the genre: ").title()
            if genre in available_genres:
                break
            raise ValueError
        except ValueError:
            print("Please select a valid music genre.")

    # Mood
    while True:
        try:
            mood = input("Select your mood: ").capitalize()
            if mood in moods:
                break
            raise ValueError
        except ValueError:
            print("Please select a valid mood.")

    # Number of songs
    while True:
        try:
            num_song = int(
                input("How many songs do you want in the playlist (1-100): ")
            )
            if 1 <= num_song <= 100:
                break
            raise ValueError
        except ValueError:
            print("Enter a valid input")

    # Create a playlist
    playlist_id = create_playlist(user_token, user_id)["id"]

    # Get songs from playlist
    songs = recommend_songs(num_song, genre, mood)

    # Generating playlist animation
    animated_generating()

    # Search songs and add the songs id to a list
    songs_id = []
    for song in songs:
        song_id = search_song(user_token, song)
        songs_id.append(song_id)

    # Add songs to the playlist
    for song in songs_id:
        add_song(user_token, playlist_id, song)

    print("\nThe playlist has been created. Enjoy it!!!!!")

    # Open the playlist
    webbrowser.open(f"https://open.spotify.com/playlist/{playlist_id}")


def export_genres_list(data):
    """
    Exports a list of music genres to a CSV file.

    This function creates a CSV file named "genres.csv" and writes the given list of genres
    into it, numbering each genre sequentially.

    Args:
        data (list): A list of genre names to be written to the CSV file.

    Note:
        - The CSV file is created in the same directory as the script.
        - Existing files with the same name will be overwritten.

    """
    csv_file = "genres.csv"

    # Writing to CSV file in the Downloads folder
    with open(csv_file, mode="w", newline="") as file:
        writer = csv.writer(file)

        # Writing the header
        writer.writerow(["number", "genre"])

        # Writing the data rows (using enumerate to add the number)
        for index, genre in enumerate(data, start=1):
            writer.writerow([index, genre])


def animated_generating():
    """
    Displays a loading animation in the console.

    This function prints a dynamic "Generating..." message that cycles through different
    dot variations to create a loading effect.

    Note:
        - This function uses `sys.stdout.write` and `sys.stdout.flush()` to update
          the console output dynamically.
        - The animation runs for approximately 4 seconds.
    """
    for _ in range(10):
        for dots in ["", ".", "..", "...", "   "]:
            sys.stdout.write(f"\rGenerating{dots}")
            sys.stdout.flush()
            time.sleep(0.4)


if __name__ == "__main__":
    main()
