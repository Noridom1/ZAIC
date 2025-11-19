import json
import csv
import random
from pathlib import Path

choices_4 = ["A", "B", "C", "D"]
choices_2 = ["A", "B"]


SUBMISSION_PATH = r'submissions\answers_2.csv'
LABEL_PATH = r'webapp\results.json'
JSON_OUT_PATH = r'public_test\public_test_labelled.json'
CSV_OUT_PATH = r'public_test\sign_labelled.csv'
# ANS_PATH = r'public_test\sign_labelled.csv'


def calc_score(submission_path, label_path):
    """
    Calculate accuracy score by comparing submission CSV with ground truth JSON.
    
    Args:
        submission_path: Path to CSV file with columns (id, answer)
        label_path: Path to JSON file with ground truth answers {id: answer}
    """
    # Read submission CSV
    if not Path(submission_path).exists():
        raise FileNotFoundError(f"Submission file not found: {submission_path}")
    if not Path(label_path).exists():
        raise FileNotFoundError(f"Label file not found: {label_path}")
    
    with open(submission_path, 'r', encoding='utf-8') as f:
        submissions = list(csv.DictReader(f))
    
    # Read ground truth labels
    with open(label_path, 'r', encoding='utf-8') as f:
        labels = json.load(f)
    
    # Compare submissions with ground truth
    num_correct = 0
    total = 0
    missing_ids = []
    
    for row in submissions:
        qid = row['id'].strip()
        predicted_answer = row['answer'].strip().upper()
        
        if qid not in labels:
            missing_ids.append(qid)
            continue
        
        ground_truth = labels[qid].strip().upper()
        total += 1
        
        if predicted_answer == ground_truth:
            num_correct += 1
    
    if total == 0:
        print("No valid comparisons found")
        if missing_ids:
            print(f"Missing IDs in labels: {missing_ids[:10]}...")
    else:
        accuracy = num_correct / total
        print(f"Score: {num_correct}/{total} = {accuracy:.4f} ({accuracy*100:.2f}%)")
        if missing_ids:
            print(f"Warning: {len(missing_ids)} submission IDs not found in labels")
    
    return num_correct, total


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
    """Add labels from ans_path JSON to questions in test_path JSON file."""
    if not Path(test_path).exists():
        raise FileNotFoundError(f"Input JSON file not found: {test_path}")
    if not Path(ans_path).exists():
        raise FileNotFoundError(f"Answer/label file not found: {ans_path}")
    
    with open(test_path, "r", encoding="utf-8") as f:
        questions = json.load(f)
    with open(ans_path, "r", encoding="utf-8") as f:
        ans = json.load(f)

    labeled_count = 0
    for q in questions.get("data", []):
        key = str(q.get("id"))
        if key in ans:
            q["label"] = ans[key]
            labeled_count += 1

    with open(test_path, "w", encoding="utf-8") as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)
    
    print(f"Labeled {labeled_count} out of {len(questions.get('data', []))} questions")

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
        # Set correct to True/False boolean, which will be written as True/False strings in CSV
        q['correct'] = ('' if q.get('label') is None else ans == q['label'])
            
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
    # calc_score(SUBMISSION_PATH, LABEL_PATH)
    label(JSON_OUT_PATH, LABEL_PATH)
    json2csv(JSON_OUT_PATH, SUBMISSION_PATH, CSV_OUT_PATH)
# 





    