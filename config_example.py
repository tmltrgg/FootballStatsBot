import os
API_KEY = "DEIN_API_KEY_HIER_EINFÜGEN"

BASE_URL = "https://api.football-data.org/v4"

HEADERS = { 'X-Auth-Token': API_KEY }


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_DIR = os.path.join(BASE_DIR, "json_cache")