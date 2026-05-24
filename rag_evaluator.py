from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevance,
    context_precision,
    context_recall
)

from ragas.llms import LangchainLLM
from datasets import Dataset
from langchain_core.runnables import RunnablePassthrough
from langchain_core.prompts import ChatPromptTemplate


# ------------------------------------------------
# Build evaluation chain
# ------------------------------------------------
def build_eval_chain(llm, retriever):
    prompt = ChatPromptTemplate.from_template(
        """Use ONLY the given context to answer the question.

Context:
{context}

Question:
{question}

Answer clearly:"""
    )

    eval_chain = (
        {
            "context": retriever | (lambda docs: "\n\n".join(d.page_content for d in docs)),
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
    )

    return eval_chain


# ------------------------------------------------
# Evaluate RAG System
# ------------------------------------------------
def evaluate_rag(llm, retriever, test_questions, ground_truths):

    # Build chain
    eval_chain = build_eval_chain(llm, retriever)

    answers, contexts = [], []

    for q in test_questions:
        # Generate answer using your Llama model
        result = eval_chain.invoke(q)
        answers.append(result)

        # Retrieve context docs
        docs = retriever.get_relevant_documents(q)
        contexts.append([d.page_content for d in docs])

    # Build HuggingFace dataset
    dataset = Dataset.from_dict({
        "question": test_questions,
        "answer": answers,
        "contexts": contexts,
        "ground_truth": ground_truths
    })

    # Wrap llama model for RAGAS evaluator
    ragas_llm = LangchainLLM(llm)

    # Run evaluation
    scores = evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevance,
            context_precision,
            context_recall
        ],
        llm=ragas_llm
    )

    return scores
