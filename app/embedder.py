from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embeddings(clauses):
    return model.encode(clauses, convert_to_tensor=True)