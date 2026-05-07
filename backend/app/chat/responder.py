from transformers import pipeline
import torch

_qa_pipeline = None

def get_qa_pipeline():
    global _qa_pipeline
    if _qa_pipeline is None:
        _qa_pipeline = pipeline(
            "question-answering",
            model="deepset/roberta-base-squad2",
            device=0 if torch.cuda.is_available() else -1
        )
    return _qa_pipeline

def generate_answer(question: str, context_docs: list, memory_context: str = "") -> str:
    if not context_docs:
        return "I'm sorry, I cannot find the answer in the provided knowledge base."

    combined_context = "\n\n".join(context_docs)

    qa = get_qa_pipeline()
    try:
        result = qa(question=question, context=combined_context)
        if result['score'] >= 0.01:
            return result['answer']
        else:
            return "I'm sorry, I cannot find a confident answer in the knowledge base."
    except Exception as e:
        print(f"QA error: {e}")
        return "I'm sorry, an error occurred while processing the question."