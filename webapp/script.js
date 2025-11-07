let questions = [];
let currentQ = 0;
let completedCount = 0;

let completedQuestions = {};

function updateQuestionList() {
    fetch('/api/results')
        .then(r => r.json())
        .then(results => {
            completedQuestions = results;
            const container = document.getElementById('questionListContainer');
            container.innerHTML = '';
            questions.forEach((q, idx) => {
                const item = document.createElement('div');
                item.className = 'question-list-item ' + (completedQuestions[q.id] ? 'completed' : 'incomplete');
                item.innerHTML = `<span>Q${idx+1}</span> <span>${completedQuestions[q.id] ? '✔️' : '❌'}</span>`;
                item.onclick = () => {
                    showQuestion(idx);
                    document.getElementById('status').innerText = '';
                    // Hide the question list
                    const listContainer = document.getElementById('questionListContainer');
                    listContainer.style.display = 'none';
                    document.getElementById('toggleListBtn').innerText = 'Show Question List';
                };
                container.appendChild(item);
            });
        });
}

function updateCompletedCounter() {
    fetch('/api/completed-count')
        .then(r => r.json())
        .then(data => {
            completedCount = data.count;
            document.getElementById('completedCounter').innerText = 
                `Completed: ${completedCount}/${questions.length}`;
        });
}

async function loadQuestions() {
    const res = await fetch('/api/questions');
    questions = await res.json();
    console.log(questions); // Debug: print all questions
    showQuestion(0);
    updateCompletedCounter();
    updateQuestionList();
    // Set up real-time updates
    setInterval(() => {
        updateCompletedCounter();
        updateQuestionList();
    }, 10000); // Update every 5 seconds
}

function showQuestion(idx) {
    if (idx < 0 || idx >= questions.length) return;
    currentQ = idx;
    const q = questions[idx];
    document.getElementById('questionBox').innerText = `Q${idx+1}: ${q.question}`;
    const choicesBox = document.getElementById('choicesBox');
    choicesBox.innerHTML = '';
    q.choices.forEach((choice, i) => {
        const label = document.createElement('label');
        const radio = document.createElement('input');
        radio.type = 'radio';
        radio.name = 'choice';
        radio.value = i;
        label.appendChild(radio);
        label.appendChild(document.createTextNode(' ' + choice));
        choicesBox.appendChild(label);
    });
    // Load answer if exists
    fetch(`/api/answer/${q.id}`)
        .then(r => r.json())
        .then(data => {
            if (data.answer !== null && data.answer !== undefined) {
                const radios = document.getElementsByName('choice');
                if (radios[data.answer]) radios[data.answer].checked = true;
            }
        });
    // Load video if available
    if (q.video_path) {
        document.getElementById('videoPlayer').src = `/api/video/${q.video_path.split('/').pop()}`;
    } else {
        document.getElementById('videoPlayer').src = '';
    }
    document.getElementById('qidInput').value = q.id;
}

document.getElementById('submitBtn').onclick = async function() {
    const q = questions[currentQ];
    const radios = document.getElementsByName('choice');
    let selected = null;
    for (let i = 0; i < radios.length; i++) {
        if (radios[i].checked) selected = i;
    }
    if (selected === null) {
        document.getElementById('status').innerText = 'Please select an answer.';
        return;
    }
    await fetch('/api/answer', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({question_id: q.id, answer: selected})
    });
    document.getElementById('status').innerText = 'Answer saved!';
    updateCompletedCounter(); // Update counter after saving answer
    updateQuestionList(); // Update question list after saving answer
}

document.getElementById('nextBtn').onclick = function() {
    const q = questions[currentQ];
    const radios = document.getElementsByName('choice');
    let selected = null;
    for (let i = 0; i < radios.length; i++) {
        if (radios[i].checked) selected = i;
    }
    if (selected !== null) {
        fetch('/api/answer', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({question_id: q.id, answer: selected})
        }).then(() => {
            updateCompletedCounter();
            updateQuestionList();
            if (currentQ < questions.length - 1) {
                showQuestion(currentQ + 1);
                document.getElementById('status').innerText = '';
            }
        });
    } else {
        if (currentQ < questions.length - 1) {
            showQuestion(currentQ + 1);
            document.getElementById('status').innerText = '';
        }
    }
}

document.getElementById('backBtn').onclick = function() {
    if (currentQ > 0) {
        showQuestion(currentQ - 1);
        document.getElementById('status').innerText = '';
    }
}

document.getElementById('gotoBtn').onclick = function() {
    const valRaw = document.getElementById('qidInput').value.trim();
    let idx = -1;
    // Try as index (1-based)
    if (/^\d+$/.test(valRaw)) {
        const num = parseInt(valRaw);
        if (num >= 1 && num <= questions.length) {
            idx = num - 1;
        }
    }
    // Try as string id if not found
    if (idx === -1) {
        idx = questions.findIndex(q => q.id === valRaw);
    }
    if (idx !== -1) {
        showQuestion(idx);
        document.getElementById('status').innerText = '';
    } else {
        document.getElementById('status').innerText = 'Question ID not found.';
    }
}

window.onload = loadQuestions;

// Toggle question list
document.getElementById('toggleListBtn').onclick = function() {
    const container = document.getElementById('questionListContainer');
    if (container.style.display === 'none') {
        container.style.display = 'block';
        document.getElementById('toggleListBtn').innerText = 'Hide Question List';
        updateQuestionList();
    } else {
        container.style.display = 'none';
        document.getElementById('toggleListBtn').innerText = 'Show Question List';
    }
};
