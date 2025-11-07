import csv


import json
import csv
import random
from pathlib import Path

choices_4 = ["A", "B", "C", "D"]
choices_2 = ["A", "B"]


SUBMISSION_PATH = r'submissions\4b_us_sign.csv'
LABEL_PATH = r'public_test\results.json'
JSON_OUT_PATH = r'public_test\public_test_labelled.json'
CSV_OUT_PATH = r'public_test\sign_labelled.csv'
ANS_PATH = r'public_test\sign_labelled.csv'


def calc_score(ANS_PATH):
    with open(ANS_PATH, 'r', encoding='utf-8') as f:
        reader = list(csv.DictReader(f))
    num_correct = sum(1 for row in reader if row.get('correct', '').strip().lower() == "true")
    total = sum(1 for row in reader if row.get('correct', ''))
    if total == 0:
        print("No valid rows")
    else:
        print(f"Score: {num_correct}/{total} = {num_correct / total}")


rows_out = []

# with open(INPUT_CSV, "r", encoding="utf-8") as f:
#     reader = list(csv.DictReader(f))
#     for row in reader:
#         ans = row["answer"].strip()
#         if ans == "":
#             # If you know question type (2-choice vs 4-choice),
#             # choose from both, otherwise default to 4
#             row["answer"] = random.choice(choices_4)
#         rows_out.append(row)

# # write new CSV
# with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
#     writer = csv.DictWriter(f, fieldnames=["id", "answer"])
#     writer.writeheader()
#     writer.writerows(rows_out)

# print(f"Randomized missing answers. Saved to {OUTPUT}")
def label(test_path, ans_path):
    with open(test_path, "r", encoding="utf-8") as f:
        questions = json.load(f)
    with open(ans_path, "r", encoding="utf-8") as f:
        ans = json.load(f)

    for q in questions.get("data", []):
        key = str(q.get("id"))
        if key in ans:
            q["label"] = ans[key]

    with open(test_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)

def json2csv(JSON_PATH, model_ans_path, out_path):
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        questions = json.load(f)
    data = questions.get("data")

    id_2_q = { str(q.get("id")): q for q in data}
    
    with open(model_ans_path, "r", encoding="utf-8") as f:
        reader = list(csv.DictReader(f))

    for row in reader:
        id = row["id"].strip()
        ans = row["answer"].strip()
        if id not in id_2_q:
            continue
        q = id_2_q[id]
        q['answer'] = ans
        q['correct'] = ("" if q.get('label') == None else ans == q['label'])
            
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)

    fieldnames = ["id", "answer", "label", "correct"]

    with open(out_path, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for q in questions['data']:
            row = {
                "id": q.get("id", ""),
                "answer": q.get("answer", ""),
                "label": q.get("label", ""),
                "correct": q.get("correct", "")
            }
            writer.writerow(row)

if __name__ == "__main__":
    label(JSON_OUT_PATH, LABEL_PATH)
    json2csv(JSON_OUT_PATH, SUBMISSION_PATH, CSV_OUT_PATH)
    calc_score(ANS_PATH)






    