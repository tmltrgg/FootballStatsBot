import requests
import json
import os
from typing import Dict, Any, Optional
import config  # Importiert unsere config.py

class StorageManager:
    """Verwaltet das Laden und Speichern von JSON-Dateien."""
    
    def __init__(self, storage_dir: str):
        self.storage_dir = storage_dir
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    def load_data(self, filename: str) -> Dict[str, Any]:
        """Lädt Daten aus einer JSON-Datei. Gibt leeres Dict zurück, falls nicht vorhanden."""
        filepath = os.path.join(self.storage_dir, filename)
        if not os.path.exists(filepath):
            return {}
            
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Fehler beim Laden von {filename}: {e}")
            return {}

    def save_data(self, filename: str, data: Dict[str, Any]):
        """Speichert Daten sicher in einer JSON-Datei."""
        filepath = os.path.join(self.storage_dir, filename)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except IOError as e:
            print(f"Fehler beim Speichern von {filename}: {e}")


class FootballBot:
    """Hauptlogik für den Abruf und das Caching von Fußballdaten."""

    def __init__(self):
        self.storage = StorageManager(config.JSON_DIR)
        
        # Mapping von Suchkriterien zu Cache-Dateien
        self.cache_files = {
            "competitions": "leagues.json",
            "areas": "countries.json"
        }

    def _fetch_from_api(self, endpoint: str) -> Optional[Dict]:
        """Private Methode für direkte API-Anfragen."""
        url = f"{config.BASE_URL}/{endpoint}"
        try:
            response = requests.get(url, headers=config.HEADERS, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API Fehler bei {url}: {e}")
            return None

    def get_competitions(self, plan_filter: str = "TIER_ONE") -> Dict:
        """Holt Liga-Daten (aus Cache oder API)."""
        filename = self.cache_files["competitions"]
        cache = self.storage.load_data(filename)

        # Wenn Cache leer ist, API fragen
        if not cache:
            print("Lade Competitions von der API...")
            data = self._fetch_from_api("competitions")
            if data and "competitions" in data:
                clean_data = {}
                for comp in data["competitions"]:
                    if comp.get("plan") == plan_filter or not plan_filter:
                        clean_data[comp["code"]] = {
                            "id": comp["id"],
                            "name": comp["name"],
                            "area": comp["area"]["name"]
                        }
                
                self.storage.save_data(filename, clean_data)
                return clean_data
        
        return cache

    def get_standings(self, league_code: str):
        """Holt die Tabelle einer spezifischen Liga."""
        endpoint = f"competitions/{league_code}/standings"
        return self._fetch_from_api(endpoint)


if __name__ == "__main__":
    bot = FootballBot()
    
    # 1. Ligen laden
    leagues = bot.get_competitions()
    print(f"Gefundene Ligen: {list(leagues.keys())}")
    
    # 2. Tabelle der Bundesliga holen
    if "BL1" in leagues:
        print("\nLade Tabelle für Bundesliga (BL1)...")
        standings = bot.get_standings("BL1")
        if standings:
            # Zeige den Tabellenführer
            leader = standings['standings'][0]['table'][0]
            print(f"Tabellenführer: {leader['team']['name']} mit {leader['points']} Punkten.")