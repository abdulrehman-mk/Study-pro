"""
YouTube video suggestions for topics (SRS FR-52 to FR-57).

How a topic's videos are found:

1. The search text is the topic name with its course name for context
   (build_query), for example "Binary Search Tree Data Structures".
2. One YouTube search returns up to SEARCH_CANDIDATES videos, and one
   videos.list call adds each video's length, views, category, tags and
   full description. Together they cost 101 of the free 10,000 daily quota
   units, and results are cached per search (db.get_cached_videos), so this
   module only runs on a cache miss.
3. Every candidate is checked against the topic (rank_videos). Shorts,
   very long streams, music, gaming and entertainment videos, and videos
   whose title, tags or description do not name the topic are dropped. The
   rest are ranked by how closely they match the topic, then by whether
   they look like teaching videos, their length and their views, and the
   best MAX_RESULTS are kept.

Without an API key, or when the quota is used up, students still get
search links (search_links) that open the same search on YouTube and on
two free course sites, so the feature never shows unrelated videos.
"""

import html
import json
import math
import os
import re
import urllib.error
import urllib.parse
import urllib.request

SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"
VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"
ISO_DURATION = re.compile(r"^P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")
TIMEOUT_SECONDS = 8

# ---------------------------------------------------------------------------
# Configuration: change the rules here; nothing else needs editing.
# ---------------------------------------------------------------------------

SEARCH_CANDIDATES = 25  # videos asked for per search (the cost is the same for 1 or 50)
MAX_RESULTS = 8  # videos shown per topic
MIN_SECONDS = 120  # shorter videos are Shorts or clips
MAX_SECONDS = 4 * 3600  # longer ones are streams or whole-semester dumps
MIN_RELEVANCE = 0.5  # share of the topic's words a video must name

# YouTube category ids: teaching-type categories get a bonus, the others are dropped
GOOD_CATEGORIES = {"27", "28", "26"}  # Education, Science & Technology, Howto & Style
BAD_CATEGORIES = {"1", "2", "10", "15", "17", "19", "20", "23", "24", "43", "44"}
# Film, Autos, Music, Pets, Sports, Travel, Gaming, Comedy, Entertainment, Shows, Trailers

TEACHING_WORDS = set(
    """
    lecture lectures tutorial explained explanation lesson course introduction intro basics example
    examples solved problems class chapter concept concepts learn guide beginners overview theory
    fundamentals crash
    """.split()
)
OFF_TOPIC_WORDS = set(
    """
    #shorts shorts reaction prank meme funny song lyrics trailer asmr vlog
    """.split()
)

# Words that say nothing about the subject, left out when matching
STOPWORDS = set(
    """
    a an and are as at by for from how in into is it of on or the to vs what with your part unit
    week chapter lecture topic module lesson basic basics introduction intro overview i ii iii iv
    """.split()
)
# Topic names that only say where in a course they sit, such as "Introduction"
GENERIC_TOPICS = {"introduction", "intro", "overview", "basics", "fundamentals", "review", "revision", "summary"}

# Short names students and teachers use for common courses, accepted as
# naming the course. Keys are matched against the course name as words()
# writes it, so without a plural "s" ("calculu" for Calculus).
COURSE_ALIASES = {
    "database": {"dbms", "sql", "db", "rdbms"},
    "data structure": {"dsa", "algorithm"},
    "object oriented": {"oop", "oops"},
    "operating system": {"os"},
    "computer network": {"networking", "cn"},
    "digital logic": {"dld"},
    "artificial intelligence": {"ai"},
    "machine learning": {"ml"},
    "software engineering": {"se"},
    "programming": {"coding", "code"},
    "calculu": {"math", "maths"},
    "statistic": {"stats", "probability"},
}

# Free course sites offered next to YouTube when suggestions are off
LINK_SITES = (
    ("YouTube", "https://www.youtube.com/results?search_query={q}"),
    ("Khan Academy", "https://www.khanacademy.org/search?page_search_query={q}"),
    ("MIT OpenCourseWare", "https://ocw.mit.edu/search/?q={q}"),
)


class YouTubeError(Exception):
    """The search failed; the message is safe to show to the student."""


def is_youtube_configured():
    return bool(os.getenv("YOUTUBE_API_KEY", "").strip())


# ---------------------------------------------------------------------------
# Building the search
# ---------------------------------------------------------------------------

_LEADING_NUMBER = re.compile(
    r"^\s*(?:(?:week|unit|chapter|lecture|lec|module|part|topic|ch)\.?\s*)?\d+[\d.]*\s*[:.)\-]*\s*", re.I
)


def clean_topic_name(name):
    """A topic name without numbering such as "Week 3:" or "2.1", which only confuses a search."""
    cleaned = _LEADING_NUMBER.sub("", name or "").strip(" -:.")
    return cleaned or (name or "").strip()


def words(text):
    """Lower-case words of ``text`` with a light plural ending removed, so "Trees" matches "tree"."""
    out = []
    for w in re.findall(r"[a-z0-9+#]+", (text or "").lower()):
        if len(w) > 3 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


def key_words(text):
    """The words of ``text`` that carry meaning, in order, without repeats."""
    seen = []
    for w in words(text):
        if w not in STOPWORDS and w not in seen and (len(w) > 1 or w in {"c", "r"}):
            seen.append(w)
    return seen


def build_query(topic_name, course_name):
    """
    What is searched for a topic: the topic name and the course name for
    context, without words the two share. A generic topic such as
    "Introduction" becomes "introduction to <course>".
    """
    topic = clean_topic_name(topic_name)
    course = (course_name or "").strip()
    if topic.lower() in GENERIC_TOPICS:
        return f"{topic.lower()} to {course}".strip()
    topic_words = set(words(topic))
    extra = [w for w in course.split() if not set(words(w)) <= topic_words]
    return " ".join([topic, *extra]).strip()


def search_links(query):
    """Links that run ``query`` on YouTube and on free course sites (no API key needed)."""
    q = urllib.parse.quote_plus(query)
    return [{"label": label, "url": url.format(q=q)} for label, url in LINK_SITES]


# ---------------------------------------------------------------------------
# Calling YouTube
# ---------------------------------------------------------------------------


def _get_json(url, params):
    query = urllib.parse.urlencode({**params, "key": os.getenv("YOUTUBE_API_KEY", "").strip()})
    with urllib.request.urlopen(f"{url}?{query}", timeout=TIMEOUT_SECONDS) as response:
        return json.load(response)


def search_videos(query, topic_name=None, course_name=None):
    """
    Up to MAX_RESULTS videos for ``query`` that match the topic, best first.
    ``topic_name`` and ``course_name`` say what the videos must be about;
    without them the query itself is used. Each video is a dict with videoId,
    title, channelTitle, publishedAt, thumbnailUrl, durationSeconds and
    viewCount (the last two None when YouTube does not give them).
    """
    try:
        data = _get_json(
            SEARCH_URL,
            {
                "part": "snippet",
                "type": "video",
                "q": query,
                "maxResults": SEARCH_CANDIDATES,
                "safeSearch": "strict",
                "videoEmbeddable": "true",
                "relevanceLanguage": "en",
            },
        )
    except urllib.error.HTTPError as e:
        # 400 is an invalid key; 403 a used-up daily quota or a key without this API
        if e.code in (400, 403):
            raise YouTubeError(
                "YouTube search is unavailable right now: the daily quota is used up or the API key is not valid."
            ) from e
        raise YouTubeError("YouTube search failed. Please try again later.") from e
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise YouTubeError("YouTube could not be reached. Please try again later.") from e

    candidates = []
    for item in data.get("items", []):
        video_id = item.get("id", {}).get("videoId")
        snippet = item.get("snippet", {})
        if not video_id or snippet.get("liveBroadcastContent", "none") != "none":
            continue
        thumbnails = snippet.get("thumbnails", {})
        thumb = thumbnails.get("medium") or thumbnails.get("default") or {}
        candidates.append(
            {
                "videoId": video_id,
                # The API returns HTML-escaped text; React escapes it again on display
                "title": html.unescape(snippet.get("title", "")),
                "channelTitle": html.unescape(snippet.get("channelTitle", "")),
                "publishedAt": snippet.get("publishedAt"),
                "thumbnailUrl": thumb.get("url"),
                "durationSeconds": None,
                "viewCount": None,
                "_description": html.unescape(snippet.get("description", "")),
                "_tags": [],
                "_category": None,
            }
        )
    _add_details(candidates)
    return rank_videos(candidates, topic_name or query, course_name or "")


def parse_duration(value):
    """Seconds in an ISO 8601 duration such as PT1H2M3S; None if not understood."""
    match = ISO_DURATION.match(value or "")
    if not match or not any(match.groups()):
        return None
    days, hours, minutes, seconds = (int(g or 0) for g in match.groups())
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def _add_details(videos):
    """
    Fill in length, views, category, tags and the full description with one
    videos.list call (1 quota unit). Best effort: on any failure the videos
    keep what the search gave.
    """
    if not videos:
        return
    try:
        data = _get_json(
            VIDEOS_URL,
            {"part": "snippet,contentDetails,statistics", "id": ",".join(v["videoId"] for v in videos)},
        )
    except (urllib.error.URLError, TimeoutError, ValueError):
        return
    details = {item.get("id"): item for item in data.get("items", [])}
    for video in videos:
        item = details.get(video["videoId"])
        if not item:
            continue
        snippet = item.get("snippet", {})
        video["durationSeconds"] = parse_duration(item.get("contentDetails", {}).get("duration"))
        views = item.get("statistics", {}).get("viewCount")
        video["viewCount"] = int(views) if str(views or "").isdigit() else None
        video["_description"] = html.unescape(snippet.get("description") or video["_description"])
        video["_tags"] = [str(t) for t in snippet.get("tags", [])][:40]
        video["_category"] = snippet.get("categoryId")


# ---------------------------------------------------------------------------
# Checking and ranking
# ---------------------------------------------------------------------------


def _share(needed, found):
    return sum(1 for w in needed if w in found) / len(needed) if needed else 0.0


def score_video(video, topic_name, course_name):
    """
    How well ``video`` suits the topic, or None when it should not be shown.
    The score is mostly how much of the topic the title names, then the
    tags and description, the course, teaching words, length and views.
    """
    seconds = video.get("durationSeconds")
    if seconds is not None and not MIN_SECONDS <= seconds <= MAX_SECONDS:
        return None
    if video.get("_category") in BAD_CATEGORIES:
        return None
    title_words = set(words(video["title"]))
    if OFF_TOPIC_WORDS & set(re.findall(r"[#\w]+", video["title"].lower())):
        return None

    topic = clean_topic_name(topic_name)
    topic_words = key_words(topic) or key_words(course_name)
    course_words = [w for w in key_words(course_name) if w not in topic_words]
    other_words = set(words(" ".join([video.get("_description", ""), *video.get("_tags", [])])))
    all_words = title_words | other_words

    in_title = _share(topic_words, title_words)
    # An abbreviation in the title, such as BST for Binary Search Tree, names nearly all of the topic
    initials = "".join(w[0] for w in topic_words)
    if len(topic_words) >= 2 and initials in title_words:
        in_title = max(in_title, 0.9)
    anywhere = max(in_title, _share(topic_words, all_words))
    relevance = 0.7 * in_title + 0.3 * anywhere
    if relevance < MIN_RELEVANCE or anywhere < MIN_RELEVANCE:
        return None
    course_match = _share(course_words, all_words) if course_words else 1.0
    course_text = " ".join(words(course_name))
    if any(key in course_text and set(words(" ".join(aliases))) & all_words for key, aliases in COURSE_ALIASES.items()):
        course_match = max(course_match, 0.5)
    # A one-word topic such as "Trees" or "Normalization" means different
    # things in different subjects, so the course must show up as well
    if len(topic_words) <= 1 and course_words and course_match == 0:
        return None

    score = relevance
    score += 0.25 * course_match
    score += 0.1 if title_words & TEACHING_WORDS else 0
    score += 0.1 if video.get("_category") in GOOD_CATEGORIES else 0
    if seconds is not None:
        score += 0.1 if 5 * 60 <= seconds <= 60 * 60 else 0
    views = video.get("viewCount")
    if views:
        score += 0.1 * min(1.0, math.log10(views + 1) / 6)
    return round(score, 3)


def rank_videos(candidates, topic_name, course_name):
    """The suitable candidates, best first, at most MAX_RESULTS, without internal fields."""
    scored = []
    for position, video in enumerate(candidates):
        score = score_video(video, topic_name, course_name)
        if score is not None:
            # YouTube's own order breaks ties
            scored.append((-score, position, video))
    scored.sort(key=lambda s: (s[0], s[1]))
    return [{k: v for k, v in video.items() if not k.startswith("_")} for _, _, video in scored[:MAX_RESULTS]]
