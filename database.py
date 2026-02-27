import json
import os
import uuid

db_dirrectory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
SPECIES_FILE = "species.json"
BIRDS_FILE = "birds.json"

def _ensure_db_dirrectory():
    if not os.path.isdir(db_dirrectory):
        os.makedirs(db_dirrectory)

def _path(file_name):
    return os.path.join(db_dirrectory, file_name)

def _load_json(file_name, default):
    path = _path(file_name)
    if not os.path.isfile(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    if not content.strip():
        return default
    return json.loads(content)

def _save_json(file_name, data):
    _ensure_db_dirrectory()
    path = _path(file_name)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def add_species(name, template_audio_path):
    species = _load_json(SPECIES_FILE, {})
    species[name] = template_audio_path
    _save_json(SPECIES_FILE, species)

def get_all_species():
    species = _load_json(SPECIES_FILE, {})
    return list(species.keys())

def get_template_path(species_name):
    species = _load_json(SPECIES_FILE, {})
    return species.get(species_name)

def get_birds_by_species(species_name):
    birds = _load_json(BIRDS_FILE, [])
    return [b for b in birds if b.get("species") == species_name]

def add_bird(name, species, location, audio_path):
    birds = _load_json(BIRDS_FILE, [])
    bird = {
        "id": str(uuid.uuid4()),
        "name": name,
        "species": species,
        "location": location,
        "audio_path": audio_path,
    }
    birds.append(bird)
    _save_json(BIRDS_FILE, birds)
    return bird["id"]