let questions = [];
let currentQ = 0;
let completedCount = 0;

let completedQuestions = {};
let correctQuestions = {};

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
                item.innerHTML = `<span>Q${idx + 1}</span> <span>${completedQuestions[q.id] ? '✔️' : '❌'}</span>`;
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

function updateCorrectList() {
    fetch('/api/correct-answers') // Ensure this endpoint returns correct data
        .then(r => {
            if (!r.ok) {
                throw new Error('Failed to fetch correct/incorrect data');
            }
            return r.json();
        })
        .then(data => {
            correctQuestions = data;
            const container = document.getElementById('correctListContainer');
            container.innerHTML = ''; // Clear previous content
            questions.forEach((q, idx) => {
                const questionData = correctQuestions[q.id];
                let status, label, answer;
                if (questionData && typeof questionData === 'object') {
                    status = questionData.correct;
                    label = questionData.label || '';
                    answer = questionData.answer || '';
                } else {
                    // Backward compatibility: if data is still in old format
                    status = questionData;
                    label = '';
                    answer = '';
                }
                const item = document.createElement('div');
                let appendix;
                if (status === "not_labelled") {
                    appendix = 'not_labelled';
                }
                else {
                    appendix = (status ? 'correct' : 'incorrect');
                }
                item.className = 'correct-list-item ' + appendix;
                // Display both label and answer
                const labelText = label ? `Label: ${label}` : '';
                const answerText = answer ? `Answer: ${answer}` : '';
                const infoText = [labelText, answerText].filter(t => t).join(' | ');
                item.innerHTML = `<span>Q${idx + 1}</span> <span>${status === "not_labelled" ? '❓' : status ? '✔️' : '❌'}</span>${infoText ? `<span style="margin-left: 8px; font-size: 0.9em; color: #666;">${infoText}</span>` : ''}`;
                item.onclick = () => {
                    showQuestion(idx);
                    document.getElementById('status').innerText = '';
                    // Hide the correct list
                    const listContainer = document.getElementById('correctListContainer');
                    listContainer.style.display = 'none';
                    document.getElementById('toggleCorrectListBtn').innerText = 'Show Correct/Incorrect List';
                };
                container.appendChild(item);
            });
        })
        .catch(err => {
            console.error('Error updating correct list:', err);
            document.getElementById('correctListContainer').innerText = 'Failed to load correct/incorrect data.';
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
    updateCorrectList(); // Update correct/incorrect list
    // Set up real-time updates
    setInterval(() => {
        updateCompletedCounter();
        updateQuestionList();
        updateCorrectList(); // Periodically update correct/incorrect list
    }, 10000); // Update every 10 seconds
}

function showQuestion(idx) {
    if (idx < 0 || idx >= questions.length) return;
    currentQ = idx;
    const q = questions[idx];
    document.getElementById('questionBox').innerText = `Q${idx + 1}: ${q.question}`;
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
    // Load and display answer from CSV (label and answer columns)
    const answerInfoDiv = document.getElementById('answerInfo');
    fetch('/api/correct-answers')
        .then(r => r.json())
        .then(data => {
            const questionData = data[q.id];
            if (questionData && typeof questionData === 'object') {
                const answer = questionData.answer || '';
                const label = questionData.label || '';
                let answerText = '';
                if (answer) {
                    answerText = `Answer: ${answer}`;
                }
                if (label) {
                    answerText += answerText ? ` | Label: ${label}` : `Label: ${label}`;
                }
                if (answerText) {
                    answerInfoDiv.innerHTML = `<strong>${answerText}</strong>`;
                    answerInfoDiv.style.display = 'block';
                } else {
                    answerInfoDiv.style.display = 'none';
                }
            } else {
                answerInfoDiv.style.display = 'none';
            }
        })
        .catch(err => {
            console.error('Error loading answer data:', err);
            answerInfoDiv.style.display = 'none';
        });
    // Load video if available
    if (q.video_path) {
        document.getElementById('videoPlayer').src = `/api/video/${q.video_path}`;
        // Extract video name from video_path (everything after "public_test/videos/")
        const videoName = q.video_path.split('public_test/videos/')[1] || q.video_path.split('/').pop();
        loadFrames(videoName);
    } else {
        document.getElementById('videoPlayer').src = '';
        clearFrames();
    }
    document.getElementById('qidInput').value = q.id;
}

function loadFrames(videoName) {
    const framesContainer = document.getElementById('framesContainer');
    framesContainer.innerHTML = '<div class="frames-list"></div>';
    const framesList = framesContainer.querySelector('.frames-list');

    fetch(`/api/frames/${videoName}`)
        .then(r => r.json())
        .then(data => {
            if (data.frames && data.frames.length > 0) {
                data.frames.forEach(frameFilename => {
                    const frameItem = document.createElement('div');
                    frameItem.className = 'frame-item';
                    const img = document.createElement('img');
                    img.src = `/api/frame/${videoName}/${frameFilename}`;
                    img.alt = frameFilename;
                    img.loading = 'lazy';
                    img.style.cursor = 'pointer';
                    // Add click handler to open modal
                    img.onclick = () => openImageModal(img.src, frameFilename);
                    frameItem.appendChild(img);
                    framesList.appendChild(frameItem);
                });
            } else {
                framesContainer.innerHTML = '<div style="padding: 8px; color: #666;">No frames available for this video.</div>';
            }
        })
        .catch(err => {
            console.error('Error loading frames:', err);
            framesContainer.innerHTML = '<div style="padding: 8px; color: #c62828;">Failed to load frames.</div>';
        });
}

let currentZoom = 1;

function openImageModal(imageSrc, imageAlt) {
    const modal = document.getElementById('imageModal');
    const modalImg = document.getElementById('modalImage');
    const caption = modal.querySelector('.modal-caption');

    // Reset zoom
    currentZoom = 1;
    modalImg.style.transform = 'scale(1)';
    modalImg.style.transition = 'transform 0.3s ease';

    modal.style.display = 'flex';
    modalImg.src = imageSrc;
    modalImg.alt = imageAlt;
    caption.textContent = imageAlt;
}

function closeImageModal() {
    const modal = document.getElementById('imageModal');
    modal.style.display = 'none';
}

function clearFrames() {
    const framesContainer = document.getElementById('framesContainer');
    framesContainer.innerHTML = '';
}

document.getElementById('submitBtn').onclick = async function () {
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
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question_id: q.id, answer: selected })
    });
    document.getElementById('status').innerText = 'Answer saved!';
    updateCompletedCounter(); // Update counter after saving answer
    updateQuestionList(); // Update question list after saving answer
}

document.getElementById('nextBtn').onclick = function () {
    const q = questions[currentQ];
    const radios = document.getElementsByName('choice');
    let selected = null;
    for (let i = 0; i < radios.length; i++) {
        if (radios[i].checked) selected = i;
    }
    if (selected !== null) {
        fetch('/api/answer', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question_id: q.id, answer: selected })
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

document.getElementById('backBtn').onclick = function () {
    if (currentQ > 0) {
        showQuestion(currentQ - 1);
        document.getElementById('status').innerText = '';
    }
}

document.getElementById('gotoBtn').onclick = function () {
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

window.onload = function () {
    loadQuestions();
    // Initially hide the toggle button since panel is visible
    document.getElementById('toggleRightPanelBtn').classList.add('hidden');
};

// Toggle question list
document.getElementById('toggleListBtn').onclick = function () {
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

// Toggle correct/incorrect list
document.getElementById('toggleCorrectListBtn').onclick = function () {
    const container = document.getElementById('correctListContainer');
    if (container.style.display === 'none' || container.style.display === '') {
        container.style.display = 'block';
        document.getElementById('toggleCorrectListBtn').innerText = 'Hide Correct/Incorrect List';
        updateCorrectList(); // Ensure the list is updated when shown
    } else {
        container.style.display = 'none';
        document.getElementById('toggleCorrectListBtn').innerText = 'Show Correct/Incorrect List';
    }
};

// Toggle right panel
function toggleRightPanel() {
    const rightPanel = document.getElementById('rightPanel');
    const leftPanel = document.querySelector('.left');
    const toggleBtn = document.getElementById('toggleRightPanelBtn');

    if (rightPanel.classList.contains('hidden')) {
        // Show panel
        rightPanel.classList.remove('hidden');
        leftPanel.classList.remove('expanded');
        toggleBtn.classList.add('hidden');
    } else {
        // Hide panel
        rightPanel.classList.add('hidden');
        leftPanel.classList.add('expanded');
        toggleBtn.classList.remove('hidden');
    }
}

document.getElementById('toggleRightPanelBtn').onclick = toggleRightPanel;
document.getElementById('closeRightPanelBtn').onclick = toggleRightPanel;

// Image modal functionality
let imageModal, modalImage, modalClose;

// Initialize modal elements after DOM is loaded
window.addEventListener('DOMContentLoaded', function () {
    imageModal = document.getElementById('imageModal');
    modalImage = document.getElementById('modalImage');
    modalClose = document.querySelector('.modal-close');

    if (modalClose) {
        // Close modal when clicking the X
        modalClose.onclick = closeImageModal;
    }

    if (imageModal) {
        // Close modal when clicking outside the image (on the dark background)
        imageModal.onclick = function (event) {
            if (event.target === imageModal) {
                closeImageModal();
            }
        };
    }

    if (modalImage) {
        // Prevent modal from closing when clicking on the image
        modalImage.onclick = function (event) {
            event.stopPropagation();
        };

        // Zoom functionality with mouse wheel
        modalImage.onwheel = function (event) {
            event.preventDefault();
            event.stopPropagation();
            const delta = event.deltaY > 0 ? -0.1 : 0.1;
            currentZoom = Math.max(0.5, Math.min(5, currentZoom + delta));
            modalImage.style.transform = `scale(${currentZoom})`;
        };
    }
});

// Close modal with Escape key
document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
        const modal = document.getElementById('imageModal');
        if (modal && modal.style.display === 'flex') {
            closeImageModal();
        }
    }
});
