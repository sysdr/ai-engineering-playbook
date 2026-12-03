"""One voice turn: speech-to-text, model, text-to-speech, streamed and cancellable.

The providers here are simulators with realistic delays, so the timing logic can be
tested offline. Swap in real streaming clients with the same three async methods.
"""
from __future__ import annotations
import asyncio
import re
import time
from dataclasses import dataclass, field
from enum import Enum


class State(Enum):
    LISTENING = "listening"
    THINKING = "thinking"
    SPEAKING = "speaking"
    INTERRUPTED = "interrupted"


@dataclass
class Sim:
    """Delays in seconds. Defaults are budget targets, not measurements of any vendor."""
    endpoint_silence: float = 0.30     # silence before we decide the user finished
    stt_final: float = 0.10            # final transcript after the endpoint
    llm_ttft: float = 0.35             # model's first token
    llm_token: float = 0.02            # per token after that
    tts_first_audio: float = 0.12      # first audio chunk after the first sentence arrives

    async def transcribe(self, utterance: str) -> str:
        await asyncio.sleep(self.endpoint_silence + self.stt_final)
        return utterance

    async def generate(self, text: str):
        await asyncio.sleep(self.llm_ttft)
        for w in f"Sure. {text} is covered in our help center. Here is what to do next.".split():
            yield w + " "
            await asyncio.sleep(self.llm_token)

    async def speak(self, sentence: str):
        await asyncio.sleep(self.tts_first_audio)
        yield b"\x00" * 320            # 10 ms of 16 kHz audio, as a stand-in
        await asyncio.sleep(0.002 * len(sentence.split()))  # rest of the clip


@dataclass
class Turn:
    marks: dict = field(default_factory=dict)
    audio: list = field(default_factory=list)


class VoiceBot:
    def __init__(self, sim: Sim):
        self.sim, self.state, self.history = sim, State.LISTENING, [State.LISTENING]
        self._task: asyncio.Task | None = None

    def _set(self, s: State):
        self.state = s
        self.history.append(s)

    # --8<-- [start:turn]
    async def respond(self, utterance: str, t_end_of_speech: float) -> Turn:
        turn = Turn({"end_of_speech": t_end_of_speech})
        text = await self.sim.transcribe(utterance)
        turn.marks["transcript"] = time.perf_counter()
        self._set(State.THINKING)
        buf = ""
        async for tok in self.sim.generate(text):
            turn.marks.setdefault("first_token", time.perf_counter())
            buf += tok
            *done, buf = re.split(r"(?<=[.!?])\s+", buf)        # (1) speak whole sentences
            for sentence in done:                               #     as soon as each one ends
                async for chunk in self.sim.speak(sentence):
                    if "first_audio" not in turn.marks:
                        turn.marks["first_audio"] = time.perf_counter()
                        self._set(State.SPEAKING)
                    turn.audio.append(chunk)
        if buf.strip():
            async for chunk in self.sim.speak(buf):
                turn.audio.append(chunk)
        self._set(State.LISTENING)
        return turn

    def start(self, utterance: str) -> asyncio.Task:
        self._task = asyncio.create_task(self.respond(utterance, time.perf_counter()))
        return self._task

    async def barge_in(self) -> float:
        """The user started talking. Cancel generation AND speech together, now."""
        t0 = time.perf_counter()
        self._set(State.INTERRUPTED)
        if self._task and not self._task.done():
            self._task.cancel()                                 # (2) one task owns LLM + TTS
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self._set(State.LISTENING)                              # (3) back to listening, mid-word
        return time.perf_counter() - t0
    # --8<-- [end:turn]


def latency_ms(turn: Turn) -> dict:
    m = turn.marks
    return {"stt": (m["transcript"] - m["end_of_speech"]) * 1000,
            "llm": (m["first_token"] - m["transcript"]) * 1000,
            "tts": (m["first_audio"] - m["first_token"]) * 1000,
            "total": (m["first_audio"] - m["end_of_speech"]) * 1000}
