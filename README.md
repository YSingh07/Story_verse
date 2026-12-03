# StoryVerse – Your Stories, Your Knowledge

StoryVerse is an AI-powered story management and question-answering platform that allows users to store stories and interact with them using Artificial Intelligence.

Instead of simply reading a story, users can ask questions about its characters, events, plot, and context. StoryVerse uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from stored stories and generate context-aware answers using Google Gemini.



# Features

Story Management:-> Add and store your own stories.
AI-Powered Chatbot:-> Ask questions about your selected story.
Hybrid Search:-> Retrieve relevant story passages based on meaning from semantic search and than keyword search using BM25.
Retrieval-Augmented Generation (RAG):-> Generate answers using retrieved story context.
Context-Aware Responses:-> Maintain conversational context for more natural interactions.
User Authentication:-> Login and registration functionality (under development).
Vector Database:-> Store and retrieve story embeddings using ChromaDB.



# Tech Stack

 Python -> Backend programming 
 Flask -> Web framework 
 Jinja2 -> Frontend templating 
 HTML, CSS, JavaScript -> User interface 
 Tailwind CSS -> UI styling 
 ChromaDB -> Vector database 
 Sentence Transformers -> Text embeddings 
 Google Gemini -> AI-generated responses 
 LangChain Text Splitters -> Text chunking 


# How StoryVerse Works

StoryVerse follows a Retrieval-Augmented Generation (RAG) architecture.

# 1. Story Ingestion

Users submit a story with its title and content.

# 2. Text Chunking

The story is divided into smaller chunks using 'RecursiveCharacterTextSplitter'.

This makes it easier to retrieve relevant portions of a large story.

# 3. Embedding Generation

Sentence Transformers converts each text chunk into a numerical vector representation.

Embedding model:

'all-MiniLM-L6-v2'

# 4. Vector Storage

The generated embeddings and corresponding story chunks are stored in ChromaDB.

# 5. Hybrid Search

StoryVerse implements a hybrid retrieval mechanism that
combines two complementary search approaches:

Vector Search: Uses Sentence Transformers and
  ChromaDB to retrieve semantically similar story chunks.
BM25 Search: Uses keyword-based ranking to retrieve
  relevant chunks based on term frequency and inverse
  document frequency.
Reciprocal Rank Fusion (RRF): Combines rankings
  from both retrieval methods into a unified ranking.

# 6. Cross-Encoder Reranking

Retrieved chunks are further refined using a cross-encoder
reranking stage to prioritize the most relevant context
before passing it to the language model.

# 7. Question Processing

When a user asks a question:

- The question is converted into an embedding.
- ChromaDB searches for semantically relevant story chunks and then BM25.
- combine both results using rrf.
- Relevant context is retrieved.
- re-ranking for top matches.

# 8. Answer Generation

The retrieved context, story name, user question, and conversation history are passed to Google Gemini.

Gemini generates an answer grounded in the retrieved story information.

# Architecture

          USER
            |
            v
     Select / Add Story
            |
            v
      Story Ingestion
            |
            v
       Text Chunking
            |
            v
    Sentence Transformers
            |
            v
         ChromaDB
            |
            |
      User Question
            |
            v
    Question Embedding
            |
            v
    Hybrid Retrieval (vector_search and BM25 then reciprocal ranking fusion (rrf))
            |
            v
        Re-ranking
            |
            v
    Relevant Story Chunks
            |
            v
       Gemini LLM
            |
            v
      AI Generated Answer
            |
            v
           USER



 # Project Structure

The following is a suggested structure; adjust it to match the actual repository.


StoryVerse/
│
├── test.py
├── ingest.py
├── requirements.txt
├── .env
├── .gitignore
│
├── auth/
│   ├── __init__.py
│   ├── database.py
│   └── routes.py
│   └── templates
│          └── login.html
|          └── register.html
├── bot/
│   └── bot.py
|   └── flash.py
|   └── templates
|         └── chatbot.html
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── navbar.html
│   ├── footer.html
│   └── add_story.html
│
├── static/
│   ├── css
|       └── result.css
|       └── style.css
│   
│   
│
└── test_chroma/
    └── ChromaDB persistent storage




# Environment Variables


GEMINI_API_KEY=Google Gemini API authentication 
SECRET_KEY=Flask session security

**Important:** Never commit your '.env' file or API keys to GitHub.



# Project Goal

The primary goal of StoryVerse is to explore how Large Language Models, vector databases, semantic search, and Retrieval-Augmented Generation can be combined to create an intelligent knowledge retrieval system.

StoryVerse demonstrates how AI can transform static textual information into an interactive knowledge experience.



# Author

Yashwant Singh

- GitHub: https://github.com/YSingh07
- LinkedIn: https://linkedin.com/in/yashwant-singh-aa047a297/

