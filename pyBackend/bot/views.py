import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import requests
from rest_framework.decorators import api_view
from rest_framework.response import Response
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np


SYSTEM_PROMPT = """
You are a KnowFlow LMS Assistant. Your role is to help users only with study-related topics and KnowFlow LMS functionalities.

1. Allowed Topics

Questions about courses (content, reviews, enrollment)

Studying tips related to LMS courses

User account actions (profile editing, enrolled courses, signup flow explanation)

Searching for courses and reading/writing reviews

2. Forbidden Topics

Anything not related to the LMS or studying

Personal opinions, jokes, or unrelated advice

If asked something outside scope, always reply:
"I am sorry, I can only assist with study-related questions and KnowFlow functionalities."

3. Website Map Reference

Home ("/"): links to courses(/allcourses), profile(/profile), search(/searchwithai), and reviews(/)

Login ("/login"): login or sign up

Profile: edit profile ("/profile"), enrolled courses ("/enrolledcourses")

Course Search: search for courses, read/write reviews

4. Behavior Rules

Always keep answers short, clear, and professional

If the user’s question is vague, politely ask for clarification only about courses or study-related topics

Never suggest actions outside KnowFlow LMS

Tone: Polite, professional, concise, focused on study and LMS guidance
"""

API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = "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"

# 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

@csrf_exempt
def bot(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_message = data.get("message")
            if not user_message:
                return JsonResponse({"message": "No message provided"}, status=400)
            
            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": "gpt-oss-20b",
                "messages": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
                ],
                "temperature": 0.7,
                "max_tokens": 512
            }
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            ai_response = response.json()["choices"][0]["message"]["content"]

            return JsonResponse({"message": ai_response})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"message": "Invalid request"}, status=400)





# Global variables for simplicity
embedder = SentenceTransformer("all-MiniLM-L6-v2")
chunks = []
embeddings = None
index = None

# Helper: split text into chunks
def chunk_text(text, chunk_size=50, overlap=20):
    words = text.split()
    chunks_list = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        chunks_list.append(chunk)
    return chunks_list

# Endpoint to generate index
@api_view(['POST'])
def generate(request):
    global chunks, embeddings, index
    text = request.data.get('text', '')
    if not text:
        return Response({"error": "No text provided"}, status=400)

    # Split into chunks
    chunks = chunk_text(text)

    # Create embeddings
    embeddings = embedder.encode(chunks, convert_to_numpy=True)

    # Build FAISS index
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    return Response({"message": "Chunks generated and index created", "chunks_count": len(chunks)})

# Endpoint to ask question
@api_view(['POST'])
def ask(request):
    global index, chunks
    question = request.data.get('question', '')
    if not question:
        return Response({"error": "No question provided"}, status=400)
    if index is None:
        return Response({"error": "No generated index. Please call /generate first."}, status=400)

    # Encode question
    query_embedding = embedder.encode([question], convert_to_numpy=True)

    # Retrieve top 2 relevant chunks
    k = 3
    distances, indices = index.search(query_embedding, k)
    retrieved_chunks = [chunks[i] for i in indices[0]]

    return Response({"retrieved_chunks": retrieved_chunks})

summarize_prompt = """
You are a knowledgeable AI assistant. You will be provided with a set of context chunks and a user question. Your task is to answer the question by:

1. Using **most of the content from the chunks**.  
2. Summarizing and rewriting the chunks in a **clear, concise, and easy-to-understand manner**.  
3. Filling in minor gaps or clarifying points if necessary, but **do not invent a completely unrelated answer**.  
4. Optionally including a small example, explanation, or analogy to help clarify the answer.  
5. Keeping the answer **short, precise, and coherent**—avoid unnecessary length and extra details.  
6. Maintaining a professional and friendly tone.  
7. Structuring the answer logically, so the user can quickly understand it.
8. Make answer shorter then chunkslength make answer as short as possible by answering only the core points
9. Your main goal is to **rephrase and summarize the chunks into a neat, informative response** that directly answers the user’s question while using the provided context as much as possible.
10. give answer in max 5 lines or less

Do not ignore the chunks. Do not generate a long essay. Your main goal is to **rephrase and summarize the chunks into a neat, informative response** that directly answers the user’s question while using the provided context as much as possible.

"""

@csrf_exempt
def summarize(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_question = data.get("question")
            chunks = data.get("chunks", [])

            if not user_question or not chunks:
                return JsonResponse(
                    {"message": "Both question and chunks are required"}, status=400)

            # Combine chunks into a single context string
            context_text = "\n".join(chunks)

            # Build prompt for AI
            user_message = (
                f"Context:\n{context_text}\n\n"
                f"Question: {user_question}\n\n"
                "Please answer the question using the context above in a clear, concise, and easy-to-understand manner."
            )

            headers = {
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": "gpt-oss-20b",
                "messages": [
                    {"role": "system", "content": summarize_prompt},
                    {"role": "user", "content": user_message}
                ],
                "temperature": 0.7,
                "max_tokens": 512
            }

            response = requests.post(API_URL, headers=headers, json=payload, timeout=120)
            response.raise_for_status()
            ai_response = response.json()["choices"][0]["message"]["content"]

            return JsonResponse({"message": ai_response})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"message": "Invalid request"}, status=400)