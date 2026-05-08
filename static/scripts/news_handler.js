document.addEventListener("DOMContentLoaded", function () {
    const newsContainer = document.getElementById("news-grid");
    if (!newsContainer) return;

    fetch('/api/news')
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success' && data.data.length > 0) {
                newsContainer.innerHTML = ''; // Clear loading state
                
                data.data.forEach(news => {
                    const col = document.createElement('div');
                    col.className = 'col-md-4 mb-4';
                    
                    const card = document.createElement('div');
                    card.className = 'card h-100 shadow-sm news-card';
                    card.style.borderRadius = '15px';
                    card.style.overflow = 'hidden';
                    card.style.transition = 'transform 0.3s ease';
                    
                    // Hover effect logic
                    card.onmouseenter = function() { this.style.transform = 'translateY(-5px)'; };
                    card.onmouseleave = function() { this.style.transform = 'translateY(0)'; };

                    const img = document.createElement('img');
                    img.src = news.image;
                    img.className = 'card-img-top';
                    img.alt = news.title;
                    img.style.height = '200px';
                    img.style.objectFit = 'cover';

                    const body = document.createElement('div');
                    body.className = 'card-body d-flex flex-column';
                    
                    const title = document.createElement('h5');
                    title.className = 'card-title font-weight-bold';
                    title.style.fontSize = '1.1rem';
                    title.textContent = news.title;

                    const desc = document.createElement('p');
                    desc.className = 'card-text flex-grow-1 text-muted';
                    desc.style.fontSize = '0.9rem';
                    // Truncate description
                    const truncDesc = news.description.length > 100 ? news.description.substring(0, 100) + '...' : news.description;
                    desc.textContent = truncDesc;

                    const link = document.createElement('a');
                    link.href = news.url;
                    link.target = '_blank';
                    link.className = 'btn btn-sm btn-outline-success mt-3 align-self-start';
                    link.textContent = 'Read More';

                    body.appendChild(title);
                    body.appendChild(desc);
                    body.appendChild(link);
                    
                    card.appendChild(img);
                    card.appendChild(body);
                    col.appendChild(card);
                    
                    newsContainer.appendChild(col);
                });
            } else {
                newsContainer.innerHTML = '<p class="text-center w-100 text-muted">Latest news currently unavailable.</p>';
            }
        })
        .catch(error => {
            console.error("Error loading news:", error);
            newsContainer.innerHTML = '<p class="text-center w-100 text-muted">Failed to load news.</p>';
        });
});
