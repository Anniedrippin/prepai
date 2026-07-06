"""
RAG Management Endpoints
========================
These endpoints let you ingest documents into the knowledge base.

In production, you'd seed this with:
- Interview question banks
- Technical documentation
- Common patterns per tech stack
"""
from fastapi import APIRouter, HTTPException, Depends

from app.core.security import get_current_user
from app.core.database import setup_django
from app.schemas.schemas import IngestDocumentRequest, IngestResponse

router = APIRouter(prefix="/rag", tags=["RAG / Knowledge Base"])


@router.post("/ingest", response_model=IngestResponse)
async def ingest_document(
    payload: IngestDocumentRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    Ingest a document into the RAG knowledge base.

    The document is:
    1. Chunked into overlapping segments
    2. Embedded using SentenceTransformer
    3. Stored in ChromaDB for similarity search
    """
    setup_django()
    from app.models.django_models import KnowledgeDocument
    from app.rag.pipeline import rag_pipeline

    # Save to PostgreSQL first (for tracking)
    doc = KnowledgeDocument.objects.create(
        title=payload.title,
        content=payload.content,
        category=payload.category,
        source=payload.source or "",
        is_indexed=False,
    )

    try:
        # Ingest into ChromaDB vector store
        chunk_ids = rag_pipeline.ingest_document(
            content=payload.content,
            title=payload.title,
            category=payload.category,
            source=payload.source or "",
        )

        # Update DB record
        doc.chunk_ids = chunk_ids
        doc.is_indexed = True
        doc.save()

        return {
            "document_id": doc.id,
            "chunks_created": len(chunk_ids),
            "message": f"Document '{payload.title}' ingested successfully into {len(chunk_ids)} chunks",
        }

    except Exception as e:
        doc.delete()
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")


@router.get("/stats")
async def get_rag_stats(current_user: dict = Depends(get_current_user)):
    """Get knowledge base statistics."""
    setup_django()
    from app.models.django_models import KnowledgeDocument
    from app.rag.pipeline import rag_pipeline

    db_docs = KnowledgeDocument.objects.count()
    indexed_docs = KnowledgeDocument.objects.filter(is_indexed=True).count()

    try:
        chroma_stats = rag_pipeline.get_collection_stats()
    except Exception:
        chroma_stats = {"total_chunks": "unavailable"}

    return {
        "total_documents": db_docs,
        "indexed_documents": indexed_docs,
        "vector_store": chroma_stats,
    }


@router.post("/search")
async def search_knowledge_base(
    query: str,
    category: str = None,
    k: int = 5,
    current_user: dict = Depends(get_current_user),
):
    """
    Debug endpoint: search the RAG knowledge base.
    Returns retrieved chunks with similarity scores.
    """
    from app.rag.pipeline import rag_pipeline

    results = rag_pipeline.retrieve_with_scores(query=query, category=category, k=k)
    return {
        "query": query,
        "results": [
            {"text": text[:300] + "...", "similarity_score": round(score, 4)}
            for text, score in results
        ],
    }


@router.post("/seed")
async def seed_knowledge_base(current_user: dict = Depends(get_current_user)):
    """
    Seed the knowledge base with built-in interview content.
    Run this once after setup to populate initial data.
    """
    from app.rag.pipeline import rag_pipeline

    seed_documents = [
    # ── Backend ──────────────────────────────────────────────────────────
    {
        "title": "Python Interview Essentials",
        "category": "python",
        "content": """
Python Interview Key Concepts:
GIL (Global Interpreter Lock): Prevents true multi-threading for CPU-bound tasks.
Use multiprocessing for CPU parallelism, asyncio/threading for I/O-bound work.
Generators: Lazy iterators using yield. O(1) memory vs O(n) for lists.
Decorators: Functions wrapping other functions. Use @functools.wraps to preserve metadata.
Async/Await: asyncio event loop for I/O-bound tasks. Never use time.sleep() in async code.
Type Hints: PEP 484 optional static typing. Use mypy for type checking.
Context Managers: __enter__/__exit__ or @contextmanager for resource cleanup.
        """,
    },
    {
        "title": "FastAPI and REST API Design",
        "category": "fastapi",
        "content": """
FastAPI Interview Topics:
Dependency Injection: Via Depends(). Chain dependencies for auth, DB connections.
Pydantic Models: Runtime validation using type hints. Field() for constraints.
Async endpoints: Use async def for I/O-bound, def for CPU-bound (runs in threadpool).
Background Tasks: BackgroundTasks for fire-and-forget. Celery for heavy async work.
WebSockets: Real-time bidirectional communication via websocket parameter.
Middleware: Global request/response processing. CORS, auth, logging.
OpenAPI: Auto-generated docs at /docs and /redoc from type hints.
JWT Auth: Stateless, scalable tokens. Cannot revoke before expiry — use short expiry + refresh tokens.
        """,
    },
    {
        "title": "System Design Fundamentals",
        "category": "system_design",
        "content": """
System Design Interview Patterns:
CAP Theorem: Consistency, Availability, Partition tolerance — pick 2.
Horizontal vs Vertical Scaling: Horizontal = more servers, Vertical = bigger server.
Database Sharding: Split data by shard key. Consistent hashing minimizes redistribution.
Caching Strategies: Cache-aside, write-through, write-behind. Use Redis for sub-ms latency.
Message Queues: Kafka, RabbitMQ for async processing, peak load buffering, event streaming.
Rate Limiting: Token bucket (burst allowed), sliding window (precise), fixed window (simple).
CDN: Cache static assets at edge locations. Reduces latency and origin load.
Load Balancing: Round-robin, least connections, IP hash. Health checks for failover.
        """,
    },
    {
        "title": "Database Design and SQL",
        "category": "database",
        "content": """
Database Interview Essentials:
ACID Properties: Atomicity, Consistency, Isolation, Durability.
Indexing: B-tree indexes speed reads but slow writes. Composite indexes use leftmost prefix.
N+1 Problem: Fix with JOIN, select_related(), prefetch_related(), or DataLoader.
PostgreSQL: JSONB for flexible schemas, CTE for recursive queries, EXPLAIN ANALYZE for profiling.
Redis: In-memory key-value. Strings, lists, sets, sorted sets, hashes. Sub-millisecond latency.
NoSQL: MongoDB (documents), Cassandra (wide-column AP), DynamoDB (managed key-value).
Connection Pooling: PgBouncer for PostgreSQL. Reduces connection overhead at scale.
        """,
    },
    # ── AI / ML ───────────────────────────────────────────────────────────
    {
        "title": "LangChain and RAG Systems",
        "category": "ai",
        "content": """
LangChain and RAG Interview Topics:
RAG (Retrieval-Augmented Generation): Retrieve relevant context from vector DB, inject into LLM prompt.
Reduces hallucinations and grounds responses in real data.
Vector Databases: ChromaDB (local), Pinecone (managed), FAISS (in-memory), PGVector (PostgreSQL).
Embeddings: Convert text to dense vectors. all-MiniLM-L6-v2 for local use, OpenAI ada-002 for quality.
Chunking Strategy: RecursiveCharacterTextSplitter. Chunk size 500, overlap 50.
LangChain Components: Chains, Agents, Tools, Memory, Retrievers, Callbacks.
LangGraph: Stateful multi-agent workflows as directed graphs. Better control than ReAct agents.
Prompt Engineering: System prompts, few-shot examples, chain-of-thought, output format constraints.
Fine-tuning vs RAG: Fine-tuning for style/behavior, RAG for dynamic knowledge updates.
        """,
    },
    {
        "title": "Machine Learning Fundamentals",
        "category": "ml",
        "content": """
ML Interview Key Concepts:
Bias-Variance Tradeoff: High bias = underfitting, high variance = overfitting.
Cross-validation: K-fold for reliable performance estimates. Stratified for imbalanced classes.
Regularization: L1 (Lasso) for feature selection, L2 (Ridge) for weight shrinkage.
Gradient Descent: Batch, SGD, mini-batch. Adam optimizer adapts learning rates.
Neural Networks: Forward pass, backpropagation, activation functions (ReLU, sigmoid, softmax).
Transformers: Self-attention mechanism. Encoder-decoder architecture. BERT (encoder), GPT (decoder).
Evaluation Metrics: Accuracy, Precision, Recall, F1, AUC-ROC. Choose based on class imbalance.
Feature Engineering: Normalization, one-hot encoding, embeddings for categorical variables.
        """,
    },
    # ── Frontend ──────────────────────────────────────────────────────────
    {
        "title": "React and Frontend Development",
        "category": "frontend",
        "content": """
React Interview Topics:
Virtual DOM: React diffs virtual DOM and batches real DOM updates for performance.
Hooks: useState (state), useEffect (side effects), useContext (global state), useMemo (memoization).
useEffect dependencies: Empty array = mount only. No array = every render. With deps = on change.
Component lifecycle: Mount → Update → Unmount. Clean up subscriptions in useEffect return.
State Management: useState for local, Context for shared, Redux/Zustand for complex global state.
Performance: React.memo, useMemo, useCallback to prevent unnecessary re-renders.
TypeScript with React: FC<Props> for components. Generics for reusable hooks.
Next.js: SSR (getServerSideProps), SSG (getStaticProps), ISR, App Router, Server Components.
        """,
    },
    # ── DevOps / Cloud ───────────────────────────────────────────────────
    {
        "title": "Docker and Kubernetes",
        "category": "devops",
        "content": """
Docker and Kubernetes Interview Topics:
Docker: Containerizes apps with dependencies. Dockerfile → Image → Container.
Layers: Each instruction creates a layer. Use multi-stage builds to reduce image size.
Docker Compose: Multi-container apps. Services, networks, volumes in one YAML file.
Kubernetes: Container orchestration. Pods, Deployments, Services, Ingress, ConfigMaps, Secrets.
Pod: Smallest deployable unit. One or more containers sharing network and storage.
Deployment: Manages ReplicaSets. Rolling updates, rollback, scaling.
Service: Exposes pods. ClusterIP (internal), NodePort (external), LoadBalancer (cloud).
HPA: Horizontal Pod Autoscaler scales pods based on CPU/memory metrics.
Helm: Package manager for Kubernetes. Charts are reusable templates.
        """,
    },
    {
        "title": "AWS Cloud Services",
        "category": "cloud",
        "content": """
AWS Interview Topics:
EC2: Virtual machines. Instance types (compute, memory, storage optimized). Auto Scaling Groups.
S3: Object storage. Buckets, versioning, lifecycle policies, presigned URLs. 99.999999999% durability.
RDS: Managed relational DB. Multi-AZ for HA, Read Replicas for scaling, automated backups.
Lambda: Serverless functions. Event-driven, scales to zero, 15min max execution.
ECS/EKS: Container orchestration. ECS (AWS native), EKS (managed Kubernetes).
VPC: Virtual network. Subnets (public/private), Security Groups, NACLs, NAT Gateway.
IAM: Identity and Access Management. Users, Roles, Policies. Least privilege principle.
CloudWatch: Monitoring, logs, alarms, dashboards. X-Ray for distributed tracing.
SQS/SNS: SQS (queue, pull), SNS (pub/sub, push). Decouple microservices.
        """,
    },
    # ── Non-Tech Roles ────────────────────────────────────────────────────
    {
        "title": "Product Management Interview Guide",
        "category": "management",
        "content": """
Product Management Interview Topics:
Product Sense: Define the problem before the solution. Who is the user? What is the pain point?
Prioritization Frameworks: RICE (Reach, Impact, Confidence, Effort), MoSCoW, Kano model.
Metrics: Define success metrics upfront. North Star metric, guardrail metrics, leading vs lagging.
Product Roadmap: Outcome-based not feature-based. Align with company strategy and OKRs.
Stakeholder Management: Align engineering, design, business. Manage up and across.
A/B Testing: Hypothesis, control vs treatment, statistical significance, p-value < 0.05.
Go-to-Market: Target segment, positioning, pricing, launch plan, feedback loops.
Agile/Scrum: Sprint planning, backlog grooming, retrospectives, velocity tracking.
Behavioral: STAR method. Focus on impact, learnings, cross-functional collaboration.
        """,
    },
    {
        "title": "HR Interview Preparation Guide",
        "category": "hr",
        "content": """
HR Interview Topics:
Talent Acquisition: Sourcing strategies, ATS systems, structured interviews, reducing bias.
Behavioral Interviewing: STAR method. Competency-based questions aligned to role requirements.
Performance Management: Goal setting (SMART, OKRs), continuous feedback, PIPs, calibration.
Employee Engagement: Pulse surveys, stay interviews, recognition programs, manager effectiveness.
Compensation: Job evaluation, salary banding, pay equity analysis, total rewards philosophy.
Labor Law: At-will employment, FMLA, ADA, Title VII, FLSA wage and hour compliance.
HRIS Systems: Workday, SAP SuccessFactors, BambooHR. Data-driven HR decisions.
Onboarding: 30-60-90 day plans, buddy systems, cultural integration, time-to-productivity.
Diversity & Inclusion: Unconscious bias training, equitable hiring practices, ERGs, pay equity.
Conflict Resolution: Active listening, mediation, documentation, escalation paths.
        """,
    },
    {
        "title": "Marketing Interview Preparation Guide",
        "category": "marketing",
        "content": """
Marketing Interview Topics:
Marketing Funnel: Awareness → Interest → Consideration → Intent → Purchase → Loyalty.
Digital Marketing: SEO (on-page, off-page, technical), SEM (Google Ads, Quality Score, bidding).
Content Marketing: Editorial calendar, SEO-optimized content, distribution, repurposing.
Email Marketing: Segmentation, personalization, A/B testing subject lines, deliverability.
Analytics: Google Analytics 4, conversion tracking, attribution models (last-click, data-driven).
Paid Social: Meta Ads (audiences, lookalikes, retargeting), LinkedIn Ads for B2B.
Brand Strategy: Positioning, messaging hierarchy, brand voice, competitive differentiation.
Growth Marketing: CAC, LTV, retention, churn, viral coefficients, referral programs.
Marketing Metrics: CTR, CPC, CPM, ROAS, MQL, SQL, pipeline contribution.
        """,
    },
    {
        "title": "Sales Interview Preparation Guide",
        "category": "sales",
        "content": """
Sales Interview Topics:
Sales Process: Prospecting → Qualification → Discovery → Demo → Proposal → Close → Expand.
MEDDIC Framework: Metrics, Economic Buyer, Decision Criteria, Decision Process, Identify Pain, Champion.
Cold Outreach: Personalized emails, LinkedIn, calls. Problem-focused not product-focused.
Discovery Questions: Open-ended. Understand pain, impact, timeline, budget, decision process.
Objection Handling: Acknowledge, clarify, respond, confirm. "Feel, felt, found" technique.
Pipeline Management: Coverage ratio 3-4x quota. Forecast accuracy, stage conversion rates.
Account Management: Expansion revenue, QBRs, health scores, churn prevention.
CRM: Salesforce, HubSpot. Hygiene, activity tracking, forecasting, dashboards.
SaaS Metrics: ARR, MRR, NRR, churn rate, expansion MRR, logo retention.
        """,
    },
    {
        "title": "Social Media and Content Creation Guide",
        "category": "social_media",
        "content": """
Social Media Interview Topics:
Platform Strategy: Each platform needs native content. LinkedIn (professional, long-form), 
Instagram (visual, stories, reels), TikTok (short-form video, trends), Twitter/X (real-time, threads).
Content Calendar: Plan 2-4 weeks ahead. Mix of educational, promotional, engagement, UGC.
Community Management: Respond within 1 hour. Tone consistency. Escalation for negative feedback.
Analytics: Reach, impressions, engagement rate, follower growth, share of voice, sentiment.
Influencer Marketing: Nano (1K-10K, high engagement), micro (10K-100K), macro, mega.
Paid Social: Boost posts, dark posts, retargeting, lookalike audiences, A/B creative testing.
Viral Content: Hooks in first 3 seconds, emotion-driven, shareable, trend-jacking with relevance.
Crisis Management: Pause scheduled content, acknowledge quickly, investigate, respond transparently.
Tools: Hootsuite, Buffer, Sprout Social, Canva, CapCut, Later, Brandwatch for listening.
        """,
    },
    {
        "title": "Finance and Accounting Interview Guide",
        "category": "finance",
        "content": """
Finance Interview Topics:
Financial Statements: Income statement (P&L), Balance sheet (assets=liabilities+equity), Cash flow.
Financial Modeling: DCF (Discounted Cash Flow), LBO, M&A models. Excel proficiency essential.
Valuation: P/E ratio, EV/EBITDA, comparable company analysis, precedent transactions.
Budgeting: Zero-based vs incremental budgeting. Variance analysis, reforecasting.
Working Capital: Current assets minus current liabilities. Cash conversion cycle.
Risk Management: Identify, assess, mitigate. Hedging, insurance, diversification.
ERP Systems: SAP FI/CO, Oracle Financials, NetSuite. Month-end close process.
Financial KPIs: Gross margin, EBITDA, ROE, ROA, current ratio, debt-to-equity.
        """,
    },
]

    ingested = []
    for doc_data in seed_documents:
        try:
            chunk_ids = rag_pipeline.ingest_document(**doc_data)
            ingested.append({"title": doc_data["title"], "chunks": len(chunk_ids)})
        except Exception as e:
            ingested.append({"title": doc_data["title"], "error": str(e)})

    return {"seeded": ingested, "total": len(ingested)}