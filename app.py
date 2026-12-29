"""
AI Mock Interviewer — Streamlit web app (Python)
Default setup: Python Developer, Intermediate.

Works out of the box with a built-in question bank + rule-based evaluation,
so no API key is needed for the first version. The evaluator is kept in one
function (evaluate_answer) so you can later swap it for an LLM API call.
"""

import random
import streamlit as st

# ---------------------------------------------------------------- question bank
# Each question: text, expected keywords (for scoring), ideal points (feedback)
QUESTION_BANK = {
    "Python Developer": {
        "Beginner": [
            {"q": "What is the difference between a list and a tuple in Python?",
             "keywords": ["mutable", "immutable", "ordered"],
             "points": "Lists are mutable, tuples are immutable; both are ordered sequences."},
            {"q": "What does the `len()` function do, and what does it return?",
             "keywords": ["number", "items", "length"],
             "points": "len() returns the number of items in a container."},
            {"q": "How do you handle errors in Python?",
             "keywords": ["try", "except", "finally"],
             "points": "Use try/except, optionally else/finally, and catch specific exceptions."},
        ],
        "Intermediate": [
            {"q": "Explain the difference between a list and a tuple. When would you use each?",
             "keywords": ["mutable", "immutable", "hashable", "dictionary key"],
             "points": "Lists are mutable; tuples are immutable and hashable, so they can be dictionary keys. Use tuples for fixed data, lists for changing collections."},
            {"q": "What is a decorator in Python? Give a practical use case.",
             "keywords": ["function", "wrapper", "wraps", "logging", "authentication"],
             "points": "A decorator wraps a function to add behaviour (logging, auth, timing, caching) without changing its code. Mention functools.wraps."},
            {"q": "How does Python's garbage collection work?",
             "keywords": ["reference counting", "cyclic", "gc module", "generational"],
             "points": "Primarily reference counting, plus a generational cyclic garbage collector (gc module) for reference cycles."},
            {"q": "What is the difference between `==` and `is` in Python?",
             "keywords": ["equality", "identity", "same object", "memory"],
             "points": "== compares values (equality); `is` compares identity — whether both names point to the same object in memory."},
            {"q": "Explain list comprehensions and when you would avoid them.",
             "keywords": ["concise", "readable", "generator", "memory", "nested"],
             "points": "Comprehensions are concise and fast; avoid deeply nested ones for readability, and prefer a generator expression for large data to save memory."},
            {"q": "What is the GIL, and how does it affect multithreading?",
             "keywords": ["global interpreter lock", "one thread", "cpu-bound", "multiprocessing", "io-bound"],
             "points": "The Global Interpreter Lock lets only one thread execute Python bytecode at a time. Threads still help I/O-bound work; use multiprocessing for CPU-bound work."},
            {"q": "How do generators differ from regular functions?",
             "keywords": ["yield", "lazy", "iterator", "memory", "pause"],
             "points": "Generators use yield, pause/resume state, produce values lazily as an iterator, and save memory on large sequences."},
            {"q": "What are *args and **kwargs used for?",
             "keywords": ["variable", "positional", "keyword", "tuple", "dictionary"],
             "points": "*args collects extra positional arguments into a tuple; **kwargs collects keyword arguments into a dictionary."},
            {"q": "Explain how you would structure error handling in a production Python app.",
             "keywords": ["specific exceptions", "logging", "custom exception", "finally", "bare except"],
             "points": "Catch specific exceptions (never bare except), log with context, raise custom exceptions where useful, clean up in finally / context managers."},
            {"q": "What is the difference between deep copy and shallow copy?",
             "keywords": ["nested", "references", "copy module", "independent"],
             "points": "Shallow copy duplicates the outer object but shares nested references; deep copy (copy.deepcopy) recursively copies everything."},
        ],
        "Advanced": [
            {"q": "How do metaclasses work, and when are they justified?",
             "keywords": ["class of a class", "type", "__new__", "orm", "framework"],
             "points": "A metaclass is the class of a class; it controls class creation via __new__/__init__. Justified in frameworks/ORMs, rarely in app code."},
            {"q": "Explain descriptors and the descriptor protocol.",
             "keywords": ["__get__", "__set__", "__delete__", "property"],
             "points": "Objects defining __get__/__set__/__delete__; property, classmethod and staticmethod are built on descriptors."},
            {"q": "How would you profile and optimise a slow Python service?",
             "keywords": ["cProfile", "bottleneck", "caching", "algorithm", "async"],
             "points": "Profile first (cProfile/py-spy), fix the real bottleneck: algorithm, caching, I/O with async, then micro-optimisations."},
        ],
    },
    "Data Analyst": {
        "Beginner": [
            {"q": "What is the difference between mean and median?",
             "keywords": ["average", "middle", "outlier"],
             "points": "Mean is the average; median is the middle value and is robust to outliers."},
        ],
        "Intermediate": [
            {"q": "How do you handle missing values in a dataset?",
             "keywords": ["impute", "drop", "median", "bias"],
             "points": "Understand why data is missing, then drop, impute (mean/median/model-based), or flag — and check for bias introduced."},
            {"q": "Explain the difference between INNER JOIN and LEFT JOIN.",
             "keywords": ["matching rows", "all rows", "null"],
             "points": "INNER JOIN keeps only matching rows; LEFT JOIN keeps all left rows, with NULLs where there's no match."},
        ],
        "Advanced": [
            {"q": "How would you design an A/B test?",
             "keywords": ["hypothesis", "sample size", "significance", "random"],
             "points": "Define hypothesis and primary metric, compute sample size/power, randomise, pre-register duration, test significance."},
        ],
    },
    "HR / Behavioural": {
        "Beginner": [
            {"q": "Tell me about yourself.",
             "keywords": ["experience", "skills", "goal"],
             "points": "Brief past → present skills → why this role. Keep it under two minutes."},
        ],
        "Intermediate": [
            {"q": "Describe a difficult problem you solved. Use the STAR method.",
             "keywords": ["situation", "task", "action", "result"],
             "points": "Structure with STAR: Situation, Task, Action, Result — with a measurable outcome."},
            {"q": "How do you handle disagreement with a teammate?",
             "keywords": ["listen", "data", "respect", "compromise"],
             "points": "Listen first, discuss with data/examples, stay respectful, escalate only if needed."},
        ],
        "Advanced": [
            {"q": "Where do you see yourself in five years, and how does this role fit?",
             "keywords": ["growth", "skills", "leadership", "company"],
             "points": "Show realistic growth aligned with the company's direction."},
        ],
    },
}

# ---------------------------------------------------------------- evaluation
def evaluate_answer(answer: str, item: dict) -> dict:
    """Rule-based scoring. Swap this for an LLM call later if you want."""
    text = answer.lower().strip()
    words = text.split()
    if len(words) < 5:
        return {"score": 1, "feedback": "Answer bahut chhota hai — thoda detail mein samjhao, example ke saath.",
                "matched": [], "missed": item["keywords"]}

    matched = [k for k in item["keywords"] if k.lower() in text]
    missed = [k for k in item["keywords"] if k.lower() not in text]
    coverage = len(matched) / max(len(item["keywords"]), 1)

    score = coverage * 7                                   # content: up to 7
    if len(words) >= 40:
        score += 2                                          # depth
    elif len(words) >= 20:
        score += 1
    if any(w in text for w in ("example", "for instance", "e.g", "jaise")):
        score += 1                                          # example bonus
    score = max(1, min(10, round(score)))

    if score >= 8:
        verdict = "Bahut badhiya answer — concept clear hai."
    elif score >= 5:
        verdict = "Achha start hai, lekin kuch key points miss hue."
    else:
        verdict = "Concept abhi weak hai — neeche wale points revise karo."

    feedback = f"{verdict}\n\n**Ideal answer ke key points:** {item['points']}"
    if missed:
        feedback += f"\n\n**Miss hue keywords:** {', '.join(missed)}"
    return {"score": score, "feedback": feedback, "matched": matched, "missed": missed}


# ---------------------------------------------------------------- app state
st.set_page_config(page_title="AI Mock Interviewer", page_icon="🎤", layout="centered")

for key, default in {
    "started": False, "questions": [], "index": 0, "results": [], "submitted": False,
}.items():
    st.session_state.setdefault(key, default)

st.title("🎤 AI Mock Interviewer")
st.caption("Python + Streamlit · Practice karo, feedback lo, improve karo.")

with st.sidebar:
    st.header("Interview setup")
    name = st.text_input("Tumhara naam", value="Gagan")
    role = st.selectbox("Role", list(QUESTION_BANK.keys()), index=0)
    difficulty = st.selectbox("Difficulty", ["Beginner", "Intermediate", "Advanced"], index=1)
    count = st.slider("Kitne questions?", 3, 10, 5)
    if st.button("▶️ Interview start karo", use_container_width=True):
        pool = QUESTION_BANK[role][difficulty][:]
        random.shuffle(pool)
        st.session_state.questions = pool[:count]
        st.session_state.index = 0
        st.session_state.results = []
        st.session_state.submitted = False
        st.session_state.started = True
        st.session_state.meta = (name, role, difficulty)
        st.rerun()

# ---------------------------------------------------------------- main flow
if not st.session_state.started:
    st.info("👈 Sidebar se role aur difficulty choose karke **Interview start karo** dabao. "
            "Default set hai: **Python Developer · Intermediate**.")
    st.markdown(
        "**Kaise kaam karta hai:**\n"
        "1. AI ek-ek karke question puchega\n"
        "2. Tum answer likhoge, turant score + feedback milega\n"
        "3. End mein poori report — strengths, weak areas, average score"
    )

elif st.session_state.index < len(st.session_state.questions):
    total = len(st.session_state.questions)
    i = st.session_state.index
    item = st.session_state.questions[i]

    st.progress(i / total, text=f"Question {i + 1} of {total}")
    st.subheader(f"Q{i + 1}. {item['q']}")

    answer = st.text_area("Tumhara answer", height=160, key=f"answer_{i}",
                          placeholder="Apna answer yahan likho… example doge to extra point milega 😉")

    if not st.session_state.submitted:
        if st.button("Submit answer", type="primary"):
            if not answer.strip():
                st.warning("Pehle kuch likho to sahi 😄")
            else:
                result = evaluate_answer(answer, item)
                st.session_state.results.append(
                    {"question": item["q"], "answer": answer, **result})
                st.session_state.submitted = True
                st.rerun()
    else:
        result = st.session_state.results[-1]
        st.metric("Score", f"{result['score']} / 10")
        st.markdown(result["feedback"])
        label = "Next question ➡️" if i + 1 < total else "Report dekho 🏁"
        if st.button(label, type="primary"):
            st.session_state.index += 1
            st.session_state.submitted = False
            st.rerun()

else:
    # ------------------------------------------------------------ final report
    name, role, difficulty = st.session_state.meta
    results = st.session_state.results
    avg = sum(r["score"] for r in results) / max(len(results), 1)

    st.success(f"Interview complete, {name}! 🎉")
    st.metric("Average score", f"{avg:.1f} / 10",
              help=f"{role} · {difficulty} · {len(results)} questions")

    strong = [r for r in results if r["score"] >= 7]
    weak = [r for r in results if r["score"] < 5]
    if strong:
        st.markdown("**💪 Strengths:** " + "; ".join(r["question"][:60] + "…" for r in strong))
    if weak:
        st.markdown("**📌 Revise karo:** " + "; ".join(r["question"][:60] + "…" for r in weak))

    with st.expander("Poori report — har question ka feedback"):
        for n, r in enumerate(results, 1):
            st.markdown(f"**Q{n}. {r['question']}** — {r['score']}/10")
            st.markdown(f"_Tumhara answer:_ {r['answer']}")
            st.markdown(r["feedback"])
            st.divider()

    report = f"# Mock Interview Report — {name}\nRole: {role} | Difficulty: {difficulty}\nAverage: {avg:.1f}/10\n\n"
    for n, r in enumerate(results, 1):
        report += f"## Q{n}. {r['question']}\nScore: {r['score']}/10\nAnswer: {r['answer']}\n{r['feedback']}\n\n"
    st.download_button("⬇️ Report download karo (.md)", report,
                       file_name="mock_interview_report.md", mime="text/markdown")

    if st.button("🔁 Dobara interview do"):
        st.session_state.started = False
        st.rerun()
