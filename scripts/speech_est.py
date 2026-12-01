"""
Speech length estimation shared by tts.py, main.py and trial.py.

Pure standard library: this module must never import edge_tts, so the
estimator can be imported on machines and in tests without the TTS
dependency installed. The English script is estimated from word count
(plus sentence and paragraph pauses); CJK characters keep the old
per-character rate so legacy Chinese text still estimates sensibly.
"""
__version__ = "1.0.0"

import re

SEC_PER_WORD = 0.40     # English word, ~150 words per minute
SEC_PER_SENT = 0.25     # pause after a sentence
SEC_PER_PARA = 0.40     # pause between paragraphs
SEC_PER_CJK  = 0.223    # legacy Chinese per-character rate

_CJK_RE  = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")
_WORD_RE = re.compile(r"[A-Za-z0-9]+(?:[\u2019'.,&%-][A-Za-z0-9]+)*")
_SENT_RE = re.compile(r"[.!?](?:\s|$)")


def clean(text: str) -> str:
    """移除 TTS 不該念的符號"""
    text = re.sub(r"[#*`~]",          "",  text)
    text = re.sub(r"\[([^\]]+)\]\S+", r"\1", text)   # markdown link
    text = re.sub(r"https?://\S+",    "",  text)       # URL
    text = re.sub(r"\n{3,}",          "\n\n", text)
    return text.strip()


def estimate_seconds(text: str) -> int:
    """依 CJK 字數、英文詞數與停頓估算朗讀秒數。"""
    body  = clean(text)
    cjk   = len(_CJK_RE.findall(body))
    words = len(_WORD_RE.findall(body))
    sents = len(_SENT_RE.findall(body))
    paras = body.count("\n\n")
    return int(cjk * SEC_PER_CJK + words * SEC_PER_WORD
               + sents * SEC_PER_SENT + paras * SEC_PER_PARA)
