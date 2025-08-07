# from fastapi import FastAPI, HTTPException, Depends, status
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# from fastapi.middleware.cors import CORSMiddleware
# from pydantic import BaseModel, HttpUrl
# from typing import List
# import uvicorn
# from contextlib import asynccontextmanager

# # Pydantic Models
# class RunSubmissionRequest(BaseModel):
#     documents: HttpUrl
#     questions: List[str]

# class RunSubmissionResponse(BaseModel):
#     answers: List[str]

# class ErrorResponse(BaseModel):
#     detail: str
#     error_code: str = None

# # Security
# security = HTTPBearer()

# # Expected bearer token
# EXPECTED_TOKEN = "9373d96d205d39bf12860f836d4720a7bf802d2677481a2c46cc59de32a24134"

# async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
#     """Verify the bearer token"""
#     if credentials.credentials != EXPECTED_TOKEN:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Invalid authentication token",
#             headers={"WWW-Authenticate": "Bearer"},
#         )
#     return credentials.credentials

# # Lifespan events
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # Startup
#     print("🚀 Starting HackRX API Server...")
#     print("✅ Team token loaded successfully")
    
#     # Initialize services here
#     # await init_database()
#     # await init_pinecone()
#     # await init_openai()
    
#     yield
    
#     # Shutdown
#     print("🛑 Shutting down HackRX API Server...")
#     # await cleanup_services()

# # FastAPI app
# app = FastAPI(
#     title="HackRX API",
#     description="API for document question answering system",
#     version="1.0.0",
#     lifespan=lifespan,
#     docs_url="/docs",
#     redoc_url="/redoc"
# )

# # CORS middleware
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # Configure appropriately for production
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Routes
# @app.get("/")
# async def root():
#     """Health check endpoint"""
#     return {"message": "HackRX API is running", "status": "healthy"}

# @app.get("/health")
# async def health_check():
#     """Detailed health check"""
#     return {
#         "status": "healthy",
#         "version": "1.0.0",
#         "services": {
#             "database": "connected",  # Replace with actual checks
#             "vector_db": "connected",
#             "llm": "connected"
#         }
#     }

# @app.post(
#     "/hackrx/run",
#     response_model=RunSubmissionResponse,
#     responses={
#         200: {"model": RunSubmissionResponse},
#         400: {"model": ErrorResponse},
#         401: {"model": ErrorResponse},
#         500: {"model": ErrorResponse}
#     },
#     summary="Run Submissions",
#     description="Process documents and answer questions using AI"
# )
# async def run_submissions(
#     request: RunSubmissionRequest,
#     token: str = Depends(verify_token)
# ):
#     """
#     Process documents and answer questions
    
#     - **documents**: URL to the document to be processed
#     - **questions**: List of questions to be answered based on the document
    
#     Returns a list of answers corresponding to each question.
#     """
#     try:
#         # Validate input
#         if not request.questions:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="Questions list cannot be empty"
#             )
        
#         if len(request.questions) > 50:  # Set reasonable limit
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="Too many questions. Maximum 50 questions allowed."
#             )
        
#         # TODO: Implement the actual logic
#         # 1. Download/fetch document from URL
#         # document_content = await fetch_document(request.documents)
        
#         # 2. Process document with vector database
#         # embeddings = await process_document_embeddings(document_content)
#         # await store_in_pinecone(embeddings)
        
#         # 3. Answer questions using LLM
#         # answers = await answer_questions_with_gpt4(request.questions, document_content)
        
#         # Placeholder response - replace with actual implementation
#         placeholder_answers = [
#             f"Answer to question {i+1}: {question[:50]}..." 
#             for i, question in enumerate(request.questions)
#         ]
        
#         return RunSubmissionResponse(answers=placeholder_answers)
        
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(
#             status_code=status.HTTP_500_INTERNAL_SERVERError,
#             detail=f"Internal server error: {str(e)}"
#         )

# # Additional utility endpoints
# @app.get("/api/v1/status")
# async def api_status(token: str = Depends(verify_token)):
#     """Get API status - requires authentication"""
#     return {
#         "api_version": "v1",
#         "status": "operational",
#         "endpoints": {
#             "run_submissions": "/hackrx/run"
#         }
#     }

# # Error handlers
# @app.exception_handler(404)
# async def not_found_handler(request, exc):
#     return {"detail": "Endpoint not found", "error_code": "NOT_FOUND"}

# @app.exception_handler(500)
# async def internal_error_handler(request, exc):
#     return {"detail": "Internal server error", "error_code": "INTERNAL_ERROR"}

# # Development server
# if __name__ == "__main__":
#     uvicorn.run(
#         "main:app",
#         host="0.0.0.0",
#         port=8000,
#         reload=True,
#         log_level="info"
#     )

# # Service layer functions (to be implemented)
# async def fetch_document(document_url: str) -> str:
#     """Fetch document content from URL"""
#     # TODO: Implement document fetching logic
#     # Handle different document types (PDF, DOC, etc.)
#     pass

# async def process_document_embeddings(content: str) -> List[dict]:
#     """Process document and create embeddings"""
#     # TODO: Implement document processing and embedding generation
#     # Use appropriate chunking strategy
#     pass

# async def store_in_pinecone(embeddings: List[dict]) -> bool:
#     """Store embeddings in Pinecone vector database"""
#     # TODO: Implement Pinecone storage logic
#     pass

# async def answer_questions_with_gpt4(questions: List[str], context: str) -> List[str]:
#     """Use GPT-4 to answer questions based on document context"""
#     # TODO: Implement GPT-4 integration
#     # Use appropriate prompting strategy
#     pass




import os
import json
import time
import asyncio
import hashlib
import requests
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import urllib.parse
from pathlib import Path
import tempfile
import numpy as np

# FastAPI imports
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
import uvicorn
from contextlib import asynccontextmanager

# Optimized imports - minimal LangChain with FAISS + local embeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAI
from langchain.schema import Document
from langchain_community.vectorstores import FAISS
from langchain.embeddings.base import Embeddings

# Core imports
import PyPDF2
import google.generativeai as genai

# Local embedding imports
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()

# Pydantic Models
class RunSubmissionRequest(BaseModel):
    documents: HttpUrl
    questions: List[str]

class RunSubmissionResponse(BaseModel):
    answers: List[str]

class ErrorResponse(BaseModel):
    detail: str
    error_code: str = None

# Security
security = HTTPBearer()

# Expected bearer token
EXPECTED_TOKEN = "9373d96d205d39bf12860f836d4720a7bf802d2677481a2c46cc59de32a24134"

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify the bearer token"""
    if credentials.credentials != EXPECTED_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return credentials.credentials

class LocalMiniLMEmbeddings(Embeddings):
    """Local all-MiniLM-L6-v2 embeddings for ultra-fast processing"""
    
    def __init__(self):
        print("🔧 Loading all-MiniLM-L6-v2 model locally...")
        start_time = time.time()
        
        # Load the lightweight but accurate model
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        load_time = time.time() - start_time
        print(f"✅ Local embedding model loaded in {load_time:.2f}s")
        print(f"📏 Embedding dimension: {self.model.get_sentence_embedding_dimension()}")
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of documents"""
        print(f"🧮 Creating embeddings for {len(texts)} documents...")
        start_time = time.time()
        
        # Batch encode for maximum efficiency
        embeddings = self.model.encode(
            texts, 
            batch_size=32,  # Optimal batch size for speed
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        embedding_time = time.time() - start_time
        print(f"⚡ Local embeddings created in {embedding_time:.2f}s")
        print(f"📊 Speed: {len(texts)/embedding_time:.1f} docs/second")
        
        return embeddings.tolist()
    
    def embed_query(self, text: str) -> List[float]:
        """Embed a single query"""
        embedding = self.model.encode([text], convert_to_numpy=True)
        return embedding[0].tolist()

class UltraFastRAGProcessor:
    def __init__(self):
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Configure Gemini
        genai.configure(api_key=self.gemini_api_key)
        
        # Ultra-fast LLM configuration
        self.llm = GoogleGenerativeAI(
            model="gemini-1.5-flash",
            temperature=0.0,
            max_output_tokens=2000,
            google_api_key=self.gemini_api_key
        )
        
        # Initialize local embeddings (much faster than API calls)
        print("🚀 Initializing local embedding system...")
        self.embeddings = LocalMiniLMEmbeddings()
        
        # Ultra-fast text splitter with optimized parameters
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,  # Slightly larger chunks for better context
            chunk_overlap=50,  # More overlap for better retrieval
            separators=["\n\n", "\n", ". ", " "]
        )
        
        # Cache directory for FAISS vector stores
        self.cache_dir = Path("faiss_cache")
        self.cache_dir.mkdir(exist_ok=True)
        
        # Current document tracking
        self.current_document_id = None
        self.current_vectorstore = None
    
    def generate_pdf_id(self, pdf_input: str) -> str:
        """Generate unique ID for PDF based on URL/path and content hash"""
        if self.is_url(pdf_input):
            try:
                response = requests.head(pdf_input, timeout=10)
                content_length = response.headers.get('content-length', '0')
                last_modified = response.headers.get('last-modified', '')
                etag = response.headers.get('etag', '')
                
                id_string = f"{pdf_input}_{content_length}_{last_modified}_{etag}"
            except:
                id_string = pdf_input
        else:
            try:
                stat = os.stat(pdf_input)
                id_string = f"{pdf_input}_{stat.st_mtime}_{stat.st_size}"
            except:
                id_string = pdf_input
        
        return hashlib.md5(id_string.encode()).hexdigest()
    
    def is_url(self, input_string: str) -> bool:
        """Check if input is a URL"""
        return input_string.startswith(('http://', 'https://'))
    
    def download_pdf_from_url(self, url: str) -> str:
        """Download PDF from URL and return temporary file path"""
        try:
            print(f"📥 Downloading PDF from URL...")
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    temp_file.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        percent = (downloaded / total_size) * 100
                        print(f"\r📥 Download progress: {percent:.1f}%", end="")
            
            print("\n✅ Download completed!")
            temp_file.close()
            return temp_file.name
            
        except Exception as e:
            raise Exception(f"Failed to download PDF: {e}")
    
    def get_pdf_path(self, pdf_input: str) -> tuple[str, bool]:
        """Handle PDF path conversion and return (path, is_temp_file)"""
        if self.is_url(pdf_input):
            temp_path = self.download_pdf_from_url(pdf_input)
            return temp_path, True
        elif pdf_input.startswith('file:///'):
            return urllib.parse.unquote(pdf_input[8:]), False
        else:
            return pdf_input, False
    
    def extract_text_fast(self, pdf_path: str) -> str:
        """Fast PDF text extraction with optimization"""
        text = ""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)
                print(f"📖 Extracting text from {page_count} pages...")
                
                # Process all pages for better content coverage
                for i, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    # Clean and normalize text
                    page_text = ' '.join(page_text.split())  # Normalize whitespace
                    text += page_text + "\n"
                    print(f"\r📄 Processing page {i+1}/{page_count}", end="")
                
                print("\n✅ Text extraction completed!")
                
        except Exception as e:
            raise Exception(f"Error reading PDF: {e}")
        return text
    
    def get_faiss_cache_path(self, pdf_id: str) -> Path:
        """Get FAISS cache file path for a specific document"""
        return self.cache_dir / f"{pdf_id}.faiss"
    
    def get_metadata_cache_path(self, pdf_id: str) -> Path:
        """Get metadata cache file path for a specific document"""
        return self.cache_dir / f"{pdf_id}_metadata.json"
    
    def load_cached_vectorstore(self, pdf_id: str) -> Optional[FAISS]:
        """Load cached FAISS vectorstore for specific document"""
        faiss_path = self.get_faiss_cache_path(pdf_id)
        metadata_path = self.get_metadata_cache_path(pdf_id)
        
        if faiss_path.exists() and metadata_path.exists():
            try:
                print(f"🔍 Found existing FAISS cache for document: {pdf_id[:12]}...")
                
                # Load metadata
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
                
                # Verify the cache is compatible with current embedding model
                if metadata.get('embedding_model') != 'all-MiniLM-L6-v2':
                    print("⚠️ Cache uses different embedding model, rebuilding...")
                    return None
                
                # Load FAISS vectorstore
                vectorstore = FAISS.load_local(
                    str(faiss_path), 
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                
                print(f"✅ Loaded cached vectors: {metadata.get('chunks_count', 0)} chunks")
                return vectorstore
                
            except Exception as e:
                print(f"⚠️ Failed to load cache: {e}")
                # Clean up corrupted cache files
                try:
                    faiss_path.unlink(missing_ok=True)
                    metadata_path.unlink(missing_ok=True)
                except:
                    pass
        
        return None
    
    def save_vectorstore_cache(self, pdf_id: str, vectorstore: FAISS, chunks_count: int, text_length: int):
        """Save FAISS vectorstore and metadata to cache"""
        try:
            faiss_path = self.get_faiss_cache_path(pdf_id)
            metadata_path = self.get_metadata_cache_path(pdf_id)
            
            # Save FAISS index
            vectorstore.save_local(str(faiss_path))
            
            # Save metadata with embedding model info
            metadata = {
                'pdf_id': pdf_id,
                'chunks_count': chunks_count,
                'text_length': text_length,
                'created_at': time.time(),
                'version': '3.0_faiss_local',
                'embedding_model': 'all-MiniLM-L6-v2',
                'embedding_dimension': 384
            }
            
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            print(f"💾 Cached FAISS vectors and metadata for future use")
            
        except Exception as e:
            print(f"⚠️ Failed to save cache: {e}")
    
    def create_faiss_vectorstore(self, text: str, pdf_id: str) -> tuple[FAISS, int]:
        """Create FAISS vector store with document isolation using local embeddings"""
        print("📝 Creating optimized document chunks...")
        documents = self.text_splitter.create_documents([text])
        
        # Add document ID to each chunk's metadata for isolation
        for doc in documents:
            doc.metadata['document_id'] = pdf_id
            doc.metadata['source'] = f"doc_{pdf_id}"
        
        print(f"⚡ Creating local FAISS embeddings for {len(documents)} chunks...")
        start_time = time.time()
        
        # Create FAISS vectorstore with local embeddings (ultra-fast)
        vectorstore = FAISS.from_documents(
            documents,
            self.embeddings
        )
        
        embedding_time = time.time() - start_time
        print(f"🚀 Local FAISS embeddings created in {embedding_time:.2f}s")
        print(f"📊 Processing speed: {len(documents)/embedding_time:.1f} chunks/second")
        
        # Cache the vectorstore
        self.save_vectorstore_cache(pdf_id, vectorstore, len(documents), len(text))
        
        return vectorstore, len(documents)
    
    def set_current_document(self, pdf_id: str, vectorstore: FAISS):
        """Set the current active document for isolated querying"""
        self.current_document_id = pdf_id
        self.current_vectorstore = vectorstore
        print(f"📌 Active document set to: {pdf_id[:12]}...")
    
    def search_current_document_only(self, query: str, k: int = 4) -> List[Document]:
        """Search only in the current document's vectors with optimized retrieval"""
        if not self.current_vectorstore or not self.current_document_id:
            print("⚠️ No active document set for searching!")
            return []
        
        try:
            # FAISS similarity search with local embeddings (lightning fast)
            results = self.current_vectorstore.similarity_search_with_score(query, k=k)
            
            # Filter by relevance score and document isolation
            filtered_results = []
            for doc, score in results:
                if (doc.metadata.get('document_id') == self.current_document_id and 
                    score < 1.5):  # Similarity threshold for all-MiniLM-L6-v2
                    filtered_results.append(doc)
            
            return filtered_results[:k]  # Return top k results
            
        except Exception as e:
            print(f"❌ Search error: {e}")
            return []
    
    async def batch_answer_questions(self, questions: List[str]) -> List[str]:
        """Process all questions in batch using only current document with enhanced context"""
        print(f"⚡ Processing {len(questions)} questions from current document only...")
        
        if not self.current_vectorstore or not self.current_document_id:
            print("❌ No active document! Cannot answer questions.")
            return ["No active document set"] * len(questions)
        
        # Pre-fetch relevant contexts from CURRENT DOCUMENT ONLY
        all_contexts = []
        search_start = time.time()
        
        for question in questions:
            try:
                # Use isolated search function with improved retrieval
                relevant_docs = self.search_current_document_only(question, k=4)
                context = " ".join([doc.page_content for doc in relevant_docs]) if relevant_docs else ""
                all_contexts.append(context[:1000])  # Increased context size for better accuracy
                
            except Exception as e:
                print(f"⚠️ Search error for question: {e}")
                all_contexts.append("")
        
        search_time = time.time() - search_start
        print(f"🔍 Document-isolated search completed in {search_time:.2f}s")
        
        # Create batch prompt with enhanced instructions
        batch_start = time.time()
        batch_prompt = f'''You are analyzing a specific document (ID: {self.current_document_id[:12]}). Answer each question based ONLY on the provided context from this document. If information is not found in the context, clearly state "Not found in this document".

Provide detailed, comprehensive answers that include:
- Specific details, numbers, percentages, and time periods
- Complete conditions, requirements, and limitations
- Exact policy terms and definitions
- All relevant information from the context
- Clear, well-structured explanations

'''
        
        for i, (question, context) in enumerate(zip(questions, all_contexts)):
            batch_prompt += f"Context {i+1}: {context}\n"
            batch_prompt += f"Q{i+1}: {question}\n"
            batch_prompt += f"A{i+1}: "
            batch_prompt += "\n\n"
        
        batch_prompt += "Provide comprehensive answers in format A1: answer, A2: answer, etc. Base answers ONLY on the provided contexts. Ensure accuracy and completeness."
        
        try:
            # Get batch response
            response = self.llm.invoke(batch_prompt)
            batch_time = time.time() - batch_start
            
            # Parse batch response
            answers = self.parse_batch_response(response, len(questions))
            
            print(f"🤖 Batch LLM processing completed in {batch_time:.2f}s")
            
            return answers
            
        except Exception as e:
            print(f"❌ Batch processing error: {e}")
            return await self.fallback_individual_answers(questions, all_contexts)
    
    def parse_batch_response(self, response: str, expected_count: int) -> List[str]:
        """Parse batch response into individual answers with improved parsing"""
        answers = []
        lines = response.split('\n')
        
        current_answer = ""
        for line in lines:
            line = line.strip()
            if line.startswith(('A1:', 'A2:', 'A3:', 'A4:', 'A5:', 'A6:', 'A7:', 'A8:', 'A9:', 'A10:')):
                if current_answer:
                    answers.append(current_answer.strip())
                current_answer = line.split(':', 1)[1].strip() if ':' in line else ""
            elif current_answer and line:
                current_answer += " " + line
        
        # Add the last answer
        if current_answer:
            answers.append(current_answer.strip())
        
        # Ensure we have the right number of answers
        while len(answers) < expected_count:
            answers.append("Not found in this document")
        
        return answers[:expected_count]
    
    async def fallback_individual_answers(self, questions: List[str], contexts: List[str]) -> List[str]:
        """Fallback to individual question processing with document isolation"""
        print("🔄 Using fallback individual processing with document isolation...")
        
        answers = []
        
        for i, (question, context) in enumerate(zip(questions, contexts)):
            start_time = time.time()
            try:
                prompt = f"""You are analyzing a specific document (ID: {self.current_document_id[:12] if self.current_document_id else 'unknown'}). 
Based ONLY on the provided context from this document, give a comprehensive and accurate answer.

Context from current document: {context}
Question: {question}

Provide a detailed, accurate answer that includes:
- Specific details, numbers, percentages, and time periods when available
- Complete conditions, requirements, and limitations mentioned
- Exact policy terms and definitions from the context
- All relevant information that addresses the question
- Well-structured, clear explanations

If the context doesn't contain relevant information, respond with: "Not found in this document."

Comprehensive Answer:"""
                
                response = self.llm.invoke(prompt)
                answer = response.strip()
                
                # Ensure answer acknowledges document isolation
                if len(answer) < 20:
                    answer = f"Not found in this document. The available context does not contain sufficient information about: {question}"
                    
            except Exception as e:
                print(f"Error processing Q{i+1}: {e}")
                answer = "Unable to process this question due to a technical error."
            
            duration = time.time() - start_time
            answers.append(answer)
            print(f"✅ Q{i+1}: {duration:.2f}s - {answer[:80]}...")
        
        return answers
    
    async def process_document_and_answer(self, document_url: str, questions: List[str]) -> List[str]:
        """Main method to process document and answer questions"""
        overall_start = time.time()
        
        try:
            print("🚀 ULTRA-FAST RAG Processing with Local all-MiniLM-L6-v2 Embeddings...")
            
            # Step 1: Generate PDF ID
            pdf_id = self.generate_pdf_id(document_url)
            print(f"🆔 Document ID: {pdf_id[:12]}...")
            
            # Step 2: Check for existing FAISS cache
            print("🔍 Checking for existing FAISS cache...")
            vectorstore = self.load_cached_vectorstore(pdf_id)
            
            if vectorstore:
                print("⚡ Using cached FAISS vectors - skipping text extraction and embedding!")
            else:
                # Step 3: Get PDF file (download if URL)
                pdf_path, is_temp = self.get_pdf_path(document_url)
                print(f"📄 Processing: {os.path.basename(pdf_path)}")
                
                try:
                    # Step 4: Fast text extraction
                    text = self.extract_text_fast(pdf_path)
                    text_length = len(text)
                    print(f"📊 Extracted {text_length} characters")
                    
                    # Step 5: Create FAISS vectors with local embeddings
                    vectorstore, chunks_created = self.create_faiss_vectorstore(text, pdf_id)
                    
                finally:
                    # Clean up temporary file if needed
                    if is_temp and os.path.exists(pdf_path):
                        os.unlink(pdf_path)
                        print("🗑️ Cleaned up temporary file")
            
            # Step 6: Set current document for isolation
            self.set_current_document(pdf_id, vectorstore)
            
            # Step 7: Process questions
            print(f"❓ Processing {len(questions)} questions from this document only")
            
            # Step 8: Batch process all questions with document isolation
            print("⚡ Starting isolated batch question processing...")
            qa_start = time.time()
            
            answers = await self.batch_answer_questions(questions)
            
            qa_time = time.time() - qa_start
            total_time = time.time() - overall_start
            
            print(f"🎯 All questions processed in {qa_time:.2f}s")
            print(f"🏁 Total processing time: {total_time:.2f}s")
            
            return answers
            
        except Exception as e:
            print(f"❌ Error processing document: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error processing document: {str(e)}"
            )

# Global RAG processor instance
rag_processor = None

# Lifespan events
@asynccontextmanager
async def lifespan(app: FastAPI):
    global rag_processor
    
    # Startup
    print("🚀 Starting HackRX API Server...")
    print("✅ Team token loaded successfully")
    
    # Initialize RAG processor
    try:
        print("🔧 Initializing RAG processor...")
        rag_processor = UltraFastRAGProcessor()
        print("✅ RAG processor initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize RAG processor: {e}")
        raise
    
    yield
    
    # Shutdown
    print("🛑 Shutting down HackRX API Server...")

# FastAPI app
app = FastAPI(
    title="HackRX API",
    description="API for document question answering system",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "HackRX API is running", "status": "healthy"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "rag_processor": "connected" if rag_processor else "disconnected",
            "vector_db": "connected",
            "llm": "connected"
        }
    }

@app.post(
    "/api/v1/hackrx/run",
    response_model=RunSubmissionResponse,
    responses={
        200: {"model": RunSubmissionResponse},
        400: {"model": ErrorResponse},
        401: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Run Submissions",
    description="Process documents and answer questions using AI"
)
async def run_submissions(
    request: RunSubmissionRequest,
    token: str = Depends(verify_token)
):
    """
    Process documents and answer questions
    
    - **documents**: URL to the document to be processed
    - **questions**: List of questions to be answered based on the document
    
    Returns a list of answers corresponding to each question.
    """
    global rag_processor
    
    if not rag_processor:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="RAG processor not initialized"
        )
    
    try:
        # Validate input
        if not request.questions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Questions list cannot be empty"
            )
        
        if len(request.questions) > 50:  # Set reasonable limit
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Too many questions. Maximum 50 questions allowed."
            )
        
        # Process document and answer questions
        print(f"📄 Processing document: {request.documents}")
        print(f"❓ Questions count: {len(request.questions)}")
        
        answers = await rag_processor.process_document_and_answer(
            str(request.documents), 
            request.questions
        )
        
        return RunSubmissionResponse(answers=answers)
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in run_submissions: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

# Additional utility endpoints
@app.get("/api/v1/status")
async def api_status(token: str = Depends(verify_token)):
    """Get API status - requires authentication"""
    return {
        "api_version": "v1",
        "status": "operational",
        "endpoints": {
            "run_submissions": "/hackrx/run"
        },
        "rag_processor_status": "ready" if rag_processor else "not_initialized"
    }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"detail": "Endpoint not found", "error_code": "NOT_FOUND"}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return {"detail": "Internal server error", "error_code": "INTERNAL_ERROR"}

# Development server
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )