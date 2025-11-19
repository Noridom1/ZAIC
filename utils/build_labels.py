import json
import re
import sys
from pathlib import Path


def extract_answer_letter(answer):
    """
    Extract the letter (A, B, C, D) from an answer string.
    Examples:
        "B. Sai" -> "B"
        "C. Đi thẳng, rẽ trái và rẽ phải" -> "C"
        "A. Đúng" -> "A"
    """
    if not answer:
        return None
    
    # Match the first letter (A-D) followed by a period and space
    match = re.match(r'^([A-D])\.', answer.strip())
    if match:
        return match.group(1)
    
    # Fallback: just get the first character if it's A-D
    first_char = answer.strip()[0].upper()
    if first_char in ['A', 'B', 'C', 'D']:
        return first_char
    
    return None


def build_results_json(input_file, output_file=None):
    """
    Build a results.json file from an input JSON file.
    
    Args:
        input_file: Path to input JSON file with __count__ and data array
        output_file: Path to output JSON file (defaults to results.json in same directory)
    """
    # Read input JSON file
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Extract data array
    if 'data' not in data:
        raise ValueError("Input JSON must contain a 'data' field")
    
    items = data['data']
    
    # Build results dictionary: id -> answer letter
    results = {}
    for item in items:
        if 'id' not in item:
            continue
        
        item_id = item['id']
        
        # Extract answer letter
        if 'answer' in item:
            answer_letter = extract_answer_letter(item['answer'])
            if answer_letter:
                results[item_id] = answer_letter
            else:
                print(f"Warning: Could not extract answer letter for {item_id}: {item.get('answer')}")
        else:
            print(f"Warning: No answer field found for {item_id}")
    
    # Determine output file path
    if output_file is None:
        input_path = Path(input_file)
        output_file = input_path.parent / 'results.json'
    
    # Write results to output file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"Successfully created {output_file} with {len(results)} entries")
    return output_file


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python build_labels.py <input_json_file> [output_json_file]")
        print("Example: python build_labels.py public_test/public_test.json")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        build_results_json(input_file, output_file)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

