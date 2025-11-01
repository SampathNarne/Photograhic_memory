from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import logging
import tempfile

# Configure simple logging for the backend
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')

app = Flask(__name__)
CORS(app)  # allow requests from the frontend

# Path to users.json (stored next to this file)
BASE_DIR = os.path.dirname(__file__)
USERS_FILE = os.path.join(BASE_DIR, 'users.json')

# Load users from users.json if it exists. The file may be either a
# simple mapping like {"Sunny": 2} or a mapping to objects like
