

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import pathlib




def embed_documents(question,model,chunks,chunks_map):
    embeddings=model.encode(chunks)
  
    maps=zip(chunks,embeddings)
    for a,b in maps:
        chunks_map[a].append(b)
    
    question_embed=model.encode([question])
    scores=cosine_similarity(question_embed.reshape(1, -1), embeddings)
    results=zip(scores[0],chunks)
    ranked_results=sorted(results,key=lambda x:x[0],reverse=True)
    top_3=ranked_results[:3]
    print("YESSSS")
    return top_3


        
