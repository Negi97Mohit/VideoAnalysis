"""Embedding tool — Google Multimodal Embedding 2 for similarity comparison."""

import os

import google.generativeai as genai


def compute_embedding(text: str, task_type: str = "SEMANTIC_SIMILARITY") -> dict:
    """Generates an embedding using Google Multimodal Embedding 2.

    Args:
        text: The text content to embed.
        task_type: The embedding task type. Options: SEMANTIC_SIMILARITY,
                   RETRIEVAL_DOCUMENT, RETRIEVAL_QUERY, CLASSIFICATION, CLUSTERING.

    Returns:
        dict with status, embedding (list of floats), and dimensions.
    """
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key:
        return {"status": "error", "message": "GOOGLE_API_KEY environment variable is not set."}

    genai.configure(api_key=api_key)

    if not text or not text.strip():
        return {"status": "error", "message": "Cannot embed empty text."}

    try:
        result = genai.embed_content(
            model="models/multimodal-embedding-002",
            content=text,
            task_type=task_type,
        )
        embedding = result["embedding"]
        return {
            "status": "success",
            "embedding": embedding,
            "dimensions": len(embedding),
        }
    except Exception as e:
        return {"status": "error", "message": f"Embedding failed: {str(e)}"}
