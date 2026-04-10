import requests
from datetime import datetime
import time
import os
import json
headers = {"User-Agent": "TrendPulse/1.0"}
# get top story ids
def top_story_ids(limit=500):
 try:
  response = requests.get('https://hacker-news.firebaseio.com/v0/topstories.json', headers=headers)
  response.raise_for_status()
  # print(response.status_code)
  story_ids = response.json()
  print(story_ids[:limit])
  return story_ids[:limit]
 except requests.RequestException as e:
  print(f"Not able to fetch story id: {e}")
# get story details
def get_story_details(story_id):
   try:
        response = requests.get(f'https://hacker-news.firebaseio.com/v0/item/{story_id}.json', headers=headers)
        response.raise_for_status()
        # print(response.status_code)
        return response.json()   # returns the single story object
   except requests.RequestException as e:
        print(f"Error fetching story {story_id}: {e}")
# category
categories = {"technology": ["AI", "software", "tech", "code", "computer", "data", "cloud", "API", "GPU", "LLM"],
            "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
            "sports": ["NFL", "NBA", "FIFA", "sport", "game", "team", "player", "league", "championship"],
            "science": ["research", "study", "space", "physics", "biology", "discovery", "NASA", "genome"],
            "entertainment": ["movie", "film", "music", "Netflix", "game", "book", "show", "award", "streaming"]}
def assign_category(title):
  if not title:
    return None
  title_lowercase = title.lower()
  for category, keywords in categories.items():
    for keyword in keywords:
      if keyword.lower() in title_lowercase:
        return category
  return None
def extract_fields(story, category):
 return {"post_id": story.get("id"),
         "title": story.get("title"),
         "category": category,
         "score": story.get("score"),
         "num_comments": story.get("descendants"),
         "author": story.get("by"),
         "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
def story_collection(story_ids):
 stories_collected = []
 category_counts = {cat: 0 for cat in categories.keys()}
 for category in categories.keys():
  for story_id in story_ids:
            story = get_story_details(story_id)
            if not story:
                continue
            assigned_category = assign_category(story.get("title", ""))
            if assigned_category != category:
                continue
            if category_counts[category] >= 25:
                break
            story_data = extract_fields(story, category)
            stories_collected.append(story_data)
            category_counts[category] += 1
            # print(story_data)
  time.sleep(2)
 return stories_collected
story_ids = top_story_ids(limit=500)
stories_collected = story_collection(story_ids)
os.makedirs("data", exist_ok=True)
file = f"data/trends_{datetime.now().strftime('%Y%m%d')}.json"
with open(file, "w", encoding="utf-8") as f:
  json.dump(stories_collected, f, indent = 2)
print(f"Collected {len(stories_collected)} stories. Saved to {file}")