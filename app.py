import os
from datetime import date, timedelta
from flask import Flask, render_template, redirect, url_for, request, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'supersecretkey')

# Database configuration: by default use SQLite for easy local run.
# To use MySQL set DATABASE_URL environment variable to e.g.
# mysql+pymysql://user:password@localhost/library_db
database_url = os.environ.get('DATABASE_URL') or 'sqlite:///library.db'
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models (kept here for simplicity)
class Member(db.Model):
    __tablename__ = 'members'
    member_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(15))
    address = db.Column(db.Text)
    join_date = db.Column(db.Date, default=date.today)

class Author(db.Model):
    __tablename__ = 'authors'
    author_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    biography = db.Column(db.Text)

class Book(db.Model):
    __tablename__ = 'books'
    book_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('authors.author_id'), nullable=True)
    isbn = db.Column(db.String(20), unique=True)
    genre = db.Column(db.String(50))
    published_year = db.Column(db.String(4))
    copies_available = db.Column(db.Integer, default=1)
    author = db.relationship('Author', backref=db.backref('books', lazy=True))

class BorrowTransaction(db.Model):
    __tablename__ = 'borrow_transactions'
    transaction_id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('members.member_id'))
    book_id = db.Column(db.Integer, db.ForeignKey('books.book_id'))
    borrow_date = db.Column(db.Date, default=date.today)
    due_date = db.Column(db.Date)
    return_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.Enum('BORROWED','RETURNED','OVERDUE', name='status_enum'), default='BORROWED')
    member = db.relationship('Member', backref=db.backref('transactions', lazy=True))
    book = db.relationship('Book', backref=db.backref('transactions', lazy=True))

class Librarian(db.Model):
    __tablename__ = 'librarians'
    librarian_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

# Routes
@app.before_first_request
def create_tables():
    db.create_all()

@app.route('/')
def home():
    books = Book.query.all()
    return render_template('index.html', books=books)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        if Member.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))
        member = Member(name=name, email=email, password=generate_password_hash(password))
        db.session.add(member)
        db.session.commit()
        flash('Registration successful. Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        member = Member.query.filter_by(email=email).first()
        if member and check_password_hash(member.password, password):
            session['user_id'] = member.member_id
            session['user_name'] = member.name
            flash('Logged in successfully', 'success')
            return redirect(url_for('home'))
        flash('Invalid credentials', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

# Borrow book (simple flow)
@app.route('/borrow/<int:book_id>', methods=['POST'])
def borrow(book_id):
    if 'user_id' not in session:
        flash('You must be logged in to borrow books', 'warning')
        return redirect(url_for('login'))
    book = Book.query.get_or_404(book_id)
    if book.copies_available < 1:
        flash('No copies available', 'danger')
        return redirect(url_for('home'))
    due = date.today() + timedelta(days=14)
    txn = BorrowTransaction(member_id=session['user_id'], book_id=book.book_id, due_date=due, status='BORROWED')
    book.copies_available = book.copies_available - 1
    db.session.add(txn)
    db.session.commit()
    flash('Book borrowed successfully. Due: {}'.format(due), 'success')
    return redirect(url_for('home'))

@app.route('/return/<int:transaction_id>', methods=['POST'])
def return_book(transaction_id):
    txn = BorrowTransaction.query.get_or_404(transaction_id)
    if txn.status != 'BORROWED':
        flash('Transaction is not active', 'warning')
        return redirect(url_for('home'))
    txn.return_date = date.today()
    txn.status = 'RETURNED'
    txn.book.copies_available = txn.book.copies_available + 1
    db.session.commit()
    flash('Book returned. Thank you!', 'success')
    return redirect(url_for('home'))

# Admin routes (very simple auth - for demo only)
@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        admin = Librarian.query.filter_by(email=email).first()
        if admin and check_password_hash(admin.password, password):
            session['admin_id'] = admin.librarian_id
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    books = Book.query.all()
    members = Member.query.all()
    transactions = BorrowTransaction.query.order_by(BorrowTransaction.borrow_date.desc()).all()
    return render_template('admin_dashboard.html', books=books, members=members, transactions=transactions)

@app.route('/admin/book/add', methods=['GET','POST'])
def admin_add_book():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        title = request.form['title']
        author_name = request.form['author']
        isbn = request.form.get('isbn')
        genre = request.form.get('genre')
        year = request.form.get('published_year')
        copies = int(request.form.get('copies_available') or 1)
        author = Author.query.filter_by(name=author_name).first()
        if not author:
            author = Author(name=author_name)
            db.session.add(author)
            db.session.flush()  # get id
        book = Book(title=title, author_id=author.author_id, isbn=isbn, genre=genre, published_year=year, copies_available=copies)
        db.session.add(book)
        db.session.commit()
        flash('Book added', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_book.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
