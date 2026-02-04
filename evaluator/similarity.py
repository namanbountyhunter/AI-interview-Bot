from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def evaluate_answer(user_answer, ideal_answer):
    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([user_answer, ideal_answer])
    similarity = cosine_similarity(vectors[0], vectors[1])[0][0]
    score = round(similarity * 100, 2)
    return score

def generate_feedback(score):
    if score >= 75:
        return "Excellent answer! You covered the key points very well."
    elif score >= 50:
        return "Good answer, but you can improve by adding more details."
    elif score >= 30:
        return "Average answer. Try to explain the concept more clearly."
    else:
        return "Needs improvement. Please revise the fundamentals."