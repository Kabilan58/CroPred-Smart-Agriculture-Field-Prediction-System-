// Wait for both window load and Lottie library
function initAnimation() {
  // FIRST CHECK: Only show animation on home/index page
  const currentPath = window.location.pathname;
  const isHomePage =
    currentPath === "/" ||
    currentPath === "/home" ||
    currentPath.includes("index") ||
    currentPath === "";

  if (!isHomePage) {
    // Not on home page - hide overlay immediately if it exists
    const overlay = document.getElementById("startup-overlay");
    const mainContent = document.getElementById("main-content");
    if (overlay) {
      overlay.style.display = "none";
      overlay.classList.remove("active");
    }
    document.documentElement.classList.remove("anim-active");
    if (mainContent) {
      mainContent.style.display = "block";
      mainContent.style.opacity = "1";
      mainContent.style.transform = "none";
      mainContent.style.animation = "none";
    }
    return;
  }

  // On home page - activate overlay
  const overlay = document.getElementById("startup-overlay");
  if (overlay) {
    overlay.style.display = "flex";
    overlay.classList.add("active");
  }

  const mainContent = document.getElementById("main-content");
  const fadeLayer = document.getElementById("fade-layer");
  const progressBar = document.getElementById("progress-bar");
  const progressLabel = document.getElementById("progress-label");
  const sparkle = document.querySelector(".leaf-sparkle");
  const robotMotion = document.getElementById("robot-motion");

  // Safety check - if elements don't exist, show content immediately
  if (!overlay || !mainContent) {
    document.documentElement.classList.remove("anim-active");
    if (mainContent) {
      mainContent.style.display = "block";
      mainContent.style.opacity = "1";
      mainContent.style.transform = "none";
      mainContent.style.animation = "none";
    }
    return;
  }

  // Check if this is a fresh page load or reload (not navigation from sub-page)
  function shouldShowAnimation() {
    // Get navigation type
    const navEntry = performance.getEntriesByType("navigation")[0];
    const navType = navEntry ? navEntry.type : "navigate";
    const referrer = document.referrer;
    const currentHost = window.location.host;
    const referrerHost = referrer ? new URL(referrer).host : "";

    // Show animation if:
    // 1. Page reload (F5 or refresh button)
    if (navType === "reload") {
      return true;
    }

    // 2. Direct visit (no referrer or external referrer)
    if (!referrer || referrerHost !== currentHost) {
      return true;
    }

    // 3. Check sessionStorage - if we navigated from another page in this session, don't show
    const fromSubPage = sessionStorage.getItem("navigated_from_subpage");
    if (fromSubPage === "true") {
      sessionStorage.removeItem("navigated_from_subpage"); // Clear flag
      return false; // Don't show - user came from sub-page
    }

    // 4. Fresh navigate (typing URL, bookmark, etc.)
    if (navType === "navigate" && (!referrer || referrerHost !== currentHost)) {
      return true;
    }

    // Default: show on fresh loads
    return true;
  }

  // Check if we should show animation
  if (!shouldShowAnimation()) {
    document.documentElement.classList.remove("anim-active");
    if (overlay) overlay.style.display = "none";
    if (mainContent) {
      mainContent.style.display = "block";
      mainContent.style.opacity = "1";
      mainContent.style.transform = "none";
      mainContent.style.animation = "none";
    }
    return;
  }

  let anim = null;
  let animationComplete = false;
  let manualProgress = null;

  // Fallback manual progress function
  function startManualProgress() {
    if (manualProgress) return; // Already started

    let progress = 0;
    const duration = 3000; // Increased to 3.0s for smoother fallback
    const interval = 50; // Update every 50ms
    const increment = 100 / (duration / interval);

    manualProgress = setInterval(() => {
      progress += increment;
      if (progress > 100) progress = 100;

      if (progressBar) progressBar.style.width = progress + "%";
      if (progressLabel) progressLabel.textContent = Math.floor(progress) + "%";

      // Progress bar color sync
      if (progressBar) {
        if (progress < 40) progressBar.style.background = "#2ecc71";
        else if (progress < 80) progressBar.style.background = "#f1c40f";
        else progressBar.style.background = "#3498db";
      }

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

  // Load robot video
  const robotVideo = document.getElementById("robot-video");
  if (!robotVideo) {
    console.warn("Robot video not found, using fallback animation");
    startManualProgress();
    return;
  }

  console.log("Loading robot video");

  // Setup video event listeners
  function setupVideoListeners() {
    let lastTime = -1;
    let stallCounter = 0;

    // Safety timeout - ensure animation completes even if video has issues
    // Reduced from 12000 to 5000ms for responsiveness
    const safetyTimeout = setTimeout(() => {
      if (!animationComplete) {
        console.warn("Video timeout reached (5s), completing manually");
        animationComplete = true;
        
        // Force completion visual
        if (progressBar) progressBar.style.width = "100%";
        if (progressLabel) progressLabel.textContent = "100%";
        
        completeAnimation();
      }
    }, 5000); 

    // Update progress based on video time
    const progressUpdate = setInterval(() => {
      if (animationComplete || !robotVideo) {
        clearInterval(progressUpdate);
        return;
      }

      // STALL DETECTION: If video is supposedly playing but time isn't moving
      if (!robotVideo.paused && robotVideo.currentTime === lastTime) {
          stallCounter++;
          if (stallCounter > 20) { // 20 * 100ms = 2 seconds of stall
             console.warn("Video stalled detected, switching to manual progress");
             clearInterval(progressUpdate);
             clearTimeout(safetyTimeout); // Clear the long timeout
             if (!manualProgress) startManualProgress();
             return;
          }
      } else {
          stallCounter = 0;
          lastTime = robotVideo.currentTime;
      }

      if (robotVideo.readyState >= 2) {
        // HAVE_CURRENT_DATA
        const currentTime = robotVideo.currentTime;
        const duration = robotVideo.duration;

        if (duration > 0) {
          const percent = Math.floor((currentTime / duration) * 100);

          // Update progress
          if (progressBar) progressBar.style.width = percent + "%";
          if (progressLabel) progressLabel.textContent = percent + "%";

          // Progress bar color sync
          if (progressBar) {
            if (percent < 40)
              progressBar.style.background = "#2ecc71"; // green
            else if (percent < 80)
              progressBar.style.background = "#f1c40f"; // yellow
            else progressBar.style.background = "#3498db"; // blue
          }

          // Leaf sparkle at 50% progress
          if (sparkle && percent >= 50 && percent < 55) {
            sparkle.style.opacity = 1;
            sparkle.style.transform = "translateX(-50%) scale(1.5)";
            setTimeout(() => {
              sparkle.style.opacity = 0;
              sparkle.style.transform = "translateX(-50%) scale(0.2)";
            }, 300);
          }

          // Robot bounce at 80% progress
          if (robotMotion) {
            if (percent >= 80) {
              robotMotion.style.transform = "translateY(-15px)";
            } else {
              robotMotion.style.transform = "translateY(0)";
            }
          }

          // End animation when video completes
          if (percent >= 100 && !animationComplete) {
            animationComplete = true;
            clearTimeout(safetyTimeout);
            clearInterval(progressUpdate);
            completeAnimation();
          }
        }
      }
    }, 100); // Update every 100ms

    // Handle video ended
    robotVideo.addEventListener("ended", () => {
      console.log("Video ended");
      clearInterval(progressUpdate);
      clearTimeout(safetyTimeout);
      if (!animationComplete) {
        animationComplete = true;
        if (progressBar) progressBar.style.width = "100%";
        if (progressLabel) progressLabel.textContent = "100%";
        completeAnimation();
      }
    });

    // Handle video errors
    robotVideo.addEventListener("error", (e) => {
      console.error("Video error:", e);
      clearInterval(progressUpdate);
      clearTimeout(safetyTimeout);
      if (!animationComplete) {
        animationComplete = true;
        if (!manualProgress) {
          startManualProgress();
        }
      }
    });

    // Handle video can play
    robotVideo.addEventListener("canplay", () => {
      console.log("Video can play, duration:", robotVideo.duration);
      try {
        robotVideo.play().catch((err) => {
          console.error("Error playing video:", err);
          if (!manualProgress) {
            startManualProgress();
          }
        });
      } catch (e) {
        console.error("Error in play() call:", e);
        if (!manualProgress) {
          startManualProgress();
        }
      }
    });

    // Handle video loaded
    robotVideo.addEventListener("loadeddata", () => {
      console.log("Video data loaded");
    });
  }

  // Setup video listeners
  setupVideoListeners();

  // Try to play video
  robotVideo.load(); // Reload to ensure it starts
  robotVideo.play().catch((err) => {
    console.warn("Autoplay prevented, trying to play:", err);
    // If autoplay fails, start manual progress
    if (!manualProgress) {
      startManualProgress();
    }
  });

  function completeAnimation() {
    if (manualProgress) {
      clearInterval(manualProgress);
      manualProgress = null;
    }

    const overlay = document.getElementById("startup-overlay");
    const mainContent = document.getElementById("main-content");

    // Pause for 1.5 seconds to let users see the robot and "Hi there" message
    setTimeout(() => {
      if (fadeLayer) fadeLayer.classList.add("show");

      setTimeout(() => {
        // CRITICAL: Remove the class that hides main content via CSS !important
        document.documentElement.classList.remove("anim-active");
        sessionStorage.setItem("startupAnimationPlayed", "true");

        if (overlay) {
          overlay.classList.add("hide-overlay");
          overlay.classList.remove("active");
        }
        if (mainContent) {
          mainContent.style.display = "block";
          // Add animation class for smooth entry
          mainContent.classList.add("content-fade-in");
          // Ensure opacity is handled by keyframes
          mainContent.style.opacity = "1";

          // CLEANUP: Remove animation class after it finishes (800ms) to unblock stacking context for Modals
          setTimeout(() => {
            mainContent.classList.remove("content-fade-in");
            mainContent.style.transform = "none";
            mainContent.style.animation = "none";
          }, 600);
        }

        setTimeout(() => {
          if (overlay) overlay.style.display = "none";
        }, 400);
      }, 500);
    }, 1000); // Increased to 1000ms for better viewing
  }
}

// Initialize when DOM is ready (Faster than window.load)
document.addEventListener("DOMContentLoaded", function () {
  initAnimation();
});

// Mark navigation from sub-pages (add this to all sub-page links)
document.addEventListener("DOMContentLoaded", function () {
  // Check if we're on a sub-page (not index/home)
  const currentPath = window.location.pathname;
  const isHomePage =
    currentPath === "/" ||
    currentPath === "/home" ||
    currentPath.includes("index");

  if (!isHomePage) {
    // We're on a sub-page, mark links to home
    const homeLinks = document.querySelectorAll(
      'a[href="/"], a[href="/home"], a[href*="home"]',
    );
    homeLinks.forEach((link) => {
      link.addEventListener("click", function () {
        sessionStorage.setItem("navigated_from_subpage", "true");
      });
    });
  }

  // Also hide overlay immediately on non-home pages
  if (!isHomePage) {
    document.documentElement.classList.remove("anim-active");
    const overlay = document.getElementById("startup-overlay");
    const mainContent = document.getElementById("main-content");
    if (overlay) {
      overlay.style.display = "none";
      overlay.classList.remove("active");
    }
    if (mainContent) {
      mainContent.style.display = "block";
      mainContent.style.opacity = "1";
      mainContent.style.transform = "none";
      mainContent.style.animation = "none";
    }
  }
});
