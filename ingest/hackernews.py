# ingest/hackernews.py
import time
import requests

HACKER_NEWS_TOP = "https://hacker-news.firebaseio.com/v0/topstories.json"
HACKER_NEWS_ITEM = "https://hacker-news.firebaseio.com/v0/item/{id}.json"

# Your local API endpoints
LOCAL_API_POSTS = "http://127.0.0.1:8000/posts"
LOCAL_API_CLASSIFY = "http://127.0.0.1:8000/classify/{post_id}"

def fetch_top_ids(limit=20):
    try:
        ids = requests.get(HACKER_NEWS_TOP, timeout=10).json()
        return ids[:limit]
    except Exception as e:
        print("[collector] error fetching top story ids:", e)
        return []

def fetch_item(item_id):
    try:
        url = HACKER_NEWS_ITEM.format(id=item_id)
        return requests.get(url, timeout=10).json()
    except Exception as e:
        print(f"[collector] error fetching item {item_id}:", e)
        return None

def classify_via_api(post_id: int):
    try:
        url = LOCAL_API_CLASSIFY.format(post_id=post_id)
        r = requests.post(url, timeout=30)
        if r.status_code == 200:
            data = r.json()
            print(f"[collector] classified id={post_id} -> {data.get('hate_label')} ({data.get('hate_score')})")
        else:
            print("[collector] classify failed:", r.status_code, r.text)
    except Exception as e:
        print("[collector] error calling classify:", e)

def post_to_api(text, url, source="hackernews"):
    payload = {
        "text": text[:1000],
        "url": url,
        "source": source
    }
    try:
        r = requests.post(LOCAL_API_POSTS, json=payload, timeout=10)
        if r.status_code == 200:
            data = r.json()
            pid = data["id"]
            print(f"[collector] added: {pid} | {data['text'][:60]}...")
            # NEW: auto-classify right away
            classify_via_api(pid)
        else:
            print("[collector] API rejected item:", r.status_code, r.text)
    except Exception as e:
        print("[collector] error posting to API:", e)

def loop(interval_sec=60):
    seen = set()
    while True:
        print("[collector] polling Hacker News…")
        for sid in fetch_top_ids(limit=20):
            if sid in seen:
                continue
            item = fetch_item(sid)
            if not item:
                continue
            title = item.get("title")
            url = item.get("url")
            if title:
                post_to_api(text=title, url=url, source="hackernews")
                seen.add(sid)
        time.sleep(interval_sec)

if __name__ == "__main__":
    loop(interval_sec=60)