from flask import Blueprint,render_template,session,redirect,url_for,request , flash
from auth.database import User , db,add_user


auth_bp = Blueprint( 'auth' , __name__ , url_prefix='/auth', template_folder='templates')

@auth_bp.route("/")
def login_page():
    return render_template("login.html")

@auth_bp.route("/reg_page")
def register_page():
    role =  session.get("role")
    return render_template("register.html",role=role)




@auth_bp.route("/log",methods=["GET","POST"])
def login():
    
    email=request.form.get("email").lower().strip()
    password=request.form.get("password")
    
    user=User.query.filter_by(email=email).first()
    
    if user and user.check_password(password):
        
        session['username']=user.username
        session['coll_id']=user.coll_id
        session['role']=user.role
        return redirect(url_for('home'))
    
    flash(message=f"password or email is incorrect!!!",category='danger')
    
    return redirect(url_for('auth.login_page'))





@auth_bp.route("/reg",methods=["GET","POST"])
def register():
    
    username=request.form.get("username")
    # Check duplicate username
    existing_username = User.query.filter_by(username=username).first()

    if existing_username:
        flash("Username already exists! Please choose another.", "error")
        return redirect(url_for("register"))
    
    full_name=request.form.get("full_name")
    
    email=request.form.get("email").lower().strip()
    existing_email = User.query.filter_by(email=email).first()

    if existing_email:
        flash("Email already registered! Please use another email.", "error")
        return redirect(url_for("register"))
    
    password=request.form.get("password")
    coll_id=f"{username}_col"
    #role=request.form.get("role")
    user={
        "username":username,
        "full_name":full_name,
        "email":email,
        "password":password,
        "coll_id":coll_id
    }
    
    message=add_user(user)
    flash(message=message,category='success')
    
    return redirect(url_for('auth.login_page'))


@auth_bp.route("/logout")
def logout():
    session.pop('username')
    session.pop('role')
    session.pop('coll_id')
    chat=session.get('chat_history')
    if chat :
        session.pop('chat_history')
    
    return redirect(url_for('home'))
    


@auth_bp.route("/forget_pass")
def forgot_password():
    return redirect(url_for('auth.login_page'))