from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "secret123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
db = SQLAlchemy(app)

# ------------------ MODELS ------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(200))
    status = db.Column(db.String(10), default='Active')  # Active or Inactive
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

# ------------------ ROUTES ------------------
@app.route('/')
def home():
    if 'user' in session:
        user = User.query.filter_by(username=session['user']).first()
        todos = Todo.query.filter_by(user_id=user.id).all()
        return render_template('dashboard.html', todos=todos)
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username'], password=request.form['password']).first()
        if user:
            session['user'] = user.username
            return redirect(url_for('home'))
        else:
            return render_template('login.html', error='Invalid credentials!')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))


# ------------------ TODO OPERATIONS ------------------

@app.route('/add', methods=['POST'])
def add_todo():
    if 'user' in session:
        user = User.query.filter_by(username=session['user']).first()
        task_text = request.form['task']
        new_task = Todo(task=task_text, user_id=user.id)
        db.session.add(new_task)
        db.session.commit()
    return redirect(url_for('home'))


@app.route('/delete/<int:id>')
def delete_todo(id):
    todo = Todo.query.get(id)
    db.session.delete(todo)
    db.session.commit()
    return redirect(url_for('home'))


@app.route('/edit/<int:id>', methods=['POST'])
def edit_todo(id):
    todo = Todo.query.get(id)
    todo.task = request.form['task']
    db.session.commit()
    return redirect(url_for('home'))


@app.route('/toggle/<int:id>')
def toggle_todo(id):
    todo = Todo.query.get(id)
    todo.status = 'Inactive' if todo.status == 'Active' else 'Active'
    db.session.commit()
    return redirect(url_for('home'))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
