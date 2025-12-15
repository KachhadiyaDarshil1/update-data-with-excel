from flask import Flask, request, redirect, url_for, render_template, flash, Blueprint
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
import os

# Initialize the database object outside the factory
db = SQLAlchemy()

class DataModel(db.Model):
    __tablename__ = 'data_table'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    value = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<DataModel {self.name}>'

# Create a Blueprint to organize routes correctly
main = Blueprint('main', __name__)

@main.route('/')
def index():
    # Database is initialized in create_app(), so this works fine now
    data = DataModel.query.all()
    return render_template('index.html', data=data)

@main.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        # Check if the post request has the file part
        if 'file' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
            
        if file and file.filename.endswith('.xlsx'):
            # Use pandas read_excel to get a DataFrame
            df = pd.read_excel(file)
            
            # Iterate over DataFrame rows correctly (fix for the TypeError)
            # convert DataFrame to list of dicts first
            for index, row in df.iterrows():
                # **row.to_dict() unpacks the dictionary correctly into keyword arguments
                new_entry = DataModel(**row.to_dict()) 
                db.session.add(new_entry)
            
            db.session.commit()
            flash('Data inserted successfully!', 'success')
            # Changed 'app.index' to 'main.index' because we are using a Blueprint named 'main'
            return redirect("/") 
        else:
            flash('Invalid file format. Please upload an Excel file.', 'danger')
    return render_template('update.html')

@main.route('/update/', methods=['GET', 'POST'])
def update():
    
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'danger')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
            
        if file and file.filename.endswith('.xlsx'):
            # Use pandas read_excel to get a DataFrame
            df = pd.read_excel(file)
            
            try:
                # Iterate through the DataFrame rows
                for index, row in df.iterrows():
                    # entry = DataModel.query.get_or_404(row['id'])
                    entry_id = row.get('id')

                    # Retrieve the existing object by primary key
                    # Use app.app_context() if running this function outside a request context
                    entry = DataModel.query.get(entry_id)

                    if entry:
                        # Dynamically update attributes based on DataFrame columns
                        entry.name = row.get('name')  # Update 'name' column
                        entry.value = row.get('value') # Update 'value' column
                        
                        # SQLAlchemy tracks these modifications automatically
                        print(f"Updated ID {entry_id}")
                    else:
                        print(f"Skipping ID {entry_id} - not found in database.")

                # Commit all tracked changes to the database in one transaction
                db.session.commit()
                print("All updates committed successfully.")
                flash('Data inserted successfully!', 'success')
                return redirect(url_for('main.index'))
            except Exception as e:
                # Rollback the session and flash the error message
                db.session.rollback()
                flash(f'An error occurred: {str(e)}', 'danger')
    return render_template('update.html')

@main.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    entry = DataModel.query.get_or_404(id)
    db.session.delete(entry)
    db.session.commit()
    # Changed 'app.index' to 'main.index'
    return redirect(url_for('main.index'))

def create_app():
    app = Flask(__name__)
    # Set a secret key for flashing messages
    app.config['SECRET_KEY'] = 'hfvnida83n4f8n23f8n23f8n23f8n23f' 
    # Configure the database URI ONCE when creating the app
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///project.db"
    
    # Initialize the database instance with the app instance
    db.init_app(app) 
    
    # Register the blueprint
    app.register_blueprint(main)
    
    # Create tables if they don't exist within the application context
    with app.app_context():
        db.create_all()

    return app

if __name__ == '__main__':
    # Run the application using the factory
    app = create_app()
    app.run(debug=True)
