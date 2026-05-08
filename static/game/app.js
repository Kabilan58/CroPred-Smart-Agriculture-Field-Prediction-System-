const zones = document.querySelectorAll('.zone');
const overlay = document.getElementById('gameOverlay');
const scoreEl = document.getElementById('score');
const accuracyEl = document.getElementById('accuracy');
const timerEl = document.getElementById('timer');
const statusEl = document.getElementById('status');
const exitBtn = document.querySelector('button'); // Capture the exit button

let score = 0;
let attempts = 0;
let correctHits = 0;

let timeLeft = 60; // Better duration
let activeZone = null;
let gameTimer = null;
let stressTimer = null;
let stressSpeed = 1000;
let isGameActive = false;

function startGame() {
  overlay.classList.remove('hidden');

  score = 0;
  attempts = 0;
  correctHits = 0;
  timeLeft = 60;
  stressSpeed = 1000;
  isGameActive = true;

  scoreEl.textContent = 'Score: 0';
  accuracyEl.textContent = 'Accuracy: 0%';
  timerEl.textContent = '1:00';
  statusEl.textContent = 'Monitor the field...';
  statusEl.style.color = '#33691e';

  // Reset zones
  zones.forEach(z => {
    z.style.backgroundColor = '';
    z.className = 'zone';
    z.dataset.active = 'false';
  });

  if (exitBtn) exitBtn.textContent = "|||";

  clearInterval(gameTimer);
  clearInterval(stressTimer);

  gameTimer = setInterval(() => {
    timeLeft--;

    const m = Math.floor(timeLeft / 60);
    const s = timeLeft % 60;
    timerEl.textContent = `${m}:${s.toString().padStart(2, '0')}`;

    // Color time red if low
    if (timeLeft < 10) timerEl.style.color = 'red';
    else timerEl.style.color = 'inherit';

    // Difficulty ramp-up
    if (timeLeft === 30) {
      stressSpeed = 700;
      clearInterval(stressTimer);
      stressTimer = setInterval(showStressZone, stressSpeed);
      statusEl.textContent = 'Heat wave! Stress increasing!';
      statusEl.style.color = '#e65100';
    }

    if (timeLeft <= 0) endGame();
  }, 1000);

  stressTimer = setInterval(showStressZone, stressSpeed);
}

function showStressZone() {
  if (!isGameActive) return;

  zones.forEach(z => {
    z.style.backgroundColor = ''; // Reset inline style
    z.classList.remove('watered');
    z.dataset.active = 'false';
  });

  const index = Math.floor(Math.random() * zones.length);
  activeZone = zones[index];
  activeZone.dataset.active = 'true';
  // Style handled by CSS [data-active="true"]
  statusEl.textContent = '⚠️ Crop Heat Stress! Irrigate now!';
  statusEl.style.color = '#d32f2f';
}

zones.forEach(zone => {
  zone.addEventListener('click', () => {
    if (!isGameActive) return;

    attempts++;

    if (zone.dataset.active === 'true') {
      correctHits++;
      score += 10;

      // Visual feedback
      zone.classList.add('watered');
      statusEl.textContent = '💧 Irrigation Successful!';
      statusEl.style.color = '#2e7d32';

      zone.dataset.active = 'false';

      // Reset stress timer to give instant satisfaction
      clearInterval(stressTimer);
      stressTimer = setInterval(showStressZone, stressSpeed);

    } else {
      score = Math.max(0, score - 5);
      statusEl.textContent = '❌ Water waste! Crop not stressed.';
      statusEl.style.color = '#c62828';
      zone.style.animation = 'shake 0.5s';
      setTimeout(() => zone.style.animation = '', 500);
    }

    scoreEl.textContent = 'Score: ' + score;
    accuracyEl.textContent =
      'Accuracy: ' + Math.round((correctHits / attempts) * 100 || 0) + '%';
  });
});

function endGame() {
  clearInterval(gameTimer);
  clearInterval(stressTimer);
  isGameActive = false;

  const finalAccuracy = Math.round((correctHits / attempts) * 100 || 0);
  statusEl.innerHTML = `<b>Game Over!</b> Score: ${score} | Accuracy: ${finalAccuracy}%`;

  // Removed Play Again logic - button remains "Exit Game"
}

function closeGame() {
  // Original close function logic (kept for compatibility)
  // In our template, this is overridden or handled by the wrapper
  // But we stop timers anyway
  clearInterval(gameTimer);
  clearInterval(stressTimer);
  isGameActive = false;
}
