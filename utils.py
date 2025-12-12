from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import ChatOpenAI
from langchain.schema import Document
from dotenv import load_dotenv

load_dotenv()

def load_file(file):
    with open(file, "r", encoding="utf-8") as f:
        return f.read()

def text_splitting(text):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=150,
        chunk_overlap=40
    )

    chunks = splitter.split_text(text)

    docs = [
        Document(
            page_content=chunk,
            metadata={"chunk_id": i}
        )
        for i, chunk in enumerate(chunks)
    ]

    embeddings = OpenAIEmbeddings()
    db = FAISS.from_documents(docs, embeddings)

    return db

def retrieving(db, query, history):
    retriever = db.as_retriever(search_kwargs={"k": 5})
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    retrieved_docs = retriever.get_relevant_documents(query)
    context = "\n\n".join(d.page_content for d in retrieved_docs)

    prompt = f"""
You are an expert senior software engineer and AI assistant.
Use retrieved code context + conversation history.
Never hallucinate code that is not present.

Conversation history:
{history}

Relevant code:
{context}

User Query:
{query}

Give the best possible correct answer.
"""

    response = llm.invoke(prompt)
    return response.content.strip()
