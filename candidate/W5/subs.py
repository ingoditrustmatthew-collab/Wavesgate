"""W5：字幕（SRT）與時長估算。

to_srt 把 (文字, 秒數) 轉成 SRT；split_sentences 把長稿切成不超長的句段；
estimate_seconds 以英文字數估算朗讀秒數（約 150 字 60 秒）。
"""

from __future__ import annotations

import re

_WORDS_PER_SECOND = 150 / 60  # 每秒約 2.5 個英文字

_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _timestamp(milliseconds: int) -> str:
    """轉成 SRT 的 HH:MM:SS,mmm 格式。"""
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    seconds, millis = divmod(remainder, 1_000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def to_srt(segments) -> str:
    """segments 為 [(文字, 秒數), ...]；時間從 0 起連續累加，每段以空行結尾。"""
    blocks = []
    start_ms = 0
    for index, (text, seconds) in enumerate(segments, start=1):
        duration_ms = int(round(float(seconds) * 1000))
        end_ms = start_ms + duration_ms
        blocks.append(
            f"{index}\n{_timestamp(start_ms)} --> {_timestamp(end_ms)}\n{text}\n\n"
        )
        start_ms = end_ms
    return "".join(blocks)


def split_sentences(text: str, max_chars: int = 80) -> list:
    """先依句號/問號/驚嘆號斷句，過長再依字詞切；不掉字、不改字。"""
    if not text or not text.strip():
        return []

    sentences = []
    for sentence in _SENTENCE_SPLIT.split(text.strip()):
        sentence = sentence.strip()
        if not sentence:
            continue
        if len(sentence) <= max_chars:
            sentences.append(sentence)
            continue

        current = ""
        for word in sentence.split():
            if not current:
                current = word
            elif len(current) + 1 + len(word) <= max_chars:
                current = f"{current} {word}"
            else:
                sentences.append(current)
                current = word
        if current:
            sentences.append(current)
    return sentences


def estimate_seconds(text: str) -> float:
    """以英文字數估算朗讀秒數；空字串回 0。"""
    if not text or not text.strip():
        return 0
    return len(text.split()) / _WORDS_PER_SECOND
