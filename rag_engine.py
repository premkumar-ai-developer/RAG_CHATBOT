import os
import yaml
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from langchain.chains import ConversationalRetrievalChain


class RAGEngine:
    def __init__(self):
        #LOAD CONFIG
        with open("rag_config.yaml", "r") as f:
            self.config = yaml.safe_load(f)

        pdf_path = self.config["data"]["file_path"]

        #CHECK FILE
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f" PDF not found at: {pdf_path}")

        #LOAD PDF
        loader = PyPDFLoader(pdf_path)
        documents = loader.load()

        print(f" Loaded documents: {len(documents)}")
        
        if len(documents) == 0:
            raise ValueError(" PDF has no readable text")
        
        print("Document Loaded successfully")

        #SPLIT TEXT
        splitter = CharacterTextSplitter(
            chunk_size=self.config["text_splitter"]["chunk_size"],
            chunk_overlap=self.config["text_splitter"]["chunk_overlap"],
        )

        docs = splitter.split_documents(documents)

        print(f" Created chunks: {len(docs)}")

        print("chunks created Successfully")

        #EMBEDDINGS
        embeddings = HuggingFaceEmbeddings(
            model_name=self.config["embedding"]["model_name"]
        )
        print("Embeddings Done")
        #VECTOR DB
        db = FAISS.from_documents(docs, embeddings)

        self.retriever = db.as_retriever(
            search_kwargs={"k": self.config["vector_db"]["top_k"]}
        )
        print("vector DB ------> working successfully")
        #LLM
        self.llm = Ollama(
            model=self.config["llm"]["model"],
            temperature=self.config["llm"]["temperature"],
        )
        print("LLM Model connecting Successfully ")
        #MEMORY
        self.memory = ConversationBufferMemory(
            memory_key=self.config["memory"]["memory_key"],
            return_messages=self.config["memory"]["return_messages"],
        )
        print("Memory creating sucessfully")
        #PROMPT
        self.prompt = PromptTemplate(
            input_variables=["chat_history", "context", "question"],
            template=self.config["prompt"]["template"],
        )
        print("Promp Template working successfully")
        #RAG CHAIN
        self.qa_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.retriever,
            memory=self.memory,
            combine_docs_chain_kwargs={"prompt": self.prompt},
            return_source_documents=False
        )
        print("Retrieval working successfully")
    #CHAT
    def chat(self, question: str):
        print("\n==============================")
        print("USER QUESTION:", question)

        if not question.strip():
            return "Please enter a valid question."

        try:
           
           #RETRIEVAL
           docs = self.retriever.invoke(question)
           print(" Retrieved docs:", len(docs))

           #OUT OF CONTEXT
           if len(docs) == 0:
              return "Out of context"

           #RAG RESPONSE
           result = self.qa_chain.invoke({"question": question})
           print(" RAW RESULT:", result)

           answer = result.get("answer", "")

           #EMPTY CHECK
           if not answer or not answer.strip():
               return " Model returned empty response"

           #CLEAN OUTPUT ----------------
           answer = " ".join(answer.split())
           return answer

        except Exception as e:
          print(" ERROR:", str(e))
          return f"Error: {str(e)}"

#TEST 
if __name__ == "__main__":
    rag = RAGEngine()

    while True:
        q = input("\nAsk: ")
        print("Answer:", rag.chat(q))