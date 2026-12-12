import os
import re
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
_api_key = os.getenv("NVIDIA_API_KEY")
_client = OpenAI(
    api_key=_api_key or "missing-key",
    base_url="https://integrate.api.nvidia.com/v1",
)


def _tokenize(text):
    return re.findall(r"\w+", text.lower())


def _section_title_match(query, title):
    query_words = set(_tokenize(query))
    title_words = set(_tokenize(title))
    return bool(query_words and len(query_words & title_words) >= max(1, len(query_words) // 2))


def safe_generate(prompt):
    if not _api_key:
        return None
    try:
        response = _client.chat.completions.create(
            model="meta/llama-3.1-8b-instruct",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=512,
            top_p=0.9,
        )
        return response.choices[0].message.content
    except Exception as error:
        print(f"NVIDIA API request failed: {error}")
        return None


def fallback_sections(sections, question, max_sections=3):
    terms = set(_tokenize(question))
    scored = []
    for title, content in sections.items():
        score = 2 * len(terms & set(_tokenize(title)))
        score += len(terms & set(_tokenize(content[:400])))
        if score:
            scored.append((score, title))
    scored.sort(key=lambda item: (-item[0], item[1]))
    if not scored:
        scored = [(0, title) for title in list(sections)[:max_sections]]
    return {title: sections[title][:1200] for _, title in scored[:max_sections]}


def get_relevant_sections(sections, question, max_sections=3):
    limited = list(sections.items())[:16]
    section_text = "\n".join(f"- {title}: {content[:250]}" for title, content in limited)
    prompt = f"""You are a document analyst.
Question: {question}
Sections:
{section_text}

Select up to {max_sections} most relevant section titles. Return one title per line, or NONE."""
    response = safe_generate(prompt)
    relevant = {}
    if response:
        for line in response.splitlines():
            candidate = re.sub(r"^[0-9)\.\-\s]+", "", line.strip().lower())
            if not candidate or candidate == "none":
                continue
            for title, content in sections.items():
                if candidate in title.lower() or _section_title_match(candidate, title):
                    relevant[title] = content[:1200]
                    break
            if len(relevant) >= max_sections:
                break
    return relevant or fallback_sections(sections, question, max_sections)


def generate_final_answer(relevant_sections, question):
    combined = "\n\n".join(f"{title}:\n{content}" for title, content in relevant_sections.items())
    prompt = f"""Answer using ONLY the document excerpts below.

{combined}

Question: {question}

Return:
ANSWER: [answer]
REASONING: [which excerpts support the answer]"""
    response = safe_generate(prompt)
    if not response:
        return (
            "Unable to generate an AI answer. Check your NVIDIA_API_KEY and API quota.",
            "Relevant document sections were selected using keyword matching.",
        )
    answer, reasoning = "", ""
    mode = None
    for line in response.splitlines():
        low = line.strip().lower()
        if low.startswith("answer:"):
            mode = "answer"
            answer += line.split(":", 1)[1].strip() + " "
        elif low.startswith("reasoning:"):
            mode = "reasoning"
            reasoning += line.split(":", 1)[1].strip() + " "
        elif mode == "answer":
            answer += line.strip() + " "
        elif mode == "reasoning":
            reasoning += line.strip() + " "
    return answer.strip() or response.strip(), reasoning.strip() or "Based on the selected document sections."
