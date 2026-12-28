import json
from pathlib import Path

class LocalStorage:
    def save_data(self, data, league : str,year : int,type : str):
        data_path = Path(__file__).parent.joinpath(f"../data/{type}/{league}/{year}.json")
        data_path.parent.mkdir(parents=True, exist_ok=True)
        with open(data_path, "w") as f:
            try:
                json.dump(data, f)
            except FileExistsError as e:
                print(f"File already exists: {e}")
            except Exception as e:
                print(f"Error saving data: {e}")