
from flask import Flask , render_template , redirect, url_for, request,flash ,session
from dotenv import load_dotenv
import os
from bot.bot import bot_bp
from auth.route import auth_bp
from ingest import show_story_list,read_story ,hybrid_search,re_rank,delete_story,pdf_reader
from auth.database import db 


load_dotenv()



app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"]=os.getenv("con_string")

db.init_app(app)

app.register_blueprint(bot_bp)
app.register_blueprint(auth_bp)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
@app.route("/")
def home():
    result = session.pop("result", [])
    s_ques = session.pop("s_ques", None)
    s_name = session.pop("s_name", None)
    #print(result)
    
    
    username = session.get('username')
    role = session.get('role')
    coll_id = session.get('coll_id')
    s_names=show_story_list(coll_id=coll_id)
    return render_template("index.html",list=s_names,result=result,ques=s_ques,name=s_name, username=username,role=role)

@app.route("/add_page")
def add_story_page():
    username=session.get('username')
    pdf_con=session.get("pdf_con")
    if not username:
        return redirect(url_for('auth.login_page'))
    return render_template("add_story.html" , doc=pdf_con )

@app.route("/add_story",methods=["GET","POST"])
def add_story():
    s_name=request.form.get("s_name")
    s_content=request.form.get("s_content")
    
    coll_id=session.get('coll_id')
    message=read_story(story_name=s_name, text=s_content, coll_id=coll_id)
    
    flash(message=message, category="success")
    
    return redirect(url_for("add_story_page"))

@app.route("/read_pdf", methods=["POST"])
def read_pdf():
    file = request.files.get("pdf")
    print(f"file:{file}")
    if "pdf" not in request.files:
        flash("No PDF selected!", "danger")
        return redirect(url_for("add_story_page"))

    

    if not file.filename:
        flash("Please select a PDF!", "warning")
        return redirect(url_for("add_story_page"))

    if not file.filename.lower().endswith(".pdf"):
        flash("Please upload a PDF only!", "danger")
        return redirect(url_for("add_story_page"))
    
    try:
        pdf_bytes = file.read()

        doc = pdf_reader(pdf_bytes)


        return render_template(
            "add_story.html",
            doc=doc
        )

    except Exception as e:
        print("Extraction failed:", e)
        flash("PDF extraction failed!", "danger")
        return redirect(url_for("add_story_page"))


@app.route("/search",methods=["GET","POST"])
def search():
    username=session.get('username')
    if not username:
        return redirect(url_for('auth.login_page'))
    s_name=request.form.get("s_name")
    s_ques=request.form.get("s_ques")
    
    session["s_name"]=s_name
    session["s_ques"]=s_ques
    
    coll_id=session.get('coll_id')
    result = hybrid_search(s_name=s_name,coll_id=coll_id,query=s_ques,n_result=10)
    
    ranked_result = re_rank(result=result,query=s_ques,top_n=5)
    #print(ranked_result)
    documents=[result[0] for result in ranked_result]
    #print(documents)
    session["result"]=documents
    return redirect( url_for('home'))
    
    
@app.route("/delete")
def delete():
    s_name=request.args.get("s_name")
    coll_id=session.get('coll_id')
    a=delete_story(coll_id=coll_id,s_name=s_name)
    if int(a)==1:
        flash(message=f"{s_name} is deleted...",category="danger")
    else:
        flash(message=f"{s_name} is not found !!",category="damger")
    
    return redirect(url_for('home'))

    


        
if __name__=="__main__":
    
    with app.app_context():
        db.create_all()
    app.run(debug=True)
    
    