from flask import url_for , redirect, session
import chromadb
from sentence_transformers import SentenceTransformer,CrossEncoder
from langchain_text_splitters import RecursiveCharacterTextSplitter
from rank_bm25 import BM25Okapi
import re , pymupdf4llm ,os ,tempfile

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
re_ranker_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="./test_chroma")

def get_collection(coll_id):

    collection = client.get_or_create_collection(name=coll_id)
    return collection


#----------add data in db-------------------

def add_data(collection, info):
    
    embedding = embedding_model.encode(info["chunks"], show_progress_bar=True).tolist()
    collection.add(
        ids=info["ids"], documents=info["chunks"], embeddings=embedding, metadatas=info["metadata"]
    )    
    
#-----------delete story------------------------
def delete_story(coll_id,s_name):
    try:
        collection = get_collection(coll_id=coll_id)
        collection.delete(where={
            'story_name':s_name
        })
        return 1
    except Exception:
        return 0
    
    
# reading the pdf contents by making temporary pdf

def pdf_reader(pdf_bytes):

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp:

            temp.write(pdf_bytes)
            temp_path = temp.name

        markdown_text = pymupdf4llm.to_markdown(temp_path)

        if not markdown_text.strip():
            raise ValueError("No readable text found!")

        return markdown_text

    except Exception as e:
        print("PDF READER ERROR:", repr(e))
        raise

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

    
    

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


def prep_info(chunks , s_name):
    
    all_ids = []
    all_chunks = []
    all_metadata = []

    for i, chunk in enumerate(chunks):
        all_chunks.append(chunk)
        all_ids.append(f"{s_name} {i}")
        all_metadata.append({"story_name": s_name, "chunk": i})

    info = {"ids": all_ids, "chunks": all_chunks, "metadata": all_metadata}
    return info

#---------read story and save in db-------
def read_story(story_name,text,coll_id):
    #--split text--
    chunks=chunking(text)
    
    #--prep info to store in db----
    info = prep_info(chunks=chunks,s_name=story_name)
    
    #--create new collection to store story--
    collection = get_collection(coll_id)
    
    #--store data in collection---
    add_data(collection=collection,info=info)
    
    return f"{story_name} saved successfully"

#----shoe list of story--------
def show_story_list(coll_id):
    try:
        # Get ChromaDB collection
        coll = client.get_collection(name=coll_id)

        # Retrieve all stored records
        result = coll.get(include=["metadatas"])

        # Extract metadata
        metadatas = result["metadatas"]

        # Extract unique story names
        s_names = []

        for metadata in metadatas:
            story_name = metadata.get("story_name")

            if story_name and story_name not in s_names:
                s_names.append(story_name)

        return s_names

    except Exception as e:
        print(f"Error fetching stories: {e}")
        return []

#----vector search------------
def vec_search(coll_id,s_name,query,n_results):
    
    try:
        collection=client.get_collection(name=coll_id)
        
    except (KeyError,NameError):
        message="collection not found in vec_search!!"
        return f"{coll_id} {message}"
    
    embedding=embedding_model.encode(query, show_progress_bar=True ).tolist()
    
    result=collection.query(query_embeddings=embedding, where={'story_name':s_name} , n_results=n_results)
    if not result:
        return f"{s_name} not found!!!"
    return result

#--------tokenize------------------
def tokenizer(text):
    return re.findall(r"\b\w+\b",text.lower())


#----------bm25 search-------------
def bm25_search(query,coll_id,s_name,n_result):
    
    try:
            collection=client.get_collection(name=coll_id)
            
    except (KeyError,NameError):
            message="collection not found in vec_search!!"
            return f"{coll_id} {message}"
    
    #------collecting all the chunks from story-----------
    
    data=collection.get(include=["documents","metadatas"],where={'story_name':s_name})
    
    documents=data["documents"]
    ids=data["ids"]
    metadata=data["metadatas"]
    if not documents:
        return[]
    #-----------tokenizing whole story and making bm25 object for tokenized story------------
    
    tokenized_doc=[tokenizer(doc) for doc in documents]
    
    bm25 = BM25Okapi(tokenized_doc)
    
    #----------tokenizing query for keyword search-------------------
    tokenized_query = tokenizer(query)
    scores= bm25.get_scores(tokenized_query)    
    ranked_indexes = sorted(range(len(scores)),key=lambda i : scores[i], reverse=True)
    
    output=[]
    
    for index in ranked_indexes:
        if scores[index]<=0:
            continue
        output.append({
            "ids":ids[index],
            "documents":documents[index],
            "metadatas":metadata[index],
            "bm25_score":scores[index]
        })
        
    return output[:n_result]



#---------resiprocal rank fusion (rrf)----------
def rrf(vector_result , bm25_result, top_result=5 , k=60 ):
    
    fused_results={}
    
    
    # -------- VECTOR SEARCH --------

    vector_ids = vector_result["ids"][0]
    vector_docs = vector_result["documents"][0]
    vector_metadata = vector_result["metadatas"][0]

    for rank, doc_id in enumerate(vector_ids, start=1):

        if doc_id not in fused_results:
            fused_results[doc_id] = {
                "ids": doc_id,
                "documents": vector_docs[rank - 1],
                "metadatas": vector_metadata[rank - 1],
                "rrf_score": 0,
                "vector_rank": None,
                "bm25_rank": None
            }

        # Update score outside the if condition
        fused_results[doc_id]["rrf_score"] += 1 / (k + rank)
        fused_results[doc_id]["vector_rank"] = rank
        
    # -------- BM25 SEARCH --------

    for rank, result in enumerate(bm25_result, start=1):

        doc_id = result["ids"]

        if doc_id not in fused_results:
            fused_results[doc_id] = {
                "ids": doc_id,
                "documents": result["documents"],
                "metadatas": result["metadatas"],
                "rrf_score": 0,
                "vector_rank": None,
                "bm25_rank": None
            }

        # Add BM25 RRF contribution
        fused_results[doc_id]["rrf_score"] += 1 / (k + rank)

        fused_results[doc_id]["bm25_rank"] = rank

        
    ranked_result=sorted(fused_results.values(), key= lambda x: x["rrf_score"], reverse=True)
    
    return ranked_result[:top_result]

#------------Hybrid search-------------------
def hybrid_search(query,coll_id,s_name,n_result):
    
    vector_res=vec_search(query=query,coll_id=coll_id,s_name=s_name,n_results=n_result)
    
    bm25_res=bm25_search(query=query,coll_id=coll_id,s_name=s_name,n_result=n_result)
    
    rrf_res=rrf(vector_result=vector_res,bm25_result=bm25_res,top_result=n_result)
    #print(rrf_res)
    return rrf_res    
        
    
#---------------------re_ranker----------------
def re_rank(result,query,top_n):
    
    documents=[res["documents"] for res in result]
    #print(documents)
    pairs=[[query,doc] for doc in documents] 
    
    score = re_ranker_model.predict(pairs)
    
    ranked_doc=sorted(zip(documents,score) , key=lambda x : x[1] , reverse=True) 
    
    return ranked_doc[:top_n]        #[(doc1,s1),(doc2,s2),.....]  

