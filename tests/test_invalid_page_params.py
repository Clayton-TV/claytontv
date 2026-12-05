"""Invalid ``?page=`` values on the ORM-backed listings.

Malformed (``abc``), below-range (``0``, ``-1``) and above-range (``99999``)
pages must serve a real page (200, never a 500), report flags and the ``page``
prop for the page actually served, and describe that page, not the requested one.
Typesense search keeps its remote pagination contract and is not covered here;
the search tests run the ORM fallback (Typesense is disabled in test settings).
"""

import pytest

from tests.factories import (
    BibleBookFactory,
    ChannelFactory,
    DemographicFactory,
    MinistryFactory,
    SeriesFactory,
    SpeakerFactory,
    TopicFactory,
    VideoFactory,
)
from tests.utils import inertia_page

pytestmark = pytest.mark.django_db

PER_PAGE = 2
NUM_PAGES = 3  # 5 videos at 2 per page

# (raw page value, page that should be served)
INVALID_PAGES = [
    pytest.param("abc", 1, id="malformed"),
    pytest.param("0", 1, id="zero"),
    pytest.param("-1", 1, id="negative"),
    pytest.param("99999", NUM_PAGES, id="above-range"),
]


@pytest.fixture(autouse=True)
def small_pages(monkeypatch):
    monkeypatch.setattr("app.views.pagination_per_page", PER_PAGE)


def videos(count=5, **kwargs):
    return [VideoFactory(**kwargs) for _ in range(count)]


def assert_served(props, served, *, num_pages=NUM_PAGES):
    assert props["page"] == served
    assert props["has_prev_page"] is (served > 1)
    assert props["has_next_page"] is (served < num_pages)
    if "num_pages" in props:
        assert props["num_pages"] == num_pages


def get(client, url, raw):
    response = client.get(url, {"page": raw})
    assert response.status_code == 200
    return inertia_page(response)["props"]


def check_described(props, served, *, num_pages=NUM_PAGES):
    assert props["description"].endswith(f"(page {served} of {num_pages})")


@pytest.mark.parametrize(("raw", "served"), INVALID_PAGES)
class TestInvalidPages:
    def test_latest(self, client, raw, served):
        videos()
        props = get(client, "/latest/", raw)  # the feed has its own page size, so one page here
        assert_served(props, props["num_pages"] if raw == "99999" else 1, num_pages=props["num_pages"])

    def test_services(self, client, raw, served):
        videos(is_livestream=True)
        assert_served(get(client, "/livestreams/", raw), served)

    def test_faceted_browse(self, client, raw, served):
        videos()
        assert_served(get(client, "/browse/", raw), served)

    def test_series_index(self, client, raw, served):
        for n in range(5):
            SeriesFactory(name=f"S{n}").videos.add(VideoFactory())
        assert_served(get(client, "/series/", raw), served)

    def test_series_detail(self, client, raw, served):
        series = SeriesFactory(name="Long Series")
        series.videos.add(*videos(51))  # series detail pages at a fixed 50 per page
        props = get(client, f"/series/{series.id_number}", raw)
        served = 2 if raw == "99999" else 1
        assert_served(props, served, num_pages=2)
        assert props["page_start"] == (served - 1) * 50

    def test_channel(self, client, raw, served):
        channel = ChannelFactory(name="Chan")
        videos(channel=channel)
        props = get(client, "/channel/Chan", raw)
        assert_served(props, served)
        check_described(props, served)

    def test_audience(self, client, raw, served):
        kids = DemographicFactory(name="Kids")
        for v in videos():
            v.demographic.add(kids)
        props = get(client, "/audience/Kids", raw)
        assert_served(props, served)
        check_described(props, served)

    def test_ministry(self, client, raw, served):
        ministry = MinistryFactory(name="Youth")
        for v in videos():
            v.ministry.add(ministry)
        props = get(client, "/ministry/Youth", raw)
        assert_served(props, served)
        check_described(props, served)

    def test_topic(self, client, raw, served):
        topic = TopicFactory(name="Prayer")
        for v in videos():
            v.topic.add(topic)
        props = get(client, "/topic/Prayer", raw)
        assert_served(props, served)
        check_described(props, served)

    def test_bible_book(self, client, raw, served):
        book = BibleBookFactory(name="LUK", order="42", type="GOS", summary="Luke")
        for v in videos():
            v.bible_book.add(book)
        assert_served(get(client, "/book/LUK", raw), served)

    def test_speaker(self, client, raw, served):
        speaker = SpeakerFactory(name="Jane Doe")
        for v in videos():
            v.speaker.add(speaker)
        assert_served(get(client, "/speaker/Jane%20Doe", raw), served)

    def test_search_orm_fallback(self, client, raw, served):
        videos(name="Grace talk")
        response = client.get("/search", {"search": "grace", "page": raw})
        assert response.status_code == 200
        props = inertia_page(response)["props"]
        assert_served(props, served)
        check_described(props, served)


def test_search_categories_follow_the_served_page(client):
    """Below-range clamps to page 1, so the page-1-only categories still show."""
    videos(name="Grace talk")
    SeriesFactory(name="Grace series").videos.add(VideoFactory())

    clamped_to_first = inertia_page(client.get("/search", {"search": "grace", "page": "0"}))["props"]
    clamped_to_last = inertia_page(client.get("/search", {"search": "grace", "page": "99999"}))["props"]

    assert [c["name"] for c in clamped_to_first["categories"]] == ["Grace series"]
    assert "categories" not in clamped_to_last
