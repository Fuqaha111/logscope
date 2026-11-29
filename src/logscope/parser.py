import re
from datetime import datetime
from logscope.models import LogEntry
from pathlib import Path
import gzip
import sys
import io



def input_type(sources):
    for source in sources:
        if source == "-":
            yield from read_stdin()
        else:
            p = Path(source)

            if p.is_dir():
                yield from read_directory(p) 

            elif p.is_file():
                yield from read_file(p)

            else:
                raise FileNotFoundError (f"path {source} not found")

def read_stdin():
    stream = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
    for line in stream:
        yield line

def read_directory(path):
    directory = Path(path)

    for item in sorted(directory.iterdir()):
        if item.is_file():
            yield from read_file(item)

        elif item.is_dir():
            yield from read_directory(item)

    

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