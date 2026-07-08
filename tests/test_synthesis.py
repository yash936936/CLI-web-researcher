from research.llm.base import LLMClient
from research.synthesis.report_builder import build_report
from research.synthesis.summarizer import summarize_all, SourceSummary


class FakeLLM(LLMClient):
    """Deterministic fake LLM so tests don't hit any real API."""

    def __init__(self):
        self.calls = []

    def complete(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        self.calls.append((system_prompt, user_prompt))
        if "Numbered source summaries" in user_prompt or "numbered_summaries" in system_prompt:
            pass
        if "Write the synthesized report now" in user_prompt:
            return "Synthesized report body with a claim [1] and another [2]."
        return "Short factual summary of this source."


def test_summarize_all_produces_one_summary_per_page():
    llm = FakeLLM()
    pages = [
        {"title": "Page A", "url": "https://a.com", "text": "content a"},
        {"title": "Page B", "url": "https://b.com", "text": "content b"},
    ]
    summaries = summarize_all(llm, "test query", pages)

    assert len(summaries) == 2
    assert summaries[0].index == 1
    assert summaries[1].index == 2
    assert all(isinstance(s, SourceSummary) for s in summaries)
    assert len(llm.calls) == 2


def test_build_report_calls_llm_with_numbered_sources():
    llm = FakeLLM()
    summaries = [
        SourceSummary(index=1, title="Page A", url="https://a.com", summary="Summary A"),
        SourceSummary(index=2, title="Page B", url="https://b.com", summary="Summary B"),
    ]
    report = build_report(llm, "test query", summaries)

    assert "[1]" in report
    assert "[2]" in report
    last_call_prompt = llm.calls[-1][1]
    assert "[1] Page A" in last_call_prompt
    assert "[2] Page B" in last_call_prompt


def test_build_report_handles_no_summaries():
    llm = FakeLLM()
    report = build_report(llm, "test query", [])
    assert "No usable sources" in report
    assert len(llm.calls) == 0
