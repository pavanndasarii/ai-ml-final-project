
import os
import logging
from pathlib import Path
from typing import TypedDict

import chromadb
import httpx

from sentence_transformers import SentenceTransformer
from pydantic import BaseModel, Field, ValidationError
from langgraph.graph import StateGraph, START, END
from fastapi import FastAPI


# --------------------------------------------------
# Application Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DOCS_DIR = BASE_DIR / "docs"
DB_PATH = BASE_DIR / "chroma_db"

MOCK_LLM = os.getenv("MOCK_LLM", "1") != "0"

MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Document Loading
# --------------------------------------------------

chunks = []
chunk_ids = []

for file in sorted(DOCS_DIR.glob("*.txt")):

    content = file.read_text(
        encoding="utf-8"
    ).strip()

    if content:
        chunks.append(content)
        chunk_ids.append(file.name)

if len(chunks) != 8:
    raise RuntimeError(
        "Expected eight non-empty policy documents."
    )


# --------------------------------------------------
# Embedding Model
# --------------------------------------------------

embedding_model = SentenceTransformer(
    MODEL_NAME,
    device="cpu"
)

document_embeddings = embedding_model.encode(
    chunks,
    convert_to_numpy=True,
    normalize_embeddings=True
)


# --------------------------------------------------
# ChromaDB Initialization
# --------------------------------------------------

chroma_client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

collection = chroma_client.get_or_create_collection(
    name="swiftbasket_policies",
    configuration={
        "hnsw": {
            "space": "cosine"
        }
    },
    embedding_function=None
)

collection.upsert(
    ids=chunk_ids,
    documents=chunks,
    embeddings=document_embeddings.tolist()
)


# --------------------------------------------------
# Structured Prompt Template
# --------------------------------------------------

PROMPT_TEMPLATE = """
ROLE:
You are a SwiftBasket customer support assistant.

CONTEXT:
{context}

TASK:
Answer the customer question using only the
retrieved policy context.

NEGATIVE CONSTRAINT:
Do not invent policies, prices, timelines or benefits.
If the answer is unavailable in the context,
clearly state that the information is unavailable.

FORMAT:
Return only a valid JSON object containing:
- answer: string
- sources: list of document IDs
- confidence: float between 0 and 1

LENGTH:
Maximum 100 words.

FEW-SHOT EXAMPLE:

Question:
How long are SwiftBasket gift cards valid?

Example response:
{{
    "answer": "SwiftBasket gift cards are valid for 1 year.",
    "sources": ["doc_07.txt"],
    "confidence": 1.0
}}

CUSTOMER QUESTION:
{question}
"""


# --------------------------------------------------
# Pydantic Models
# --------------------------------------------------

class SupportResponse(BaseModel):

    answer: str
    sources: list[str]
    confidence: float = Field(ge=0.0, le=1.0)


class QueryRequest(BaseModel):

    query: str


# --------------------------------------------------
# Optional Real-LLM Integration
# --------------------------------------------------

def call_llm(prompt):

    if MOCK_LLM:
        raise RuntimeError(
            "External LLM calls are disabled in mock mode."
        )

    api_key = os.getenv("GROQ_API_KEY")
    model_name = os.getenv("GROQ_MODEL")

    if not api_key or not model_name:
        raise RuntimeError(
            "Set GROQ_API_KEY and GROQ_MODEL."
        )

    response = httpx.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": model_name,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0
        },
        timeout=30.0
    )

    response.raise_for_status()

    return response.json()["choices"][0]["message"]["content"]


# --------------------------------------------------
# Response Validation and Retry Mechanism
# --------------------------------------------------

def generate_validated_response(
    prompt,
    llm_function=call_llm
):

    current_prompt = prompt

    for attempt in range(3):

        try:

            raw_response = llm_function(
                current_prompt
            )

            return SupportResponse.model_validate_json(
                raw_response
            )

        except ValidationError:

            print(
                f"Validation failed on attempt {attempt + 1}"
            )

            current_prompt += """

CORRECTIVE INSTRUCTION:
Return only a valid JSON object containing:
- answer: string
- sources: list of strings
- confidence: float between 0 and 1

Do not include Markdown or additional text.
"""

    return SupportResponse(
        answer="ERROR: Unable to generate a valid response after 3 attempts.",
        sources=[],
        confidence=0.0
    )


# --------------------------------------------------
# LangGraph State
# --------------------------------------------------

class SupportState(TypedDict, total=False):

    query: str
    intent: str
    answer: str
    sources: list[str]
    confidence: float


# --------------------------------------------------
# Intent Classification
# --------------------------------------------------

POLICY_KEYWORDS = [
    "delivery",
    "return",
    "refund",
    "membership",
    "tracking",
    "cancel",
    "gift card",
    "support hours"
]


def classify_intent(state: SupportState):

    query = state["query"]

    if MOCK_LLM:

        if any(
            keyword in query.lower()
            for keyword in POLICY_KEYWORDS
        ):
            intent = "policy_question"

        else:
            intent = "general_question"

    else:

        prompt = f"""
        Classify the customer query into exactly
        one of the following categories:

        policy_question:
        Questions related to SwiftBasket policies.

        general_question:
        Questions unrelated to SwiftBasket policies.

        Return only the category name.

        Customer Query: {query}
        """

        intent = call_llm(prompt).strip().lower()

        if intent not in [
            "policy_question",
            "general_question"
        ]:
            intent = "general_question"

    return {"intent": intent}


# --------------------------------------------------
# Retrieval and Answer Generation
# --------------------------------------------------

def retrieve_and_answer(state: SupportState):

    query = state["query"]

    query_embedding = embedding_model.encode(
        query,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    results = collection.query(
        query_embeddings=[
            query_embedding.tolist()
        ],
        n_results=3,
        include=["documents", "distances"]
    )

    retrieved_documents = results["documents"][0]

    source_ids = results["ids"][0]

    if MOCK_LLM:

        top_chunk_snippet = retrieved_documents[0][:200]

        response = SupportResponse(
            answer=f"Based on the retrieved context: {top_chunk_snippet}",
            sources=source_ids,
            confidence=1.0
        )

    else:

        context = "\n\n".join(
            f"[{doc_id}]\n{content}"
            for doc_id, content in zip(
                source_ids,
                retrieved_documents
            )
        )

        prompt = PROMPT_TEMPLATE.format(
            context=context,
            question=query
        )

        response = generate_validated_response(
            prompt
        )

        response.sources = [
            source for source in response.sources
            if source in source_ids
        ]

    return response.model_dump()


# --------------------------------------------------
# Direct Answer Generation
# --------------------------------------------------

def direct_answer(state: SupportState):

    query = state["query"]

    if MOCK_LLM:

        response = SupportResponse(
            answer="I can only answer questions about SwiftBasket policies right now.",
            sources=[],
            confidence=1.0
        )

    else:

        prompt = f"""
        ROLE:
        You are a SwiftBasket customer support assistant.

        TASK:
        Respond directly to the customer question.

        CONSTRAINT:
        Do not invent SwiftBasket policies.
        Do not cite documents.

        FORMAT:
        Return only valid JSON containing:
        - answer: string
        - sources: empty list
        - confidence: float between 0 and 1

        LENGTH:
        Maximum 100 words.

        CUSTOMER QUESTION:
        {query}
        """

        response = generate_validated_response(
            prompt
        )

        response.sources = []

    return response.model_dump()


# --------------------------------------------------
# Conditional Routing
# --------------------------------------------------

def route_intent(state: SupportState):

    if state["intent"] == "policy_question":

        return "retrieve_and_answer"

    return "direct_answer"


# --------------------------------------------------
# Graph Construction
# --------------------------------------------------

builder = StateGraph(SupportState)

builder.add_node(
    "classify_intent",
    classify_intent
)

builder.add_node(
    "retrieve_and_answer",
    retrieve_and_answer
)

builder.add_node(
    "direct_answer",
    direct_answer
)

builder.add_edge(
    START,
    "classify_intent"
)

builder.add_conditional_edges(
    "classify_intent",
    route_intent,
    {
        "retrieve_and_answer": "retrieve_and_answer",
        "direct_answer": "direct_answer"
    }
)

builder.add_edge(
    "retrieve_and_answer",
    END
)

builder.add_edge(
    "direct_answer",
    END
)

support_graph = builder.compile()


# --------------------------------------------------
# FastAPI Application
# --------------------------------------------------

app = FastAPI(
    title="SwiftBasket Customer Support Assistant",
    description="Document-grounded customer support assistant using RAG and LangGraph.",
    version="1.0.0"
)


@app.get("/")
def home():

    return {
        "application": "SwiftBasket Customer Support Assistant",
        "status": "running",
        "mode": "mock" if MOCK_LLM else "real_llm"
    }


@app.post("/ask", response_model=SupportResponse)
def ask(request: QueryRequest):

    try:

        result = support_graph.invoke({
            "query": request.query
        })

        return SupportResponse(
            answer=result["answer"],
            sources=result["sources"],
            confidence=result["confidence"]
        )

    except Exception:

        logger.exception("Support workflow failed")

        return SupportResponse(
            answer="ERROR: Unable to process the customer query.",
            sources=[],
            confidence=0.0
        )
