import os
import sys
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Make sure backend folder is in Python path for importing ingest module
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.config import settings
from app.rag.ingest import ingest_role_kb

ROLE_PDF_CONTENT = {
    "AI-ML Engineer": [
        ("transformers_deep_dive.pdf", "Transformer Architectures & Self-Attention Manual", 
         "The Transformer architecture has revolutionized modern Artificial Intelligence. At its core is the self-attention mechanism. "
         "Self-attention allows the model to compute dynamic weights between different tokens in a sequence, irrespective of their distance. "
         "Unlike recurrent networks which process tokens sequentially, Transformers process all tokens in parallel, enabling massive speedups on GPUs. "
         "Multi-head attention extends self-attention by performing the attention computation multiple times in parallel with different learnable projection matrices. "
         "This allows the model to jointly attend to information from different representation subspaces at different positions. "
         "For example, one head might focus on syntactic relationships (like subject-verb agreement) while another focuses on semantic associations (like coreference resolution). "
         "Therefore, multi-head attention performs significantly better than single-head attention in complex natural language understanding tasks."),
         
        ("imbalanced_learning.pdf", "Loss Functions & Class Imbalance Guide",
         "When training deep learning classification models with highly imbalanced class distributions, traditional Cross-Entropy Loss suffers. "
         "The model tends to overfit to the majority class and fail on minority class instances, because easy-to-classify background examples dominate the loss. "
         "To mitigate this, Focal Loss was introduced. Focal Loss adds a modulating factor (1 - p_t)^gamma to the standard cross-entropy loss, "
         "which dynamically scales the loss based on prediction confidence. As gamma increases, the relative loss for well-classified examples is down-weighted, "
         "forcing the model to focus training updates on hard, misclassified negative examples. "
         "Other training strategies include class-balanced sampling, synthetic minority oversampling (SMOTE), and applying class weights inverse to the frequency in the dataset. "
         "These techniques prevent the gradients from being overwhelmed by majority class samples."),

        ("vector_db_essentials.pdf", "Vector Databases & Indexing Strategies",
         "Vector Databases are built for fast similarity search on high-dimensional embeddings. The two main indexing strategies are HNSW and IVFFlat. "
         "HNSW (Hierarchical Navigable Small World) constructs a multi-layer graph where layers correspond to different skip-lists. "
         "Query latency is extremely low because similarity search traverses the upper layers with large steps, then refines search on bottom layers with short steps. "
         "However, HNSW consumes significant memory due to graph structure storage. "
         "In contrast, IVFFlat (Inverted File Flat) clusters the vector space using K-Means and maps each cluster centroid to an inverted list of vectors. "
         "Querying IVFFlat only requires computing distance to the nearest centroids and searching their inverted lists, reducing search space. "
         "IVFFlat has a low memory footprint but higher query latency and potentially lower recall accuracy compared to HNSW."),

        ("model_compression.pdf", "Model Quantization & Edge Deployment",
         "Deploying large neural networks on resource-constrained edge devices requires model compression techniques like quantization. "
         "Post-Training Quantization (PTQ) converts weights and activations from FP32 to INT8 after training is completed. "
         "PTQ is fast and requires no retraining or source datasets, but it can cause significant accuracy drops in sensitive architectures. "
         "Quantization-Aware Training (QAT) models the quantization error during both the forward and backward passes of training. "
         "This allows the model parameters to adapt and compensate for the loss of precision, keeping accuracy high. "
         "In edge environments with stable data profiles, PTQ is sufficient; however, for highly sensitive tasks or low-bit quantization (e.g. INT4), QAT is required.")
    ],
    "Backend Engineer": [
        ("postgres_internals.pdf", "Database Concurrency & PostgreSQL Locking Manual",
         "PostgreSQL manages concurrency using Multi-Version Concurrency Control (MVCC). However, explicit locking is sometimes needed. "
         "Pessimistic Locking uses explicit database locks (such as SELECT FOR UPDATE) to block other write transactions until the current transaction commits. "
         "This prevents write conflicts but reduces throughput and increases deadlock probability. "
         "Optimistic Concurrency Control (OCC) does not lock rows. Instead, it checks if the data has been modified by another transaction before committing, "
         "usually via a version column or timestamp. If a conflict is detected, the transaction aborts and retries. "
         "For high-concurrency systems with low write contention, OCC performs significantly better as it avoids lock acquisition overhead. "
         "For high write contention, Pessimistic Locking is preferred to avoid constant transaction retries."),

        ("caching_at_scale.pdf", "Caching Strategies & Cache Stampede Guide",
         "A Cache Stampede, or thundering herd, occurs when a highly requested cache key expires, and millions of concurrent requests miss the cache "
         "and hit the database simultaneously. This can cause database overload, elevated latencies, and service outages. "
         "To mitigate cache stampedes, developers implement mutual exclusion locks (mutex) or distributed locks. Only the first request acquiring the lock "
         "queries the database and updates the cache, while other requests wait or receive stale data temporarily. "
         "Another approach is background pre-calculation, where a background cron job periodically updates the cache before the TTL expires, "
         "ensuring that the cache key is never empty when requested by users. Probabilistic early expiration (XFetch algorithm) is also used."),

        ("api_design_patterns.pdf", "API Design & Idempotency Implementations",
         "Idempotency ensures that making the same API request multiple times produces the same result without duplicate side-effects. "
         "For payment APIs, double-submitting a charge request must not lead to double-billing. "
         "A robust idempotency mechanism requires the client to send a unique Idempotency-Key header with every mutating request. "
         "The server checks if this key exists in a fast key-value store like Redis. If it exists, the server returns the cached response. "
         "If it doesn't, the server acquires a lock on the key, executes the payment, saves the response in Redis with a TTL (e.g., 24 hours), and releases the lock. "
         "This guarantees safety and consistent performance even during client retries or network failures."),

        ("distributed_databases.pdf", "Database Sharding & Scaling Techniques",
         "Sharding divides a large database into smaller, faster, more easily managed parts called shards. "
         "Range-based sharding partitions data based on ranges of an attribute value (e.g., alphabetical ranges or date ranges). "
         "It makes range queries fast but can create hotspots (e.g., all new users write to the latest date shard). "
         "Hash-based sharding applies a hash function to the sharding key to distribute rows evenly across shards. "
         "It prevents hotspots but turns range queries into scatter-gather events where the query coordinator must query every single shard and merge the results. "
         "Cross-shard queries can be optimized by maintaining materialized views or global secondary indexes.")
    ],
    "Data Scientist": [
        ("statistical_experiments.pdf", "A/B Testing & Statistical Power Manual",
         "A/B testing evaluates product modifications using statistical hypotheses. Statistical Power (1 - Beta) is the probability of "
         "correctly detecting a true effect (i.e. rejecting the null hypothesis when the alternative hypothesis is true). "
         "Factors that directly impact statistical power are the sample size, significance level (Alpha), effect size (Minimum Detectable Effect, or MDE), "
         "and the variance of the metrics. Increasing sample size or effect size increases power, while higher variance reduces power. "
         "To calculate the minimum sample size required for an A/B test, you use power analysis, "
         "which takes Alpha (usually 0.05), Beta (usually 0.20 for 80% power), the baseline conversion rate, and the MDE. "
         "This prevents running underpowered tests which miss true product improvements."),

        ("feature_engineering.pdf", "Feature Normalization & Dimensionality Reduction",
         "Dimensionality reduction simplifies datasets while preserving key information. Principal Component Analysis (PCA) "
         "is a popular linear technique that projects high-dimensional data onto orthogonal axes of maximum variance. "
         "Because PCA calculates eigenvalues and eigenvectors based on the covariance matrix, it is highly sensitive to the scale of features. "
         "If features are not normalized or standardized (mean=0, variance=1) before applying PCA, features with larger raw scales (like salary in thousands) "
         "will dominate the variance calculations compared to features with smaller scales (like age). "
         "This results in principal components that simply align with the largest-scale variables, rendering the dimension reduction mathematically biased and inaccurate."),

        ("ensemble_methods.pdf", "Ensemble Methods & Tree-Based Classification",
         "Ensemble methods combine multiple machine learning models to improve predictive performance. "
         "Random Forests use bagging (Bootstrap Aggregating) to train many decision trees in parallel. "
         "Each tree is trained on a random sample of rows and features, and they are averaged to reduce variance without increasing bias. "
         "Gradient Boosting Machines (GBM) train trees sequentially, where each new tree is fit on the residual errors of the previous trees. "
         "This sequentially reduces bias but increases the risk of overfitting if the learning rate is too high. "
         "XGBoost implements regularization (L1 and L2 weight penalties) in its objective function to penalize model complexity and prevent overfitting, "
         "making it highly robust compared to standard GBMs.")
    ]
}

def generate_pdf(output_path, title, body_text):
    """Creates a basic PDF using ReportLab flowables."""
    doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        name='TitleStyle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=15
    )
    
    body_style = ParagraphStyle(
        name='BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=16,
        textColor=colors.HexColor('#334155'),
        spaceAfter=12
    )

    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 10))
    
    # Write text paragraphs
    story.append(Paragraph(body_text, body_style))
    
    # Add some mock page filler to create multiple pages
    story.append(Spacer(1, 20))
    story.append(Paragraph("--- End of Reference Chapter ---", body_style))
    
    doc.build(story)

def main():
    kb_dir = os.path.abspath(settings.KNOWLEDGE_BASE_DIR)
    os.makedirs(kb_dir, exist_ok=True)
    
    print("Generating sample PDF knowledge base files...")
    
    for role, files in ROLE_PDF_CONTENT.items():
        role_dir = os.path.join(kb_dir, role)
        os.makedirs(role_dir, exist_ok=True)
        print(f"\nRole Folder: {role}")
        
        for filename, title, text in files:
            file_path = os.path.join(role_dir, filename)
            generate_pdf(file_path, title, text)
            print(f"  Generated: {filename} at {file_path}")
            
    print("\nPDF generation complete. Starting ChromaDB Ingestion...")
    
    # Run ingestion for each role folder
    for role in ROLE_PDF_CONTENT.keys():
        print(f"\n--- Ingesting {role} ---")
        ingest_role_kb(role)
        
    print("\nKnowledge base successfully seeded and ingested into ChromaDB!")

if __name__ == "__main__":
    main()
