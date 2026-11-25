
import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="./test_chroma")

def create_new_collection(name):

    try:
        client.delete_collection(name)
    except Exception:
        pass

    collection = client.create_collection(name=name)
    return collection


#----------add data in db-------------------

def add_data(collection, info):
    
    embedding = embedding_model.encode(info["chunks"], show_progress_bar=True).tolist()
    collection.add(
        ids=info["ids"], documents=info["chunks"], embeddings=embedding, metadatas=info["metadata"]
    )    
    

    

def chunking(text):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=200,  # Max characters per chunk
        chunk_overlap=20,  # Characters shared between adjacent chunks
        length_function=len,
        is_separator_regex=False,
        separators=[
            "\n\n",  # 1. Paragraphs
            "\n",  # 2. Lines
            ". ",  # 3. Sentences
            " ",  # 4. Words
            "",  # 5. Individual characters (fallback)
        ],
    )

    # Returns a list of strings
    chunks = splitter.split_text(text)
    return chunks


def prep_info(chunks):
    
    all_ids = []
    all_chunks = []
    all_metadata = []

    for i, chunk in enumerate(chunks):
        all_chunks.append(chunk)
        all_ids.append(f"chunk {i}")
        all_metadata.append({"source": "story", "chunk": i})

    info = {"ids": all_ids, "chunks": all_chunks, "metadata": all_metadata}
    return info

#---------read story and save in db-------
def read_story(story_name,text):
    #--split text--
    chunks=chunking(text)
    
    #--prep info to store in db----
    info = prep_info(chunks)
    
    #--create new collection to store story--
    collection = create_new_collection(story_name)
    
    #--store data in collection---
    add_data(collection=collection,info=info)
    
    return f"{story_name} saved successfully"

#----shoe list of story--------
def show_story_list():
    list = client.list_collections()
    s_names=[]
    for story in list:
        s_names.append(story.name)
    
    return s_names