import json
import re

TITLE_2_SIGN_TYPE = {
    "B" : "Biển cấm",
    "C" : "Biển cảnh báo",
    "D" : "Biển hiệu lệnh",
    "E" : "Biển chỉ dẫn"
}

MAP_PATH = "traffic_signs.json"
LAW_PATH = "vlsp2025_law.json"
METADATA_PATH = "traffic_signs_updated.json"


def find_law_title_for_label(label, law_data):
    for entry in law_data:
        if label in entry["title"]:
            return entry
    return None

# -----------------------
# Extract mapping {code → name}
# -----------------------
def extract_names_by_code(title):
    CODE_PATTERN = r"[A-Z]\.\d+[a-zA-Z0-9]*|[A-Z]\.\d+-\d+"

    mapping = {}

    # 1️⃣ Find parts after "biển số" (case-insensitive)
    parts = re.findall(r'biển số\s+([^\“\"]+)', title, flags=re.IGNORECASE)

    codes = []
    for part in parts:
        # Remove parentheses like (a,b)
        part_clean = re.sub(r'\(.*?\)', '', part)
        codes_in_part = re.findall(CODE_PATTERN, part_clean)
        codes.extend(codes_in_part)

    # 2️⃣ Extract quoted names (both “ ” and "")
    names = re.findall(r'[“"](.*?)[”"]', title)

    # 3️⃣ Map codes → names
    for i, code in enumerate(codes):
        if i < len(names):
            mapping[code] = names[i]
        else:
            # fallback: assign last available name
            mapping[code] = names[-1] if names else title

    return mapping

def update_sign_metadata(MAP_PATH, LAW_PATH, METADATA_PATH):
    
    with open(MAP_PATH, "r", encoding="utf-8") as f:
        sign_meta = json.load(f)

    with open(LAW_PATH, "r", encoding="utf-8") as f:
        law_data = json.load(f)[0]["articles"]
    for label, entry in sign_meta["vi"].items():
        law_entry = find_law_title_for_label(label, law_data)
        if not law_entry:
            continue

        mapping = extract_names_by_code(law_entry["title"])

        # Substring match fallback
        official_name = None
        for code, name in mapping.items():
            if code.endswith(label):  
                official_name = name
                break

        # If mapping empty or no match, fallback to title
        if official_name is None:
            if mapping:
                official_name = next(iter(mapping.values()))
            else:
                official_name = law_entry["title"]

        entry["name"] = official_name
        entry["description"] = law_entry["text"]

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(sign_meta["vi"], f, ensure_ascii=False, indent=4)
    print("Done.")

def map_sign_type(title):
    # Extract first letter before the dot: e.g. "D" from "D.3 …"
    match = re.match(r"([A-Z])\.", title)
    type =  ""
    if match:
        letter = match.group(1)
        type = TITLE_2_SIGN_TYPE.get(letter, "Không rõ")
    else:
        type = "Không rõ"
    return type

def add_type(METADATA_PATH, LAW_PATH):
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        sign_meta = json.load(f)

    with open(LAW_PATH, "r", encoding="utf-8") as f:
        law_data = json.load(f)[0]["articles"]

    for label, entry in sign_meta.items():
        law_entry = find_law_title_for_label(label, law_data)
        if not law_entry:
            entry["type"] = "Không rõ"
            continue

        title = law_entry["title"].strip()
        type = map_sign_type(title)
        entry["type"] = type

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(sign_meta, f, ensure_ascii=False, indent=4)

    print("Added type ✓")

if __name__ == '__main__':
    add_type(METADATA_PATH, LAW_PATH)
