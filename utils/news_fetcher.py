import requests
import os

def fetch_agri_news(api_key):
    """
    Fetches latest agriculture news from NewsAPI.org.
    Returns a list of dictionaries with title, description, url, and image.
    """
    if not api_key:
        return []

    url = "https://newsapi.org/v2/everything"
    params = {
        'q': 'agriculture india OR farming technology',
        'sortBy': 'publishedAt',
        'language': 'en',
        'pageSize': 4,
        'apiKey': api_key
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            articles = []
            for item in data.get('articles', []):
                # Filter out articles with removed content
                if item.get('title') == '[Removed]': 
                    continue
                    
                articles.append({
                    'title': item.get('title'),
                    'description': item.get('description') or "Click to read more about this topic.",
                    'url': item.get('url'),
                    'image': item.get('urlToImage') or 'https://images.unsplash.com/photo-1625246333195-bf4346bbdb17?q=80&w=600&auto=format&fit=crop' # Fallback image
                })
            return articles
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []

    return []
