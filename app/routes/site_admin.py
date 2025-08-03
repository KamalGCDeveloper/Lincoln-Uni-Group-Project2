from datetime import datetime
from app import app
from app.database import db
from app.database.database_query_site_admin import get_banned_users, revoke_site_ban, uphold_site_ban
from app.routes.notification import send_notification
from flask import render_template, redirect, url_for, request, session, flash, jsonify
import os
from werkzeug.utils import secure_filename
from app.database.db import get_db_connection
from app.database.database_query import get_competition_name_by_id
from password_hash_generator import generate_hash, password_is_valid, verify_password
import re
from app.routes.notification import send_notification

@app.route('/site_admin', methods=['GET', 'POST'])
def site_admin_dashboard():

    return render_template('site_admin_dashboard.html')

# Route for listing pending competition applications
@app.route('/site_admin/competition-applications', methods=['GET'])
def list_competition_applications():
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    current_user_id = session['user_id']

    cursor.execute("SELECT * FROM CompetitionApplications WHERE Status = 'Pending' AND UserID != %s", (current_user_id,))
    pending_apps = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('list_competition_applications.html', applications=pending_apps)

# Route for creating competition applications
@app.route('/create-competition', methods=['GET', 'POST'])
def create_competition():
    if request.method == 'POST':
        # Get the form data
        name = request.form.get('name')
        description = request.form.get('description')
        user_id = session['user_id']  

        # Database connection setup
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Insert into the database
        cursor.execute(
            "INSERT INTO CompetitionApplications (UserID, Name, Description) VALUES (%s, %s, %s)",
            (user_id, name, description)
        )
        conn.commit()
        cursor.close()
        conn.close()

        flash('Your competition application has been submitted for review.', 'success')

        return redirect(url_for('create_competition'))
    
    return render_template('create_competition.html')

# Route for approving/rejecting an application
@app.route('/site_admin/competition-applications/<int:application_id>/review', methods=['POST'])
def review_competition_application(application_id):
    status = request.form.get('status')  # 'Approved' or 'Declined'
    current_user_id = session['user_id']  # Site Admin reviewing the application
    
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch the application details
    cursor.execute("SELECT UserID, Name, Description FROM CompetitionApplications WHERE ApplicationID = %s", (application_id,))
    application = cursor.fetchone()
    
    if application is None:
        flash('Application not found.', 'danger')
        return redirect(url_for('list_competition_applications'))
    
    application_user_id = application['UserID']
    competition_name = application['Name']
    competition_description = application['Description']

    # Prevent self-approval
    if current_user_id == application_user_id:
        flash('You cannot approve or reject your own application.', 'danger')
    else:
        if status == 'Approved':
            # Approve the application and assign the user as Competition Admin
            cursor.execute(
                "UPDATE CompetitionApplications SET Status = %s, ApprovedByUserID = %s WHERE ApplicationID = %s",
                (status, current_user_id, application_id)
            )
            conn.commit()

            # Insert a new competition into the Competitions table
            cursor.execute(
                "INSERT INTO Competitions (Title, Description) VALUES (%s, %s)",
                (competition_name, competition_description)
            )
            competition_id = cursor.lastrowid  # Get the ID of the newly created competition
            conn.commit()

            # Assign user as 'CompetitionAdmin' in UserCompetitionRoles
            cursor.execute(
                "INSERT INTO UserCompetitionRoles (UserID, CompetitionID, Role) VALUES (%s, %s, 'CompetitionAdmin')",
                (application_user_id, competition_id)
            )
            conn.commit()

            # Notify user about approval and competition creation
            flash(f"Competition application has been approved, and a new competition '{competition_name}' has been created.", 'success')
            send_notification(application_user_id, f"Your competition application '{competition_name}' has been approved, and you are now the Competition Admin.")
        
        elif status == 'Declined':
            # Remove the application from the pending list (delete the record)
            cursor.execute("DELETE FROM CompetitionApplications WHERE ApplicationID = %s", (application_id,))
            conn.commit()

            # Notify user about rejection
            flash(f"Competition application has been declined.", 'success')
            send_notification(application_user_id, f"Your competition application '{competition_name}' has been declined.")

    cursor.close()
    conn.close()
    return redirect(url_for('list_competition_applications'))


# Route for listing users
@app.route('/site_admin/users')
def list_users():
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT UserID, Username, SiteRole FROM Users")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('list_users.html', users=users)

# Route for promoting/demoting users
@app.route('/site_admin/users/<int:user_id>/update-role', methods=['POST'])
def update_user_role(user_id):
    new_role = request.form.get('new_role')  # 'SiteAdmin', 'SiteHelper', 'Voter'
    
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("UPDATE Users SET SiteRole = %s WHERE UserID = %s", (new_role, user_id))
    conn.commit()
    cursor.close()
    conn.close()
    flash(f"User role updated to {new_role}.")

    return redirect(url_for('list_users'))

# Route to activate/deactivate user
@app.route('/site_admin/users/toggle_active/<int:user_id>', methods=['POST'])
def toggle_active(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT IsActive FROM Users WHERE UserID = %s", (user_id,))
    user = cursor.fetchone()

    # Toggle IsActive
    new_status = not user['IsActive']
    cursor.execute("UPDATE Users SET IsActive = %s WHERE UserID = %s", (new_status, user_id))

    conn.commit()
    cursor.close()
    conn.close()

    flash('User account updated successfully', 'success')
    # Return a JSON response with the new status
    return jsonify(success=True, is_active=new_status)

# Route for searching users
@app.route('/site_admin/users/search', methods=['GET', 'POST'])
def search_users():
    if request.method == 'POST':
        search_term = request.form.get('search_term')

        # Database connection setup
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Fetch user details based on search term
        cursor.execute("SELECT * FROM Users WHERE Username LIKE %s OR Email LIKE %s",
                           (f"%{search_term}%", f"%{search_term}%"))
        users = cursor.fetchall()

        # Fetch competition roles for each user
        user_competition_roles = {}
        for user in users:
            user_id = user['UserID']
            cursor.execute("""
                SELECT 
                    UserCompetitionRoles.CompetitionID, 
                    UserCompetitionRoles.Role, 
                    Competitions.Title 
                FROM 
                    UserCompetitionRoles
                JOIN 
                    Competitions ON UserCompetitionRoles.CompetitionID = Competitions.CompetitionID
                WHERE 
                    UserCompetitionRoles.UserID = %s
            """, (user_id,))
            roles = cursor.fetchall()
            user_competition_roles[user_id] = roles

        cursor.close()
        conn.close()
        return render_template('user_search.html', users=users, user_competition_roles=user_competition_roles)
    return render_template('user_search.html')

# Route for viewing a user's profile
@app.route('/site_admin/users/<int:user_id>')
def view_user_profile(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Users WHERE UserID = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return render_template('user_profile.html', user=user)


# Fetch users with/without roles in a competition
def get_competition_users(competition_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Get users with assigned roles in this competition
    cursor.execute('''
        SELECT u.UserID, u.Username, u.FirstName, u.LastName, cr.Role
        FROM Users u
        JOIN UserCompetitionRoles cr ON u.UserID = cr.UserID
        WHERE cr.CompetitionID = %s
    ''', (competition_id,))
    users_with_roles = cursor.fetchall()

    # Get users without roles in this competition
    cursor.execute('''
        SELECT u.UserID, u.Username, u.FirstName, u.LastName
        FROM Users u
        LEFT JOIN UserCompetitionRoles cr ON u.UserID = cr.UserID AND cr.CompetitionID = %s
        WHERE cr.UserID IS NULL
    ''', (competition_id,))
    users_without_roles = cursor.fetchall()

    connection.close()
    return users_with_roles, users_without_roles

# Route to display list of competitions
@app.route('/siteadmin_list_competitions')
def siteadmin_list_competitions():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute('SELECT * FROM Competitions')
    competitions = cursor.fetchall()
    connection.close()
    return render_template('siteadmin_competitions_user_role.html', competitions=competitions)

# Route to display details of a specific competition
@app.route('/competition_user_role_details/user_role/<int:competition_id>')
def competition_user_role_details(competition_id):
     connection = get_db_connection()
     cursor = connection.cursor(dictionary=True)

     # Fetch competition details
     # Fetch competition details
     cursor.execute('SELECT * FROM Competitions WHERE CompetitionID = %s', (competition_id,))
     competition = cursor.fetchone()

     # Fetch users who already have assigned roles in the competition
     cursor.execute('''
         SELECT u.UserID, u.Username, u.FirstName, u.LastName, r.Role 
         FROM Users u 
         JOIN UserCompetitionRoles r ON u.UserID = r.UserID
         WHERE r.CompetitionID = %s
     ''', (competition_id,))
     assigned_users = cursor.fetchall()
     # Fetch users who already have assigned roles in the competition
     cursor.execute('''
         SELECT u.UserID, u.Username, u.FirstName, u.LastName, r.Role 
         FROM Users u 
         JOIN UserCompetitionRoles r ON u.UserID = r.UserID
         WHERE r.CompetitionID = %s
     ''', (competition_id,))
     assigned_users = cursor.fetchall()

     # Fetch users who have no role in this competition
     cursor.execute('''
         SELECT u.UserID, u.Username, u.FirstName, u.LastName 
         FROM Users u
         WHERE u.UserID NOT IN (
             SELECT r.UserID FROM UserCompetitionRoles r WHERE r.CompetitionID = %s
         )
     ''', (competition_id,))
     unassigned_users = cursor.fetchall()
     # Fetch users who have no role in this competition
     cursor.execute('''
         SELECT u.UserID, u.Username, u.FirstName, u.LastName 
         FROM Users u
         WHERE u.UserID NOT IN (
             SELECT r.UserID FROM UserCompetitionRoles r WHERE r.CompetitionID = %s
         )
     ''', (competition_id,))
     unassigned_users = cursor.fetchall()

     connection.close()
     return render_template('siteadmin_competitions_user_role_details.html', competition=competition, assigned_users=assigned_users, unassigned_users=unassigned_users)

# Route to update user roles in a competition
@app.route('/competition_user_role/<int:competition_id>', methods=['POST'])
def update_competition_user_role(competition_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    # Handle new role assignments
    selected_user_id = request.form.get('user')  # Selected user to assign a role
    selected_role = request.form.get('role')  # Role to assign

    if selected_user_id and selected_role != 'None':
        cursor.execute('''
            INSERT INTO UserCompetitionRoles (UserID, CompetitionID, Role)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE Role = VALUES(Role)
        ''', (selected_user_id, competition_id, selected_role))
        
        #send the notification for the role changed
        notification_content = f"Congratulation, You have assigned the role of {selected_role} in the competition {get_competition_name_by_id(competition_id)['Title']}."
        send_notification(selected_user_id, notification_content)

    # Handle role removals
    remove_data = request.form.getlist('remove_roles')
    for user_id in remove_data:
        cursor.execute('''
            DELETE FROM UserCompetitionRoles WHERE UserID = %s AND CompetitionID = %s
        ''', (user_id, competition_id))
        notification_content = f" You have been remove from the role of {selected_role} frpm the competition {get_competition_name_by_id(competition_id)['Title']}."
        send_notification(user_id, notification_content)
    connection.commit()
    connection.close()

    flash('Roles updated successfully!')
    return redirect(url_for('competition_user_role_details', competition_id=competition_id))

@app.route('/site_admin/users/update_role/<int:user_id>', methods=['POST'])
def update_user_role_search(user_id):
    new_role = request.form.get('new_role')

    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor()

    # Update the user role in the database
    cursor.execute("""
        UPDATE Users 
        SET SiteRole = %s 
        WHERE UserID = %s
    """, (new_role, user_id))
    conn.commit()

    # Close the connection
    cursor.close()
    conn.close()

    # Flash a message
    flash('User role updated successfully!', 'success')
    
    # Return a JSON response
    return jsonify(success=True, new_role=new_role)

@app.route('/site_admin/banned_user_list', methods=['GET'])
def banned_user_list():
    banned_users = get_banned_users()
    return render_template("site_admin_banned_user_list.html", banned_users=banned_users)

@app.route('/site_admin/review_site_ban_appeal', methods=['POST'])
def review_site_ban_appeal():
    banned_user_id = request.form['banned_user_id']
    action = request.form['action']
    
    if action == "revoke":
        revoke_site_ban(banned_user_id)
        notification_content = f"Your site ban appeal has been revoked."
    elif action == "uphold":
        uphold_site_ban(banned_user_id)
        notification_content = f"Your site ban appeal has been upheld."

    # Send notification to the user
    send_notification(banned_user_id, notification_content)
    flash('User appeal processed successfully!', 'success')
    
    return redirect('/site_admin/banned_user_list')
           
