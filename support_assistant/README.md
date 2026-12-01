
# SwiftBasket – Intelligent Customer Support Assistant

A document-grounded customer support assistant built using
Retrieval-Augmented Generation (RAG), Sentence Transformers,
ChromaDB, LangGraph, Pydantic and FastAPI.

The application retrieves relevant customer policy documents,
classifies incoming queries and returns structured JSON responses.

It supports deterministic offline mock mode and optional
real-LLM integration.

## Project Objectives

- Build a searchable customer support knowledge base.
- Generate semantic embeddings using a local embedding model.
- Retrieve relevant policy documents using cosine similarity.
- Implement conditional query routing using LangGraph.
- Generate and validate structured JSON responses.
- Expose the assistant through a REST API.
- Enable portable Docker deployment and offline inference.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Sentence Transformers | Semantic embeddings |
| all-MiniLM-L6-v2 | Local embedding model |
| ChromaDB | Vector storage and similarity search |
| LangGraph | Conditional workflow orchestration |
| Pydantic | Request and response validation |
| FastAPI | REST API development |
| Uvicorn | ASGI server |
| Docker | Containerization |
| Groq | Optional real-LLM integration |
| Google Colab | Development and experimentation |

## System Architecture

```mermaid
flowchart TD
    A[Customer Query] --> B[FastAPI POST /ask]
    B --> C[Intent Classification]
    C -->|Policy Question| D[Query Embedding]
    D --> E[ChromaDB Top-3 Retrieval]
    E --> F[Retrieve and Answer]
    C -->|General Question| G[Direct Answer]
    F --> H[Pydantic Validation]
    G --> H
    H --> I[Structured JSON Response]
```

## Document Ingestion and Retrieval

The knowledge base consists of eight SwiftBasket policy
documents stored as individual text files.

Each document is treated as a single text chunk.

The all-MiniLM-L6-v2 embedding model converts each document
into a 384-dimensional vector. These embeddings are stored
in ChromaDB using cosine similarity.

For policy-related questions, the application generates
a query embedding and retrieves the three most relevant
document chunks.

## Prompt Engineering

The structured prompt includes:

- Role definition
- Retrieved context
- Task instructions
- Negative constraints
- JSON output format
- Response length restriction
- Few-shot example

The optional real-LLM path uses this prompt to generate
context-grounded customer support responses.

## LangGraph Workflow

The application implements three processing nodes:

### classify_intent

Classifies incoming queries into policy-related or
general questions.

### retrieve_and_answer

Generates query embeddings, retrieves the top three
policy documents and produces a structured answer.

### direct_answer

Handles general questions without accessing the
vector database.

Conditional routing determines the appropriate
execution path based on the classified intent.

## Execution Modes

### Mock Mode (Default)

MOCK_LLM=1

- No external LLM API required.
- Deterministic keyword-based intent classification.
- Real semantic document retrieval.
- Policy answers use the first 200 characters of
  the highest-ranked document.
- General questions receive a fixed response.
- Confidence is set to 1.0.

### Optional Real-LLM Mode

MOCK_LLM=0

Requires the following environment variables:

- GROQ_API_KEY
- GROQ_MODEL

The language model performs intent classification
and response generation.

The optional integration is implemented but has not
been tested against a live LLM provider.

## Structured Response Validation

All successful API responses follow the Pydantic schema:

```json
{
    "answer": "string",
    "sources": ["document_id"],
    "confidence": 1.0
}
```

Confidence values are restricted to the range 0 to 1.

The real-LLM generation path supports one initial
validation attempt and two corrective retries.

If all attempts fail, a structured error response
is returned with empty sources and zero confidence.

## Project Structure

```text
support_assistant/
├── 03_support_assistant.ipynb
├── main.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── README.md
└── docs/
    ├── doc_01.txt
    ├── doc_02.txt
    ├── doc_03.txt
    ├── doc_04.txt
    ├── doc_05.txt
    ├── doc_06.txt
    ├── doc_07.txt
    └── doc_08.txt
```

The ChromaDB vector database is generated automatically
during application startup.

## Local Installation

Navigate to the support_assistant directory.

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI application:

```bash
uvicorn main:app --host 127.0.0.1 --port 7860
```

The initial non-Docker setup may require internet access
to download the embedding model.

Application URL:

http://localhost:7860

Interactive API documentation:

http://localhost:7860/docs

## API Endpoint

### POST /ask

Accepts a customer query and returns a structured response.

### Example 1 — Policy Question

Request:

```json
{
    "query": "What is the refund policy?"
}
```

Actual raw JSON response:

```json
{"answer":"Based on the retrieved context: Grocery and perishable items may be reported for a return within 24 hours of delivery if damaged, spoiled, or incorrect; non-perishable packaged items may be returned within 7 days of delivery in unop","sources":["doc_02.txt","doc_06.txt","doc_05.txt"],"confidence":1.0}
```

HTTP Status: 200

### Example 2 — General Question

Request:

```json
{
    "query": "What is machine learning?"
}
```

Actual raw JSON response:

```json
{"answer":"I can only answer questions about SwiftBasket policies right now.","sources":[],"confidence":1.0}
```

HTTP Status: 200

### Example 3 — Invalid Request

Request:

```json
{}
```

HTTP Status: 422 — Request Validation Error

## Docker Deployment

### Build the Docker Image

```bash
docker build -t swiftbasket-support:1.0 .
```

### Run the Container

```bash
docker run -d --name swiftbasket-app -p 127.0.0.1:7860:7860 -e MOCK_LLM=1 swiftbasket-support:1.0
```

### Verify the Container

```bash
docker ps
docker logs swiftbasket-app
```

Open the interactive API documentation:

http://localhost:7860/docs

The Docker image includes CPU-only PyTorch and a
pre-downloaded embedding model.

Internet access is required during the initial image
build but not during verified offline mock-mode inference.

## Offline Inference Verification

Start a network-isolated container:

```bash
docker run -d --name swiftbasket-offline --network none -e MOCK_LLM=1 swiftbasket-support:1.0
```

Verify network isolation:

```bash
docker inspect --format='{{.HostConfig.NetworkMode}}' swiftbasket-offline
```

Expected output:

```text
none
```

After application startup completes, send a request
from inside the isolated container:

```bash
docker exec swiftbasket-offline python -c 'import httpx; r=httpx.post("http://127.0.0.1:7860/ask", json={"query":"What is the refund policy?"}, timeout=30); print(r.status_code); print(r.text)'
```

Both policy-related and general questions were successfully
tested with networking disabled, returning HTTP status 200.

## Testing and Results

| Test | Result |
|---|---|
| Eight policy documents loaded | Passed |
| Document embedding generation | Passed |
| Top-3 cosine similarity retrieval | Passed |
| Keyword-based intent classification | Passed |
| Conditional LangGraph routing | Passed |
| Pydantic response validation | Passed |
| Corrective retry simulation | Passed |
| Fallback error response | Passed |
| FastAPI endpoint testing | Passed |
| Invalid request validation | Passed |
| Uvicorn server execution | Passed |
| Docker image build | Passed |
| Docker container execution | Passed |
| Swagger UI testing | Passed |
| Network-isolated offline inference | Passed |

## Limitations

- Mock answers are deterministic document snippets,
  not fully generated natural-language answers.
- Keyword-based classification may miss questions
  that do not contain the configured keywords.
- The knowledge base is limited to eight policy documents.
- Mock confidence is a fixed value, not a calibrated
  probability of answer correctness.
- Live real-LLM integration remains untested.

## Future Improvements

- Expand the customer support knowledge base.
- Improve semantic intent classification.
- Implement a user-friendly chat interface.
- Evaluate retrieval quality using a larger test dataset.
- Validate live LLM integration.
- Add automated API and retrieval tests.

## Conclusion

SwiftBasket demonstrates an end-to-end customer support
retrieval pipeline combining local semantic embeddings,
vector search, conditional AI workflows, structured
validation, REST API development and Docker deployment.

The application successfully supports offline mock-mode
inference without external LLM services.
