from flask import Flask, request, redirect
import requests
from webflow.oauth import authorize_url, get_access_token
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

client_id = os.getenv('CLIENT_ID')
client_secret = os.getenv('CLIENT_SECRET')
redirect_uri = os.getenv('REDIRECT_URI')
state = os.getenv('STATE')

# Endpoint to redirect to authorization link
@app.route('/auth')
def auth():
    auth_url = authorize_url(
        client_id=client_id,
        redirect_uri=redirect_uri,
        scope='sites:read',
        state=state
    )
    return redirect(auth_url)

# Endpoint to receive info from the callback URI
@app.route('/callback')
def callback():
    authorization_code = request.args.get('code')
    state_received = request.args.get('state')

    if state_received != state:
        return 'State does not match', 400

    # Request an access token
    try:
        access_token = get_access_token(
            client_id=client_id,
            client_secret=client_secret,
            code=authorization_code,
            redirect_uri=redirect_uri,
        )

        # Store the access token securely, e.g., in a database or session (not shown here for brevity)
        print(access_token)
        
        # Redirect the user to the dashboard
        return redirect('/dashboard')

    except Exception as e:
        print('Error during OAuth process:', e)
        return 'Internal Server Error', 500


# Dashboard route for demonstration purposes
@app.route('/dashboard')
def dashboard():
    return 'Welcome to your dashboard'

if __name__ == '__main__':
    app.run(port=3000)
