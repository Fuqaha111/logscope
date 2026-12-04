from datetime import timezone
from datetime import datetime
from logscope.parser import parse
from logscope.parser import read_file
from pathlib import Path
import gzip

line = '203.0.113.7 - - [18/Nov/2026:14:02:11 +0000] "GET /api/items?page=2 HTTP/1.1" 200 5123 "https://example.com/" "Mozilla/5.0 (X11; Linux x86_64)"'

e = parse(line)
def test_parse_fields():
    assert e.ip == "203.0.113.7"
    assert e.method == "GET"
    assert e.path == "/api/items?page=2"


def test_status_size_are_ints():
    assert e.size == 5123 and isinstance(e.size, int)
    assert e.status == 200 and isinstance(e.status, int)
    

def test_faulty_inputs():
    e = parse("This is a false input")
    assert e == None

def test_date_time():
    assert e.timestamp == datetime(2026, 11, 18, 14, 2, 11, tzinfo=timezone.utc)
    assert e.timestamp.tzinfo is not None

def test_read_file_yields_lines_in_order(tmp_path):
    p = tmp_path / "access.log"
    p.write_text("line1\nline2\nline3\n", encoding="utf-8")

    assert list(read_file(p)) == ["line1\n", "line2\n", "line3\n"]

def test_read_file_read_gzip(tmp_path):
    p = tmp_path / "access.log.gz"
    with gzip.open(p, "wt", encoding="utf-8") as f:
        f.write("line1\nline2\nline3\n")
    
    assert list(read_file(p)) == ["line1\n", "line2\n", "line3\n"]

def test_read_file_replaced_invalid_bytes(tmp_path):
    p = tmp_path / "access.log"
    p.write_bytes(b"good line\nbad \xff\xfe line\n")

    lines = list(read_file(p))

    assert lines[0] == "good line\n"
    assert "\ufffd" in lines[1]