"""Read relevant parts of the four local transcripts. Standard library only."""
from pathlib import Path
import argparse
import re

ROOT = Path(__file__).resolve().parents[1] / "references" / "characters"
# Start, stop (exclusive), subject, synonyms. Each span includes the surrounding beat.
SPANS = {
    "jane-seymour": [
        (0, 280, "简·西摩 产房 说情", "公主 决定权 生育 难产 医生"),
        (280, 630, "简·西摩 离世 另择婚配", "继承人 寡居 公爵夫人"),
        (630, 758, "克里维斯的安妮 画像 使臣", "克里夫斯 克利夫斯 画师 克伦威尔 美颜 联姻"),
        (758, 834, "克里维斯的安妮 初见 退婚", "克里夫斯 克利夫斯 外交 反悔 政治联姻 克伦威尔"),
        (834, 1000, "克里维斯的安妮 婚后", "克里夫斯 克利夫斯 婚礼 牌局")
    ],
    "anne-farewell": [
        (0, 120, "安妮·博林 凯瑟琳", "开头 前任 前史"),
        (120, 480, "安妮·博林 宫廷冲突", "宗教"),
        (480, 719, "安妮·博林 被捕", "女儿 审讯"),
        (719, 871, "安妮·博林 临刑", "女儿 遗言 祈祷 告别"),
        (871, 1100, "安妮·博林 身后", "评价 结尾")
    ],
    "anne-crown": [
        (0, 302, "安妮·博林 失宠", "简·西摩 侍女 修道院"),
        (302, 488, "凯瑟琳与安妮·博林", "信 遗物 玛丽 怀孕"),
        (488, 600, "简·西摩 比武前", "旧情话 安妮·博林 仪式"),
        (600, 720, "亨利落马 缎带", "丝带 比武 苏醒 安妮·博林 祷告 加冕 群像"),
        (720, 1100, "安妮·博林 撞破私情", "退礼 失宠 简·西摩")
    ],
    "elizabeth-york": [
        (0, 277, "约克的伊丽莎白 母女与夫妻", "白公主 莉兹 猜疑"),
        (277, 543, "莉兹 祝酒", "外孙 敬酒 母女 家宴 理查"),
        (543, 723, "莉兹 政局", "约克 西班牙 婚约 理查"),
        (723, 901, "莉兹 军营", "约克 阵前 身份 士兵 王后")
    ]
}
TIME = re.compile(r'^\[(\d{2}):(\d{2})')
END = re.compile(r'^.*?二、纯解说')
def normalize(value):
    return re.sub(r'[·・的\s]', '', value).casefold()

def passages(words):
    for name, spans in SPANS.items():
        rows = []
        for line in (ROOT / (name + '.txt')).read_text(encoding='utf-8-sig').splitlines():
            if END.match(line):
                break
            match = TIME.match(line)
            if match:
                m, s = map(int, match.groups())
                rows.append((60*m+s, line))
        for start, end, title, aliases in spans:
            text = '\n'.join(line for time,line in rows if start <= time < end)
            label = normalize(title + ' ' + aliases)
            body = normalize(text)
            score = sum(5 if w in label else 2 if w in body else 0 for w in words)
            if score and text:
                yield score, f"{name}.txt　{title}", text

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='用空格分开人物名、事件、物件，读取匹配原稿段。')
    ap.add_argument('terms', nargs='+')
    ap.add_argument('--limit', type=int, default=2, choices=range(1,21))
    args = ap.parse_args()
    terms = {normalize(w) for w in args.terms} - {''}
    matches = sorted(passages(terms), key=lambda item:-item[0])
    if not matches:
        print('没有命中。换一个物件、动作或相近处境，或按时间直接读原稿。')
    for _, label, passage in matches[:args.limit]:
        print(label, passage, sep='\n', end='\n\n')
