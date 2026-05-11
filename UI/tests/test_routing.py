from services.query_router import route_query


def test_route_query_to_timeline():
    assert route_query("show me the admission date timeline") == "timeline"
