/**
 * market_marquee.js
 * Fetches market prices from /api/market-prices and updates the ticker.
 */
document.addEventListener("DOMContentLoaded", function () {
    const priceText = document.getElementById("priceText");
    if (!priceText) return;

    function fetchMarketPrices() {
        fetch('/api/market-prices')
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success' && data.data.length > 0) {
                    // Format: "Crop: ₹Price/Unit | ..."
                    const tickerContent = data.data.map(item => 
                        `<span style="color: #000; font-weight: bold;">${item.crop}</span>: <span style="color: #28a745;">₹${item.price}</span>`
                    ).join(" &nbsp;&nbsp;|&nbsp;&nbsp; ");
                    
                    priceText.innerHTML = tickerContent;
                } else {
                    priceText.innerHTML = "Market data currently unavailable. Retrying...";
                }
            })
            .catch(error => {
                console.error("Error fetching market prices:", error);
                priceText.innerText = "Unable to load market prices.";
            });
    }

    // Initial Fetch
    fetchMarketPrices();

    // Specific logic for Pause/Play buttons if they exist
    const pauseBtn = document.getElementById('pauseBtn');
    const playBtn = document.getElementById('playBtn');
    
    if(pauseBtn && playBtn) {
        pauseBtn.addEventListener('click', () => {
            priceText.style.animationPlayState = 'paused';
            pauseBtn.style.display = 'none';
            playBtn.style.display = 'inline-block';
        });
        
        playBtn.addEventListener('click', () => {
            priceText.style.animationPlayState = 'running';
            playBtn.style.display = 'none';
            pauseBtn.style.display = 'inline-block';
        });
    }
});
