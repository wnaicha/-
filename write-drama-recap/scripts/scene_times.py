"""Compact SRT/VTT reader. Retain cue boundaries; never infer speakers or scenes."""
import argparse
import re
from pathlib import Path

STAMP = r"(?:\d+:)?\d{2}:\d{2}[.,]\d{3}"
TIMES = re.compile(rf"^\s*({STAMP})\s*-->\s*({STAMP})(?:\s+.*)?$")


def cues(path):
    data = path.read_bytes()
    encoding = "utf-16" if data.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    rows = []
    current = None
    for n, line in enumerate(data.decode(encoding).splitlines(), 1):
        match = TIMES.match(line)
        if match:
            current = (match[1], match[2], [])
            rows.append(current)
        elif "-->" in line and current is None:
            raise ValueError(f"第 {n} 行时间码无法解析，请回读原文件。")
        elif not line.strip():
            current = None
        elif current:
            current[2].append(line.strip())
    if not rows or any(not words for _, _, words in rows):
        raise ValueError("未识别字幕或存在空段，请回读原文件。")
    return [(a, b, " ".join(words)) for a, b, words in rows]


def main():
    parser = argparse.ArgumentParser(description="按原顺序通读字幕，或按关键词回查相邻对白。")
    parser.add_argument("file", type=Path)
    parser.add_argument("terms", nargs="*", help="按任一字面词匹配，忽略大小写")
    parser.add_argument("-C", type=int, default=3, help="每个命中前后各保留几条")
    parser.add_argument("--exact", action="store_true", help="显示完整起止时间码")
    args = parser.parse_args()
    if args.C < 0:
        parser.error("-C 不能为负")
    try:
        rows = cues(args.file)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    terms = [word.casefold() for word in args.terms]
    show = set()
    if terms:
        for i, (_, _, words) in enumerate(rows):
            if any(word in words.casefold() for word in terms):
                show.update(range(max(i - args.C, 0), min(i + args.C + 1, len(rows))))
        if not show:
            parser.error("没有命中。请换原语称呼或通读，不能据此排除剧情。")
    print(f"共 {len(rows)} 条，{rows[0][0]} 至 {rows[-1][1]}。"
          + ("以下仅为命中与上下文。" if terms else "以下按字幕顺序。"))
    previous = -1
    for i in sorted(show) if terms else range(len(rows)):
        if i != previous + 1:
            print("…")
        a, b, words = rows[i]
        stamp = f"{a} 至 {b}" if args.exact else a[:-4].removeprefix("00:") if a.count(":") == 2 else a[:-4]
        print(stamp, words)
        previous = i


if __name__ == "__main__":
    main()
