import re
from datetime import datetime
from logscope.models import LogEntry
from pathlib import path
import gzip
import sys
import io

# 203.0.113.7 - - [18/Nov/2026:14:02:11 +0000] "GET /api/items?page=2 HTTP/1.1" 200 5123 "https://example.com/" "Mozilla/5.0 (X11; Linux x86_64)"

"""
F2. Streaming input. Read files line by line using generators so memory does not grow with file size.
 Accept several files, a directory, or - for standard input. Read .gz files transparently with gzip. 
 Decode with errors="replace" so invalid bytes never crash the tool.
"""


    

def input_type(sources):
    for source in sources:
        if source == "-":
            yield from read_stdin()
        else:
            p = path(source)

            if p.is_dir():
                yield from read_directory(p) 

            elif p.is_file():
                yield from read_file(p)

            else:
                raise FileNotFoundError (f"path {source} not found")

def read_stdin():
    stream = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", error="replace")
    for line in stream:
        yield line

def read_directory():
    pass
    

def read_file(path):
    path = path(path)
    if path.suffix == ".gz":
        opener = gzip.open
    else:
        opener = open
    with opener(path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            yield line

        



LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ '
    r'\[(?P<timestamp>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) [^"]*" '
    r'(?P<status>\d{3}) (?P<size>\d+|-) '
    r'"(?P<referrer>[^"]*)" "(?P<user_agent>[^"]*)"'
)


def parse(line):
    match = LOG_PATTERN.match(line)
    if not match:
        return None
    
    d = match.groupdict()
    return LogEntry(
        ip=d['ip'],
        timestamp=datetime.strptime(d['timestamp'], "%d/%b/%Y:%H:%M:%S %z"),
        method=d['method'],
        path=d['path'],
        status=int(d['status']),
        size=int(d['size']),
        referrer=None if d['referrer'] == "-" else d['referrer'],
        user_agent=None if d['user_agent'] == "-" else d['user_agent']
    )