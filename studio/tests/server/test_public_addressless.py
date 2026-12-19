"""A request that came through an edge that hides the visitor's address (a `via` header, no believed address): the limits count by the person alone.
All addresses and ids here are made up."""
import pytest

from server import public

VIA = {"via": "2.0 Caddy"}
PEER = ("10.0.132.128", 4000)


@pytest.fixture(autouse=True)
def env(monkeypatch, tmp_path):
    monkeypatch.setenv("STUDIO_HOME", str(tmp_path))  # the counts file lives in the test's own folder
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_CLIENT_ADDRESS_HEADER", "cf-connecting-ip")
    monkeypatch.delenv("STUDIO_TRUST_PROXY", raising=False)
    public.reset_limits()
    yield
    public.reset_limits()


def admit(pid, headers, now=1000.0):
    ip = public.caller_address({"client": PEER}, headers)
    return public.admit_reading(pid, ip, False, now)


def test_a1_twelve_persons_through_via_are_all_admitted():
    for i in range(12):
        admit(f"person-{i}", dict(VIA), now=1000.0 + i * 61)  # spaced: the minute limit is not what is tested here


def test_a2_one_person_through_via_is_refused_at_the_eleventh():
    for i in range(10):
        admit("one", dict(VIA), now=1000.0 + i * 61)
    with pytest.raises(public.Refused) as e:
        admit("one", dict(VIA), now=1000.0 + 10 * 61)
    assert e.value.status == 402


def test_a3_a_forged_cf_connecting_ip_behind_via_is_not_used_and_not_counted():
    h = {**VIA, "cf-connecting-ip": "192.0.2.99"}
    assert public.caller_address({"client": PEER}, h) == ""
    admit("p1", h)
    assert public._free_load()["addrs"] == {}
    assert public._addr_hash("192.0.2.99") not in public._minute


def test_a4_cf_connecting_ip_without_via_is_counted_by_that_address():
    h = {"cf-connecting-ip": "192.0.2.50"}
    assert public.caller_address({"client": PEER}, h) == "192.0.2.50"
    admit("p1", h)
    assert public._free_load()["addrs"] == {public._addr_hash("192.0.2.50"): 1}
    assert public.used("other", public._addr_hash("192.0.2.50")) == 1


def test_a4b_no_via_and_no_header_is_counted_by_the_peer_as_today():
    assert public.caller_address({"client": PEER}, {}) == PEER[0]


def test_a5_the_seventh_reading_in_a_minute_by_one_person_is_429_and_seven_persons_are_admitted():
    for i in range(6):
        admit("solo", dict(VIA), now=1000.0 + i)
    with pytest.raises(public.Refused) as e:
        admit("solo", dict(VIA), now=1007.0)
    assert e.value.status == 429
    public.reset_limits()
    for i in range(7):
        admit(f"many-{i}", dict(VIA), now=1000.0 + i)


def test_a6_give_back_takes_back_exactly_what_was_counted():
    t = admit("gb", dict(VIA))
    assert public._free_load()["people"]["gb"] == 1 and len(public._minute[t["minute"][0]]) == 1
    public.give_back(t)
    assert public._free_load()["people"]["gb"] == 0 and not public._minute[t["minute"][0]]
    assert public._free_load()["addrs"] == {}


def test_a7_the_free_readings_left_for_a_new_person_through_via_is_ten_after_others_used_theirs():
    for i in range(10):
        admit("heavy", dict(VIA), now=1000.0 + i * 61)
    ip = public.caller_address({"client": PEER}, dict(VIA))
    assert public.FREE_READINGS - public.used("newcomer", ip and public._addr_hash(ip)) == 10


def test_a8_via_with_trust_proxy_keeps_the_proxy_header(monkeypatch):
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    assert public.caller_address({"client": PEER}, {**VIA, "x-forwarded-for": "198.51.100.4"}) == "198.51.100.4"


def test_a9_the_operator_route_says_whether_an_address_is_believed(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "op-made-up")
    c = make_client()
    j = c.get("/api/operator/request", headers={"authorization": "Bearer op-made-up", **VIA, "cf-connecting-ip": "192.0.2.99"}).json()
    assert j["caller_address"] == "" and j["address_believed"] is False and "192.0.2.99" not in str(j["caller_address"])
    j = c.get("/api/operator/request", headers={"authorization": "Bearer op-made-up", "cf-connecting-ip": "192.0.2.50"}).json()
    assert j["caller_address"] == "192.0.2.50" and j["address_believed"] is True
