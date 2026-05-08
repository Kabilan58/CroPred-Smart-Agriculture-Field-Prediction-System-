// Wait for window/DOMContentLoaded to initialize
function init() {
  const isActive = document.documentElement.classList.contains('anim-active');
  const overlay = document.getElementById("startup-overlay");
  const mainContent = document.getElementById("main-content");

  if (!isActive) {
    // ABORT: The head script decided to skip animation
    if (overlay) overlay.style.display = "none";
    if (mainContent) {
      mainContent.style.display = "block";
      mainContent.style.removeProperty('display');
    }
    console.log("Animation skipped via head script");
    return;
  }

  // PROCEED: Animation is active
  initAnimation();
}

function initAnimation() {
  const overlay = document.getElementById("startup-overlay");
  const mainContent = document.getElementById("main-content");
  const fadeLayer = document.getElementById("fade-layer");
  const progressBar = document.getElementById("progress-bar");
  const progressLabel = document.getElementById("progress-label");
  const sparkle = document.querySelector(".leaf-sparkle");
  const robotMotion = document.getElementById("robot-motion");
  const robotVideo = document.getElementById("robot-video");

  if (!overlay || !mainContent) return;

  // Force scroll to top
  window.scrollTo(0, 0);

  let animationComplete = false;
  let manualProgress = null;

  function startManualProgress() {
    if (manualProgress) return;
    let progress = 0;
    const duration = 6000;
    const interval = 50;
    const increment = 100 / (duration / interval);

    manualProgress = setInterval(() => {
      progress += increment;
      if (progress > 100) progress = 100;
      if (progressBar) progressBar.style.width = progress + "%";
      if (progressLabel) progressLabel.textContent = Math.floor(progress) + "%";

      if (progress >= 100) {
        clearInterval(manualProgress);
        manualProgress = null;
        if (!animationComplete) {
          animationComplete = true;
          completeAnimation();
        }
      }
    }, interval);
  }

  function completeAnimation() {
    if (manualProgress) {
      clearInterval(manualProgress);
      manualProgress = null;
    }

    // Mark as played for this session
    sessionStorage.setItem('startupAnimationPlayed', 'true');

    setTimeout(() => {
      if (fadeLayer) fadeLayer.classList.add("show");

      setTimeout(() => {
        if (overlay) overlay.classList.add("hide-overlay");

        // Remove active class and add skipping class to trigger the CSS fade-in
        document.documentElement.classList.remove('anim-active');
        document.documentElement.classList.add('anim-skipping');

        if (mainContent) {
          // No need for display: block here, the class handles it
          window.scrollTo(0, 0);
        }

        setTimeout(() => {
          if (overlay) overlay.style.display = "none";
        }, 600);
      }, 800);
    }, 1500);
  }

  if (!robotVideo) {
    startManualProgress();
    return;
  }

  // Video listeners
  const safetyTimeout = setTimeout(() => {
    if (!animationComplete) {
      animationComplete = true;
      completeAnimation();
    }
  }, 12000);

  const progressUpdate = setInterval(() => {
    if (animationComplete) {
      clearInterval(progressUpdate);
      return;
    }
    if (robotVideo.readyState >= 2) {
      const percent = Math.floor((robotVideo.currentTime / robotVideo.duration) * 100);
      if (progressBar) progressBar.style.width = percent + "%";
      if (progressLabel) progressLabel.textContent = percent + "%";

      if (sparkle && percent >= 50 && percent < 55) {
        sparkle.style.opacity = 1;
        setTimeout(() => sparkle.style.opacity = 0, 300);
      }
      if (robotMotion) {
        robotMotion.style.transform = percent >= 80 ? "translateY(-15px)" : "translateY(0)";
      }
    }
  }, 100);

  robotVideo.addEventListener("ended", () => {
    clearInterval(progressUpdate);
    clearTimeout(safetyTimeout);
    if (!animationComplete) {
      animationComplete = true;
      completeAnimation();
    }
  });

  robotVideo.addEventListener("error", () => {
    clearInterval(progressUpdate);
    clearTimeout(safetyTimeout);
    if (!animationComplete && !manualProgress) startManualProgress();
  });

  robotVideo.load();
  robotVideo.play().catch(() => {
    if (!manualProgress) startManualProgress();
  });
}

// Initialization flow
if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}
window.addEventListener("load", init);
