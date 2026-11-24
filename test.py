import chromadb
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from flask import Flask , render_template , redirect, url_for, request,flash
from dotenv import load_dotenv
import os

load_dotenv()

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="./test_chroma")

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
@app.route("/")
def home():
    s_names=show_story_list()
    return render_template("index.html",list=s_names)

@app.route("/add_story",methods=["GET","POST"])
def add_story():
    s_name=request.form.get("s_name")
    s_content=request.form.get("s_content")
    
    message=read_story(story_name=s_name, text=s_content)
    
    flash(message=message, category="success")
    
    return redirect(url_for("home"))

@app.route("/ask",methods=["GET","POST"])
def ask():
    s_name=request.form.get("s_name")
    s_ques=request.form.get("s_ques")
    
    try:
        collection=client.get_collection(s_name)
    except(KeyError,NameError):
        flash(message=f"{s_name} not found!!! enter the name that you have added.",category="danger")
        return redirect(url_for("home"))
    
    s_q_embeddings=embedding_model.encode(s_ques,show_progress_bar=True).tolist()
    
    result = collection.query(query_embeddings=s_q_embeddings, n_results=3)
    
    return render_template("result.html",result=result["documents"],ques=s_ques,name=s_name)
    
    
    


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
        chunk_size=150,  # Max characters per chunk
        chunk_overlap=10,  # Characters shared between adjacent chunks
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
        
if __name__=="__main__":
    
    app.run(debug=True)
    
    