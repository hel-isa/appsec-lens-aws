from services.query_parser import parse_question


def test_parse_cve_question():
    result = parse_question("Do we currently have CVE-2025-12345?")
    assert result["filters"]["cve"] == "CVE-2025-12345"
    assert result["intent"]["is_presence_check"] is True


def test_parse_cwe_question():
    result = parse_question("Which applications have CWE-79?")
    assert result["filters"]["cwe"] == "CWE-79"
