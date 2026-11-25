
from flask import Flask , render_template , redirect, url_for, request,flash ,session
from dotenv import load_dotenv
import os
from bot.bot import bot_bp
from ingest import client,embedding_model,show_story_list,read_story

load_dotenv()



app = Flask(__name__)

app.register_blueprint(bot_bp)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
@app.route("/")
def home():
    result = session.pop("result", [])
    s_ques = session.pop("s_ques", None)
    s_name = session.pop("s_name", None)
    print(result)
    s_names=show_story_list()
    return render_template("index.html",list=s_names,result=result,ques=s_ques,name=s_name)

@app.route("/add_page")
def add_story_page():
    return render_template("add_story.html")

@app.route("/add_story",methods=["GET","POST"])
def add_story():
    s_name=request.form.get("s_name")
    s_content=request.form.get("s_content")
    
    
    message=read_story(story_name=s_name, text=s_content)
    
    flash(message=message, category="success")
    
    return redirect(url_for("add_story_page"))

@app.route("/search",methods=["GET","POST"])
def search():
    s_name=request.form.get("s_name")
    s_ques=request.form.get("s_ques")
    
    session["s_name"]=s_name
    session["s_ques"]=s_ques
    
    try:
        collection=client.get_collection(s_name)
    except(KeyError,NameError):
        flash(message=f"{s_name} not found!!! enter the name that you have added.",category="danger")
        return redirect(url_for("home"))
    
    s_q_embeddings=embedding_model.encode(s_ques,show_progress_bar=True).tolist()
    
    result = collection.query(query_embeddings=s_q_embeddings, n_results=2)
    
    session["result"]=result["documents"][0]
    
    return redirect( url_for('home'))
    
    
    


        
if __name__=="__main__":
    
    app.run(debug=True)
    
    