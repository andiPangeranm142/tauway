"""Evolution round 2 tests: quickstart, status-check, chaincheck, scan history."""
import json

from tauway import chaincheck, history, quickstart, statuscheck


def test_quickstart_runs_full_first_path(tmp_path):
    result = quickstart.run(workdir=tmp_path)
    assert result["conformance"] is True
    assert result["demo"]["honest"] == 1.0
    assert result["demo"]["copier"] == 0.0
    assert result["redteam_gate"] is True
    assert result["doctor"] is True
    assert result["ok"] is True
    text = quickstart.render(result)
    assert "QUICKSTART PASS" in text
    assert "tauway init" in text


def test_statuscheck_catches_drift(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("99 automated tests passing, ten scenarios.\n")
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_x.py").write_text(
        "def test_a():\n    pass\n\ndef test_b():\n    pass\n")
    result = statuscheck.check(readme, tests_dir, scenario_count=10)
    assert result["ok"] is False
    assert any("99" in f and "2" in f for f in result["failures"])


def test_statuscheck_passes_when_numbers_match(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("2 automated tests passing, ten scenarios.\n")
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_x.py").write_text(
        "def test_a():\n    pass\n\ndef test_b():\n    pass\n")
    result = statuscheck.check(readme, tests_dir, scenario_count=10)
    assert result["ok"] is True
    assert result["failures"] == []


def test_chaincheck_parses_header_and_health():
    header = {"number": "0x1a2b", "parentHash": "0x00"}
    parsed = chaincheck.summarize(
        endpoint="wss://example.invalid:443", network="test",
        health={"peers": 12, "isSyncing": False, "shouldHavePeers": True},
        header=header)
    assert parsed["block_number"] == 0x1A2B
    assert parsed["peers"] == 12
    assert parsed["syncing"] is False
    assert "no transaction" in parsed["caveat"]


def test_chaincheck_frame_roundtrip():
    payload = json.dumps({"jsonrpc": "2.0", "id": 1,
                          "method": "system_health", "params": []}).encode()
    frame = chaincheck.encode_frame(payload, mask_key=b"\x01\x02\x03\x04")
    decoded, rest = chaincheck.decode_frame(frame, expect_masked=True)
    assert decoded == payload
    assert rest == b""


def test_scan_history_appends_and_reports_delta(tmp_path):
    path = tmp_path / "history.jsonl"
    first = history.append(path, {"subnets_read": 141, "thin_liquidity": 25},
                           when="2026-12-21T00:00:00+00:00")
    assert first["delta"] is None
    second = history.append(path, {"subnets_read": 142, "thin_liquidity": 26},
                            when="2026-12-22T00:00:00+00:00")
    assert second["delta"] == {"subnets_read": 1, "thin_liquidity": 1}
    lines = path.read_text().strip().splitlines()
    assert len(lines) == 2
    assert json.loads(lines[1])["subnets_read"] == 142
