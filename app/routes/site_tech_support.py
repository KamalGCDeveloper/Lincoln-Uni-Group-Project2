
# updated by watson to make request list functional
from app import app
from flask import render_template, redirect, url_for, request, session, flash
import os
from werkzeug.utils import secure_filename
from app.database.db import get_db_connection
from password_hash_generator import generate_hash, password_is_valid, verify_password
import re


@app.route('/site_tech_support', methods=['GET', 'POST'])
def site_tech_support():

    return render_template('site_tech_support_dashboard.html')

# submit request
@app.route('/support_request', methods=['GET', 'POST'])
def support_request():
    if request.method == 'POST':
        # Get form data
        request_type = request.form['type']
        title = request.form['title']
        description = request.form['description']
        user_id = session.get('user_id') 

        # Validate required fields
        if not request_type or not title or not description:
            flash("All fields are required.", "warning")
            return redirect(url_for('support_request'))

        # Insert the support request into the database
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                INSERT INTO SupportRequests (RequestUserID, Type, Title, Description, Status, CreatedAt)
                VALUES (%s, %s, %s, %s, 'New', NOW())
            """, (user_id, request_type, title, description))
            conn.commit()

            flash("Your support request has been submitted successfully!", "success")
            # Go to request list after submission
            return redirect(url_for('support_list'))  
        except Exception as e:
            print(f"Error inserting support request: {e}")
            flash("An error occurred while submitting your request. Please try again later.", "danger")
            return redirect(url_for('support_request'))
    return render_template('support_request_form.html')

# request list
@app.route('/support_list', methods=['GET', 'POST'])
def support_list():
    user_id = session.get('user_id')
    
    # Ensure the user is logged in
    if not user_id:
        flash("Please log in to view your support requests.", "warning")
        return redirect(url_for('login'))
    
    # Fetch the support requests from the database for the current user
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT RequestID, Type, Title, Status, CreatedAt
            FROM SupportRequests
            WHERE RequestUserID = %s
            ORDER BY CreatedAt DESC
        """, (user_id,))
        support_requests = cursor.fetchall()
        
        # Pass the data to the template
        return render_template('support_request_list.html', support_requests=support_requests)
    except Exception as e:
        print(f"Error retrieving support requests: {e}")
        flash("An error occurred while retrieving your support requests. Please try again later.", "danger")
        return redirect(url_for('support_request'))

# request details and message list
@app.route('/support_details/<int:RequestID>', methods=['GET', 'POST'])
def support_details(RequestID):
    user_id = session.get('user_id')
    
    
    # Ensure the user is logged in
    if not user_id:
        flash("Please log in to view your support request details.", "warning")
        return redirect(url_for('login'))

    # Fetch support request details
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Fetch request details
        cursor.execute("""
            SELECT r.RequestID, r.Type, r.Title, r.Description, r.Status, r.CreatedAt,
                   u.FirstName, u.LastName
            FROM SupportRequests r
            LEFT JOIN Users u ON r.RequestUserID = u.UserID
            WHERE r.RequestID = %s AND r.RequestUserID = %s
        """, (RequestID, user_id))
        request_details = cursor.fetchone()

        # If the request does not exist or does not belong to the user
        if not request_details:
            flash("You are not authorized to view this support request.", "warning")
            return redirect(url_for('support_list'))
        
        # Handle message form submission
        if request.method == 'POST':
            content = request.form.get('content')

            if not content:
                flash("Message content cannot be empty.", "warning")
            else:
                # Insert new message
                cursor.execute("""
                    INSERT INTO SupportMessages (RequestID, SenderID, Content, CreatedAt)
                    VALUES (%s, %s, %s, NOW())
                """, (RequestID, user_id, content))
                conn.commit()
                flash("Message sent successfully!", "success")
                return redirect(url_for('support_details', RequestID=RequestID))

        # Fetch message records for this support request
        cursor.execute( """
            SELECT m.Content, m.CreatedAt, u.Username
            FROM SupportMessages m
            JOIN Users u ON m.SenderID = u.UserID
            WHERE m.RequestID = %s
            ORDER BY m.CreatedAt DESC
        """, (RequestID,))
        messages = cursor.fetchall()

        return render_template('support_request_details.html', request_details=request_details, messages=messages)

    except Exception as e:
        print(f"Error retrieving support request details: {e}")
        flash("An error occurred while retrieving the support request details. Please try again later.", "danger")
        return redirect(url_for('support_list'))





@app.route('/support', methods=['GET', 'POST'])
def support():
    return render_template('support_request_dashboard.html')

# Function for issue list
@app.route('/site_tech_support/issues', methods=['GET', 'POST'])
def issue_list():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'GET':
        query = '''
            SELECT RequestID, Title, Status, Users.Username
            FROM SupportRequests
            LEFT JOIN  Users ON SupportRequests.AssignedTo = Users.UserID
        '''
        cursor.execute(query)
        issues = cursor.fetchall()


        return render_template("site_helper_issue_list.html",  issues=issues)

# Function for issue details
@app.route('/site_tech_support/issues/<int:issue_id>', methods=['GET', 'POST'])
def issue_detail(issue_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method in ['GET', 'POST']:
        query = '''
            SELECT SupportRequests.RequestID, 
                   SupportRequests.Title, 
                   SupportRequests.Description, 
                   SupportRequests.Status, 
                   SupportRequests.AssignedTo, 
                   Users.Username, 
                   Users.Email,
                   SupportRequests.CreatedAt
            FROM SupportRequests
            LEFT JOIN Users ON SupportRequests.RequestUserID = Users.UserID
            WHERE SupportRequests.RequestID = %s
        '''
        cursor.execute(query, (issue_id,))
        issue = cursor.fetchone()  # Fetch one issue

        assigned_id = issue['AssignedTo']

        assigned_person_query = '''
            SELECT Users.Username
            FROM Users
            WHERE Users.UserID = %s
        '''
        cursor.execute(assigned_person_query, (assigned_id,))
        assigned_person_name = cursor.fetchone()
        # Use this check before accessing 'Username'
        if assigned_person_name:
            username = assigned_person_name['Username']
        else:
            username = None

        return render_template("site_helper_issue_detail.html", issue=issue, assigned_person_name=username)
    
# Function for assign
@app.route('/site_tech_support/issues/<int:issue_id>/assign', methods=['GET', 'POST'])
def assign_user(issue_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'GET':
        # Fetch only users with SiteRole as 'SiteAdmin' or 'SiteHelper'
        cursor.execute('SELECT UserID, Username, SiteRole FROM Users WHERE SiteRole IN ("SiteAdmin", "SiteHelper")')
        users = cursor.fetchall()

        return render_template("site_helper_assign_issue.html", users=users, issue_id=issue_id)

    if request.method == 'POST':
        assigned_user_id = request.form.get('assigned_user_id')

        # Update the assigned user and set the issue status to "Open"
        cursor.execute('''
            UPDATE SupportRequests 
            SET AssignedTo = %s, Status = 'Open'
            WHERE RequestID = %s
        ''', (assigned_user_id, issue_id))

        conn.commit()

        flash('Issue assigned and marked as Open successfully!', 'success')

        return redirect(url_for('issue_list', issue_id=issue_id))
 
# Function for take and drop    
@app.route('/site_tech_support/issues/<int:issue_id>/action/<action>', methods=['POST'])
def issue_action(issue_id, action):
    conn = get_db_connection()
    cursor = conn.cursor()

    current_user_id = session.get('user_id')

    if action == 'take':
        if current_user_id:
            # Check if the issue is already assigned to someone else (side helper/admin)
            cursor.execute('SELECT AssignedTo FROM SupportRequests WHERE RequestID = %s', (issue_id,))
            assigned_to = cursor.fetchone()[0]

            if assigned_to is not None:
                # Issue is already assigned to another side helper/admin
                flash('This issue is already assigned to another side helper/admin.', 'danger')
            else:
                # Update the AssignedTo field with the current user's ID
                cursor.execute('UPDATE SupportRequests SET AssignedTo = %s, Status = "open" WHERE RequestID = %s', (current_user_id, issue_id))
                conn.commit()
                flash('You have taken the issue successfully!', 'success')
        else:
            flash('You need to be logged in to take an issue.', 'danger')

    elif action == 'drop':
        # Reset the AssignedTo field to NULL and set the Status back to 'New'
        cursor.execute('UPDATE SupportRequests SET AssignedTo = NULL, Status = "New" WHERE RequestID = %s', (issue_id,))
        conn.commit()
        flash('Issue dropped successfully and placed back in the queue!', 'success')

    elif action == 'resolve':
        # Update the issue's status to 'Resolved'
        cursor.execute('UPDATE SupportRequests SET Status = "Resolved" WHERE RequestID = %s', (issue_id,))
        conn.commit()
        flash('Issue resolved successfully!', 'success')

    else:
        flash('Invalid action!', 'danger')

    return redirect(url_for('issue_detail', issue_id=issue_id))

