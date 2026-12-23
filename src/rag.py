
import os
from embeddings import search_policy

# Minimum cosine similarity score to trust a retrieved chunk.
# Questions outside the policy docs (like hotel/flight reimbursement) usually score lower.
SIMILARITY_THRESHOLD = 0.30

NOT_FOUND_MESSAGE = (
    "I could not find information about this in the available company policy documents."
)


def build_rag_prompt(question: str, chunks: list[dict]) -> str:
    """Create a strict, grounded prompt for the LLM."""
    context_blocks = []
    for i, c in enumerate(chunks, start=1):
        source = c["metadata"]["source"]
        context_blocks.append(f"[Source {i}: {source}]\n{c['text']}")
    context = "\n\n".join(context_blocks)

    return f"""You are an AI Travel & Policy Assistant for employees.
Answer the user's question ONLY using the policy context provided below.
Rules:
1. Do NOT invent or assume any policy that is not in the context.
2. If the answer is not in the context, reply exactly: "{NOT_FOUND_MESSAGE}"
3. Keep the answer concise, clear, and accurate.

Policy Context:
{context}

User Question: {question}
Answer:"""


def call_llm(prompt: str, best_chunk: dict) -> str:
    """
    Call OpenAI if OPENAI_API_KEY is set; otherwise return the most relevant
    policy excerpt directly so the pipeline works offline too.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        return response.choices[0].message.content.strip()

    # Fallback when no LLM API key is configured yet
    return best_chunk["text"]


def answer_question(question: str, top_k: int = 3) -> dict:
    """End-to-end RAG: retrieve -> threshold check -> prompt -> answer + source."""
    if not question or not question.strip():
        return {"answer": "Please enter a valid question.", "sources": [], "scores": []}

    results = search_policy(question, top_k=top_k)
    if not results or results[0]["score"] < SIMILARITY_THRESHOLD:
        return {"answer": NOT_FOUND_MESSAGE, "sources": [], "scores": []}

    prompt = build_rag_prompt(question, results)
    answer = call_llm(prompt, results[0])

    # Keep unique sources in order of relevance
    sources = list(dict.fromkeys(r["metadata"]["source"] for r in results))
    return {
        "answer": answer,
        "sources": sources,
        "top_score": results[0]["score"],
        "chunks": results,
    }


if __name__ == "__main__":
    test_questions = [
        # Covered by policies
        "What is the standard travel limit in India?",
        "Can I use Uber for an airport trip late at night?",
        # Hallucination tests (not covered)
        "Does the company reimburse hotel expenses?",
        "Can I book a rental car?",
    ]

    for q in test_questions:
        print("=" * 60)
        print(f"Q: {q}")
        res = answer_question(q)
        print(f"A: {res['answer']}")
        print(f"Sources: {res['sources'] or 'None'} | Top Score: {res.get('top_score', 'N/A')}")