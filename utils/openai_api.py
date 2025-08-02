from dotenv import load_dotenv
import os
import re
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=OPENAI_API_KEY)


def recommend_songs(number_of_songs, genre, mood):
    """
    Generates a list of recommended Spotify song names based on the user's selected genre and mood.

    This function uses GPT-4 to generate a Python list of recommended song names tailored
    to the specified music genre and mood. The list is formatted as valid Python code,
    which is then parsed into a list of song names.

    Args:
        number_of_songs (int): The number of songs to recommend.
        genre (str): The genre of music the user has selected.
        mood (str): The mood the user is in, influencing the song recommendations.

    Returns:
        list: A list of recommended song names as strings.

    Note:
        - The function relies on GPT-4 and expects a response formatted as valid Python code.
        - It uses `eval` to convert the response into a list, so the input should be trusted to avoid security issues.
    """

    # Prompt
    prompt = f"Generate a Python list containing only the Spotify tracks name of {number_of_songs} recommended songs based on the user's selected music genre which is {genre}, and mood which is {mood}. The list should be formatted as valid Python code , without any additional text, comments, or variable assignment."

    completion = client.chat.completions.create(
        model="gpt-4o-mini", messages=[{"role": "user", "content": prompt}]
    )

    answer_str = completion.choices[0].message.content.strip()
    answer_str = re.sub(r"```python|```", "", answer_str).strip()

    match = re.search(r"\[.*\]", answer_str, re.DOTALL)
    if match:
        answer_str = match.group(0)

    # Convert the string in a valid python list
    answer_list = eval(answer_str)

    return answer_list
