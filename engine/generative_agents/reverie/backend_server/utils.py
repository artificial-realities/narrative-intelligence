# Their README asks each user to write this file with an API key in it.
# Here it holds no key: ga_hook reads OPENAI_API_KEY from the environment.
# Paths are absolute so the code runs from any folder; the headless runner
# points storage at the run's own folder (GA_STORAGE, GA_TEMP_STORAGE).
import os

_here = os.path.dirname(os.path.abspath(__file__))
_frontend = os.path.join(_here, "..", "..", "environment", "frontend_server")

openai_api_key = None
key_owner = ""

maze_assets_loc = os.path.normpath(os.path.join(_frontend, "static_dirs", "assets"))
env_matrix = f"{maze_assets_loc}/the_ville/matrix"
env_visuals = f"{maze_assets_loc}/the_ville/visuals"

fs_storage = os.environ.get("GA_STORAGE") or os.path.normpath(os.path.join(_frontend, "storage"))
fs_temp_storage = os.environ.get("GA_TEMP_STORAGE") or os.path.normpath(os.path.join(_frontend, "temp_storage"))

collision_block_id = "32125"

# Verbose
debug = True
