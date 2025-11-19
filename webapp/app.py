from flask import Flask, request, jsonify, send_from_directory, redirect
from flask_cors import CORS
import json
import os
import csv  # Add import for CSV handling

app = Flask(__name__)
CORS(app)

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(DATA_DIR,'..', 'public_test', 'public_test.json')
VIDEOS_DIR = os.path.join(DATA_DIR, '..', 'public_test', 'videos')
RESULTS_FILE = os.path.join(DATA_DIR, 'results.json')
VIDEO_BASE_URL = "https://dl-challenge.zalo.ai/2025/TrafficBuddyHZUTAXF"
LABELLED_FILE = os.path.join(DATA_DIR, '..', 'public_test', 'sign_labelled.csv')
KEYFRAMES_DIR = os.path.join(DATA_DIR, '..', 'public_test', 'keyframes_sign_only')

@app.route('/api/questions')
def get_questions():
    print("---get questions---")
    with open(QUESTIONS_FILE, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    return jsonify(questions["data"])

@app.route('/api/video/<path:video_path>')
def get_video(video_path):
    # return send_from_directory(VIDEOS_DIR, video_name)
    return redirect(f"{VIDEO_BASE_URL}/{video_path}")

@app.route('/api/answer', methods=['POST'])
def save_answer():
    data = request.json
    qid = str(data['id'])
    choices = ["A", "B", "C", "D"]
    answer = choices[data['answer']]
    # Load or create results file
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
            results = json.load(f)
    else:
        results = {}
    results[qid] = answer
    with open(RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    return jsonify({'success': True})

@app.route('/api/answer/<question_id>')
def get_answer(question_id):
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
            results = json.load(f)
        answer = results.get(str(question_id), None)
        answer = {
            'A': 0,
            'B': 1,
            'C': 2,
            'D': 3
        }[answer] if answer else None
    else:
        answer = None
    return jsonify({'answer': answer})

@app.route('/api/completed-count')
def get_completed_count():
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
            results = json.load(f)
        count = len(results)
    else:
        count = 0
    return jsonify({'count': count})

# Endpoint to get all results (completion status)
@app.route('/api/results')
def get_results():
    if os.path.exists(RESULTS_FILE):
        with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
            results = json.load(f)
    else:
        results = {}
    return jsonify(results)

@app.route('/api/correct-answers')
def get_correct_answers():
    correct_answers = {}
    if os.path.exists(LABELLED_FILE):
        with open(LABELLED_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                question_id = row['id']
                if row['correct'].strip():
                    is_correct = (row['correct'].strip().lower() == 'true')
                else:
                    is_correct = "not_labelled"
                correct_answers[question_id] = {
                    'correct': is_correct,
                    'label': row.get('label', ''),
                    'answer': row.get('answer', '')
                }
    return jsonify(correct_answers)

@app.route('/api/frames/<video_name>')
def get_frames(video_name):
    # Extract video name without extension
    video_name_no_ext = video_name.replace('.mp4', '')
    frames_dir = os.path.join(KEYFRAMES_DIR, video_name_no_ext)
    
    frames = []
    if os.path.exists(frames_dir) and os.path.isdir(frames_dir):
        # Get all jpg files and sort them
        frame_files = [f for f in os.listdir(frames_dir) if f.lower().endswith('.jpg')]
        frame_files.sort()
        frames = frame_files
    
    return jsonify({'frames': frames, 'video_name': video_name_no_ext})

@app.route('/api/frame/<video_name>/<frame_filename>')
def get_frame(video_name, frame_filename):
    # Extract video name without extension
    video_name_no_ext = video_name.replace('.mp4', '')
    frames_dir = os.path.join(KEYFRAMES_DIR, video_name_no_ext)
    return send_from_directory(frames_dir, frame_filename)

# Serve frontend
@app.route('/')
def index():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), filename)

if __name__ == '__main__':
    # Bind to 0.0.0.0 so the server is reachable from other machines and ngrok
    app.run(host='0.0.0.0', port=5000, debug=True)
