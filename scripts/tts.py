"""
TTS：Edge TTS 美式英文女聲，返回音頻時長（秒）
"""
__version__ = "1.11.0"
import asyncio, logging, re
from pathlib import Path

import edge_tts

from speech_est import clean as _clean, estimate_seconds

log     = logging.getLogger(__name__)
VOICE   = "en-US-JennyNeural"        # 美式英文女聲
RATE    = "+0%"                      # 語速（+10% 稍快）
VOLUME  = "+0%"


async def to_mp3(script: str, out_path: str) -> int:
    """
    生成 MP3，返回估計時長（秒）。
    Edge TTS 不直接給時長，用英文詞數估算（speech_est）。
    """
    clean = _clean(script)
    comm  = edge_tts.Communicate(clean, voice=VOICE, rate=RATE, volume=VOLUME)
    await comm.save(out_path)

    size_kb  = Path(out_path).stat().st_size // 1024
    word_cnt = len(re.findall(r"[A-Za-z0-9]+(?:[’'.,&%-][A-Za-z0-9]+)*", clean))
    duration = estimate_seconds(script)
    log.info(f"   TTS: {word_cnt} words -> {size_kb} KB, estimated {duration//60}m{duration%60:02d}s")
    return duration
