

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv
from pathlib import Path
import os


def embed_documents(question,model,chunks,embeddings):
    # embeddings=model.encode(chunks)
  
    # maps=zip(chunks,embeddings)
    # for a,b in maps:
    #     chunks_map[a].append(b)
    
    question_embed=model.encode([question])
    scores=cosine_similarity(question_embed.reshape(1, -1), embeddings)
    results=zip(scores[0],chunks)
    ranked_results=sorted(results,key=lambda x:x[0],reverse=True)
    # Project directory
    BASE_DIR = Path(__file__).resolve().parent.parent


    load_dotenv(BASE_DIR / ".env")
    try:
        num_chunks=int(os.getenv(("TOP_K"),3))
    except ValueError:
        num_chunks=3
    top_3_chunks=ranked_results[:num_chunks]
   
    return top_3_chunks


        
