"""Video suggestions: the search text, the topic check and the ranking. YouTube itself is mocked."""

import io
import json
import urllib.error

import pytest

import youtube_service as yt


def video(vid, title, seconds=900, views=100_000, category="27", description="", tags=()):
    return {
        "videoId": vid,
        "title": title,
        "channelTitle": "Channel",
        "durationSeconds": seconds,
        "viewCount": views,
        "_description": description,
        "_tags": list(tags),
        "_category": category,
    }


@pytest.mark.parametrize(
    "topic, course, expected",
    [
        ("Binary Search Trees", "Data Structures", "Binary Search Trees Data Structures"),
        ("Week 3: Normalization", "Database Systems", "Normalization Database Systems"),
        ("2.1 Limits and Continuity", "Calculus", "Limits and Continuity Calculus"),
        ("Introduction", "Calculus I", "introduction to Calculus I"),
        ("SQL Joins", "Database Systems", "SQL Joins Database Systems"),
        # Words the course shares with the topic are not repeated
        ("Data Types", "Data Structures", "Data Types Structures"),
    ],
)
def test_build_query(topic, course, expected):
    assert yt.build_query(topic, course) == expected


def test_off_topic_videos_are_dropped():
    candidates = [
        video("a1", "Binary Search Tree - Insertion and Deletion | Data Structures", 1120, 2_400_000),
        video("a2", "Binary Search Trees in 100 seconds #shorts", 58),
        video("a3", "Lofi beats to study data structures to", 7800, category="10"),
        video("a4", "Linked List in Data Structures | Full Lecture", 2400, description="linked lists"),
        video("a5", "Minecraft but every tree is a binary search tree", 900, category="20"),
        video("a6", "Binary search tree live coding 8 hours", 8 * 3600 + 300, category="28"),
        video("a7", "BST tutorial: insert and delete", 1500, description="data structures", tags=["bst"]),
    ]
    ranked = [v["videoId"] for v in yt.rank_videos(candidates, "Binary Search Trees", "Data Structures")]
    assert ranked[0] == "a1"
    assert set(ranked) == {"a1", "a7"}  # the abbreviation BST counts as the topic


def test_one_word_topic_needs_its_course():
    candidates = [
        video("n1", "Database Normalization 1NF 2NF 3NF Explained", 1680, 3_000_000),
        video("n2", "Normalization in DBMS | 1NF, 2NF, 3NF, BCNF", 720, description="dbms lecture"),
        video("n3", "Audio Loudness Normalization Tutorial", 540, category="26", description="audio levels"),
        video("n4", "Batch Normalization in Deep Learning", 840, category="28", description="neural networks"),
    ]
    ranked = [v["videoId"] for v in yt.rank_videos(candidates, "Normalization", "Database Systems")]
    assert ranked == ["n1", "n2"]


def test_results_are_capped_and_internal_fields_hidden():
    candidates = [video(f"v{i:02d}", f"Graph Traversal BFS DFS part {i}", 600 + i) for i in range(20)]
    ranked = yt.rank_videos(candidates, "Graph Traversal", "Data Structures")
    assert len(ranked) == yt.MAX_RESULTS
    assert all(not k.startswith("_") for v in ranked for k in v)


def test_search_links_need_no_key():
    links = yt.search_links("Normalization Database Systems")
    assert [link["label"] for link in links] == ["YouTube", "Khan Academy", "MIT OpenCourseWare"]
    assert links[0]["url"].endswith("search_query=Normalization+Database+Systems")


def fake_urlopen(responses):
    def opener(url, timeout=None):
        assert "q=" in url or "id=" in url
        body = responses["search" if "/search?" in url else "videos"]
        return io.BytesIO(json.dumps(body).encode())

    return opener


def test_search_videos_with_mocked_youtube(monkeypatch):
    search = {
        "items": [
            {
                "id": {"videoId": "x1"},
                "snippet": {"title": "Hashing in Data Structures &amp; Hash Tables", "channelTitle": "Uni"},
            },
            {"id": {"videoId": "x2"}, "snippet": {"title": "Hash browns recipe", "channelTitle": "Cook"}},
            {"id": {"videoId": "x3"}, "snippet": {"title": "Hashing live", "liveBroadcastContent": "live"}},
        ]
    }
    details = {
        "items": [
            {
                "id": "x1",
                "snippet": {"categoryId": "27", "description": "hash table lecture"},
                "contentDetails": {"duration": "PT22M"},
                "statistics": {"viewCount": "50000"},
            },
            {
                "id": "x2",
                "snippet": {"categoryId": "26", "description": "food"},
                "contentDetails": {"duration": "PT8M"},
                "statistics": {"viewCount": "9000"},
            },
        ]
    }
    monkeypatch.setenv("YOUTUBE_API_KEY", "test")
    monkeypatch.setattr(yt.urllib.request, "urlopen", fake_urlopen({"search": search, "videos": details}))
    result = yt.search_videos("Hashing Data Structures", "Hashing", "Data Structures")
    assert [v["videoId"] for v in result] == ["x1"]
    assert result[0]["title"] == "Hashing in Data Structures & Hash Tables"
    assert result[0]["durationSeconds"] == 1320


def test_quota_error_is_explained(monkeypatch):
    def refuse(url, timeout=None):
        raise urllib.error.HTTPError(url, 403, "quotaExceeded", {}, None)

    monkeypatch.setenv("YOUTUBE_API_KEY", "test")
    monkeypatch.setattr(yt.urllib.request, "urlopen", refuse)
    with pytest.raises(yt.YouTubeError, match="quota"):
        yt.search_videos("Hashing Data Structures")
