from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer('all-MiniLM-L6-v2')

def evaluate_answer_bert(user_answer, ideal_answer):
    user_embedding = model.encode(user_answer, convert_to_tensor=True)
    ideal_embedding = model.encode(ideal_answer, convert_to_tensor=True)

    similarity = util.cos_sim(user_embedding, ideal_embedding)
    score = round(float(similarity[0][0]) * 100, 2)

    return score