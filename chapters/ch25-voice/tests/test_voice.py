import asyncio
from spoke_voice.cli import bench
from spoke_voice.turn import Sim, State, VoiceBot


def test_p50_under_budget_over_20_turns():
    r = asyncio.run(bench(20, budget_ms=1000))
    assert r["total"][0] <= 1000
    assert abs(r["total"][0] - (r["stt"][0] + r["llm"][0] + r["tts"][0])) < 60


def test_first_audio_does_not_wait_for_the_full_answer():
    async def go():
        bot = VoiceBot(Sim())
        turn = await bot.start("Do you rent e-bikes")
        return turn.marks
    m = asyncio.run(go())
    assert m["first_audio"] - m["first_token"] < 0.25        # spoke after the first sentence


def test_barge_in_cancels_speech_and_generation_fast():
    async def go():
        bot = VoiceBot(Sim(llm_token=0.05))
        task = bot.start("Tell me everything about warranties")
        await asyncio.sleep(0.9)                              # bot is mid-answer
        assert bot.state in (State.SPEAKING, State.THINKING)
        took = await bot.barge_in()
        return bot, task, took
    bot, task, took = asyncio.run(go())
    assert task.cancelled() and took < 0.05
    assert bot.history[-2:] == [State.INTERRUPTED, State.LISTENING]


def test_shorter_endpoint_silence_saves_latency_one_for_one():
    async def total(silence):
        t = await VoiceBot(Sim(endpoint_silence=silence)).start("hi")
        return t.marks["first_audio"] - t.marks["end_of_speech"]
    slow, fast = asyncio.run(total(0.5)), asyncio.run(total(0.2))
    assert 0.25 < slow - fast < 0.40
