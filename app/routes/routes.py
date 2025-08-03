from app.database.database_query_notification import get_unread_notifications_count
from app.database.database_query_user import get_competitions, get_home_competitions, get_total_competitions_count, group_competitions_with_events
from app.routes.helper_functions import get_ongoing_competitions
from app.routes.notification import get_unread_notification_count
from flask import render_template, redirect, url_for, request, session, flash, jsonify
from app import app
import os
from werkzeug.utils import secure_filename
from app.database.db import get_db_connection 
from password_hash_generator import generate_hash, verify_password, password_is_valid
import re
from datetime import date, datetime
from markupsafe import Markup
from app.database.database_query import get_user_by_id, get_user_by_username, get_user_by_email, get_user_comp_role
from app.database.database_query_competition import fetch_latest_voted_competitors,fetch_event_winners

#This class define basic routes for user login, registration, logout

# Home page route


@app.route('/')
def home():    
    # Fetch all ongoing competitions (without filtering)
    conn = get_db_connection()
    db = conn.cursor(dictionary=True)
    current_date = datetime.now().date()

    # Query to get all ongoing competitions for dropdown
    competitions_query = """
        SELECT DISTINCT comp.CompetitionID, comp.Title
        FROM Competitions comp
        JOIN Events e ON comp.CompetitionID = e.CompetitionID
        WHERE e.EndDate >= %s AND e.isFinalised = FALSE
    """
    db.execute(competitions_query, (current_date,))
    competitions = db.fetchall()  # List of ongoing competitions for dropdown
    db.close()
    conn.close()

    # Fetch all ongoing events without competition filter
    ongoing_event = fetch_latest_voted_competitors()

    # Fetch all past competition winners
    past_events = fetch_event_winners()

    # Select the latest 3 competitors for the initial display
    latest_competitors = past_events[:3]  # Last 3 winners

    # Handle any database-related errors
    error = None
    try:
        pass  # Placeholder for additional processing if needed
    except Exception as e:
        error = str(e)

    # Render the template with fetched data
    return render_template(
        'home.html',
        ongoing_event=ongoing_event,
        past_events=past_events,  # All past events for display
        latest_competitors=latest_competitors,  # Last 3 competitor winners
        error=error
    )


# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    #define different types of routes 
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = get_user_by_username(username)

        #check if the user is active or none
        if user is None:
            flash('Invalid username or password', 'danger')
        else:
            usercompetitionroles = get_user_comp_role(user['UserID'])
            if user['IsActive'] != 1:
                flash('Your account has been deactivated.', 'danger')
            elif verify_password(password, user['PasswordHash']):
                session['user_id'] = user['UserID']
                session['role'] = user['SiteRole']
                session['username'] = user['Username']
                session['user_image'] = user['UserImage']
                session['full_name'] = user['FirstName'] + " " + user['LastName']
                
                #store usercompetitionroles in session                
                # Check if 'CompetitionAdmin' or 'CompetitionScrutineer' role exists
                is_comp_admin = any(role['Role'] == 'CompetitionAdmin' for role in usercompetitionroles)
                is_comp_scrutineer = any(role['Role'] == 'CompetitionScrutineer' for role in usercompetitionroles)

                # Store the results in the session
                session['CompetitionAdmin'] = is_comp_admin
                session['CompetitionScrutineer'] = is_comp_scrutineer
                flash(Markup(f'Welcome back <strong>{user["Username"]}</strong>!'), 'success')
                return redirect(url_for('home'))
            else:
                flash('Invalid username or password', 'danger')
                return render_template('login.html', username=username)
    
    return render_template('login.html')

# Register route
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        email = request.form['email']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        location = request.form['location']
        user_image = request.files.get('user_image')
        user_description = ""
        
        account = get_user_by_username(username)
        
        email_existed = get_user_by_email(email)

        # If account exists show error and validation checks
        if account or email_existed:
            flash('User name/Email already exists!', 'danger')
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            flash('Invalid email address!', 'danger')
        elif not re.match(r'[A-Za-z0-9]+', username):
             flash('Username must contain only characters and numbers!', 'danger')
        elif password != confirm_password:
            flash('Password and confirm password do not match.', 'danger')
        elif not password_is_valid(password):
            flash('Password must contain atleast 8 character with 1 capital letter, 1 small letter and 1 number.', 'danger')
        else:
            hashed_password = generate_hash(password)#generate the hashed code for password
            user_image_filename = None
            if user_image: #if profile image exist
                user_image_filename = secure_filename(user_image.filename)
                file_path = app.config['UPLOAD_FOLDER'] + username + user_image_filename
                os.makedirs(os.path.dirname(file_path), exist_ok=True)        
                user_image.save(file_path)
                #profile_image.save(os.path.join(app.config['UPLOAD_FOLDER'], profile_image_filename))
            else:
                user_image = ""

            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Insert query
            query = '''INSERT INTO Users (Username, PasswordHash, Email, FirstName, LastName, Location, UserImage, UserDescription, SiteRole, IsActive)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)'''

            # Data tuple
            data = (username, hashed_password, email, first_name, last_name, location, user_image, user_description, 'Voter', '1')

            # Execute the query
            cursor.execute(query, data)
            conn.commit()
            conn.close()
            flash('Registration successful, please log in.', 'success')
            return redirect(url_for('login'))
        # If there were errors, render the form again with the provided values
        return render_template('register.html', username=username, email=email)
    
    return render_template('register.html')

# Logout route perform session deletion
@app.route('/logout', methods=['GET', 'POST'])
def logout():
    if request.method == 'GET':
        session.pop('user_id', None)
        session.pop('role', None)
        session.pop('username', None)
        session.pop('full_name', None)
        session.pop('CompetitionAdmin', None)
        session.pop('CompetitionScrutineer', None)
        flash('You have been logged out.', 'success')
    else:
        flash('Invalid request method for logout.', 'danger')
    return redirect(url_for('home'))

