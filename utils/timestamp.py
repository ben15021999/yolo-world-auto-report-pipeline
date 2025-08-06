import re

def timestamp_to_seconds(ts):
    h, m, s_ms = ts.split(":")
    s, ms = s_ms.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000

def parse_srt(path):
    blocks = []
    with open(path, "r", encoding="utf-8") as f:
        content = f.read().split("\n\n")
        for block in content:
            lines = block.strip().split("\n")
            if len(lines) < 2:
                continue
            time_range = re.findall(r"(\d+:\d+:\d+,\d+)", lines[0])
            if len(time_range) != 2:
                continue
            start = timestamp_to_seconds(time_range[0])
            end = timestamp_to_seconds(time_range[1])
            text = " ".join(lines[1:])
            blocks.append({"start": start, "end": end, "text": text})
    return blocks
