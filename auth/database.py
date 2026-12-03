
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone

db = SQLAlchemy()

#-------------user model-----------------------
class User(db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(100), nullable=False)

    username = db.Column(db.String(50), unique=True, nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password_hash = db.Column(db.String(256), nullable=False)
    
    coll_id = db.Column(db.String(50), nullable=False)
    
    role = db.Column(db.String(50), default="USER")

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    is_active = db.Column(db.Boolean, default=True, nullable=False)

    # Set password securely
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    # Verify password
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username}>"
    
    
    

def add_user(info):
    
    
    user = User(
        full_name=info['full_name'],
        username=info['username'],
        email=info['email'],
        coll_id=info['coll_id']
    )
    user.set_password(password=info["password"])
    
    
    db.session.add(user)
    db.session.commit()
    
    return f"{info['full_name']} saved successfully...."



    
