from sentence_transformers import SentenceTransformer, util
import os

# Lazy load model - only load when first needed
_model = None

def get_model():
    """Lazy load model to reduce startup memory usage"""
    global _model
    if _model is None:
        # Force CPU-only to avoid GPU memory allocation
        os.environ['CUDA_VISIBLE_DEVICES'] = ''
        _model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
    return _model

def evaluate_answer_bert(user_answer, ideal_answer):
    model = get_model()
    # Use numpy arrays instead of tensors to save memory
    user_embedding = model.encode(user_answer, convert_to_numpy=True)
    ideal_embedding = model.encode(ideal_answer, convert_to_numpy=True)

    similarity = util.cos_sim(user_embedding, ideal_embedding)
    score = round(float(similarity[0][0]) * 100, 2)

    return score