# pip install sentence-transformers faiss-cpu

from sentence_transformers import SentenceTransformer
import faiss

# 1. Load text
# with open("paragraph.txt", "r", encoding="utf-8") as f:
#     text = f.read()

text="""Artificial intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior. 
It involves areas such as machine learning, natural language processing, robotics, and computer vision. 
AI is increasingly being used in healthcare, finance, education, and many other industries. 
One of the main goals of AI is to create systems that can perform tasks that normally require human intelligence.
"""

# 2. Split into chunks
def chunk_text(text, chunk_size=20, overlap=10):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks

chunks = chunk_text(text)

# 3. Create embeddings
embedder = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = embedder.encode(chunks, convert_to_numpy=True)

# 4. Store in FAISS
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)

# 5. Ask a question
while True:
    query = input("Ask your question: ")
    query_embedding = embedder.encode([query], convert_to_numpy=True)

    # 6. Retrieve top relevant chunks
    k = 2
    distances, indices = index.search(query_embedding, k)
    retrieved_chunks = [chunks[i] for i in indices[0]]

    print("\nMost relevant text:\n")
    for i, chunk in enumerate(retrieved_chunks, 1):
        print(f"{i}. {chunk}\n")
