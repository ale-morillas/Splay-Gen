from http.server import BaseHTTPRequestHandler, HTTPServer
from dotenv import load_dotenv
import threading
import os
import webbrowser
from requests import get, post
import json

load_dotenv()

CLIENT_ID = os.getenv("CLIENT_ID")
REDIRECT_URI = "http://localhost:8888/callback"
AUTH_URL = "https://accounts.spotify.com/authorize"
SCOPE = "user-read-private user-read-email playlist-read-private playlist-modify-private playlist-modify-public"

auth_code = None


# Get the authentication code from the web browser
class AuthHandler(BaseHTTPRequestHandler):
    """
    Handles OAuth authentication callbacks for a local HTTP server.

    This class is used to receive and process OAuth authentication responses
    from an external authentication service. It extracts the authorization
    code from the callback URL and shuts down the server after handling the request.

    Methods:
        log_message(format, *args):
            Suppresses default HTTP request logging to keep the console output clean.

        do_GET():
            Handles incoming GET requests:
            - Extracts the authorization code from the "/callback" URL path.
            - Sends an HTML response that immediately closes the browser window.
            - Initiates the shutdown of the local server.

    Global Variables:
        auth_code (str): Stores the extracted authorization code for further processing.

    Note:
        - This class is typically used in OAuth flows where a temporary
          local web server is launched to capture authentication responses.
        - The server shuts down automatically after receiving the authorization code.
    """
    def log_message(self, format, *args):
        # This suppresses the log output
        return

    def do_GET(self):
        global auth_code
        if "/callback" in self.path:
            auth_code = self.path.split("?code=")[-1]

            # Shutdown the browser window
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(
                """
                <html>
                <body>
                    <script>
                        setTimeout(() => { window.close(); }, 0);
                    </script>
                </body>
                </html>
            """.encode(
                    "utf-8"
                )
            )
            threading.Thread(target=self.server.shutdown).start()


# Run the server
def run_server():
    """
    Starts a local HTTP server to handle OAuth authentication callbacks.

    This function initializes and runs an HTTP server on `localhost` at port `8888`,
    using the `AuthHandler` class to process incoming authentication requests.
    """
    server = HTTPServer(("localhost", 8888), AuthHandler)
    server.serve_forever()


# Authentication code to access profile data
def get_auth_code():
    """
    Initiates the OAuth authentication process and retrieves the authorization code.

    This function starts a local HTTP server in a separate thread to handle the
    authentication callback, opens the authorization URL in a web browser,
    and waits for the user to complete the authentication flow.

    Returns:
        str: The OAuth authorization code obtained from the authentication server.

    Note:
        - The function will block execution until the user completes authentication.
        - The `auth_code` is set globally by `AuthHandler` upon receiving the callback.
        - The server automatically shuts down after retrieving the code.
    """
    global auth_code

    # Initialize the server in a separate thread
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()

    auth_url = f"{AUTH_URL}?client_id={CLIENT_ID}&response_type=code&redirect_uri={REDIRECT_URI}&scope={SCOPE}"
    webbrowser.open(auth_url)

    while auth_code is None:
        pass

    return auth_code


# Get the users ID
def get_user_id(auth_code):
    """
    Exchanges an authorization code for an access token and retrieves the user's Spotify ID.

    This function sends a request to Spotify's OAuth token endpoint to obtain an access token.
    It then uses the token to make an authenticated request to the Spotify Web API
    to fetch the user's Spotify ID.

    Args:
        auth_code (str): The authorization code obtained from the OAuth authentication process.

    Returns:
        tuple: A tuple containing:
            - str: The user's Spotify ID if successful, otherwise `None`.
            - str: The access token if successful, otherwise `None`.

    Error Handling:
        - If the token request fails, the function prints an error message and returns `None`.
        - If the user data request fails, it may return `None` for the user ID.

    Note:
        - The access token should be used for further authenticated API requests.
        - Ensure that `CLIENT_ID` and `CLIENT_SECRET` are correctly set in the environment variables.
    """

    CLIENT_ID = os.getenv("CLIENT_ID")
    CLIENT_SECRET = os.getenv("CLIENT_SECRET")
    REDIRECT_URI = "http://localhost:8888/callback"
    TOKEN_URL = "https://accounts.spotify.com/api/token"
    API_URL = "https://api.spotify.com/v1/me"

    token_data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "redirect_uri": REDIRECT_URI,
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
    }

    response = post(TOKEN_URL, data=token_data)
    json_result = response.json()

    if "access_token" not in json_result:
        print(f"Error obtaining the token: {json_result}")
        return None

    access_token = json_result["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    user_response = get(API_URL, headers=headers)
    user_data = user_response.json()

    return user_data.get("id"), access_token


auth_code = get_auth_code()
user_id, user_token = get_user_id(auth_code)
