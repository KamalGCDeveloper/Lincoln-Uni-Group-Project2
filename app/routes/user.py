from app import app
from app.database.database_query_competition import get_competition_by_competition_id, update_competition_style
from app.database.database_query_notification import get_competition_id_by_ban_id
from app.database.database_query_user import get_ban_type, get_scrutineer_ids, get_site_admin_ids, get_user_ban_record, submit_appeal
from app.routes.notification import send_notification
from flask import render_template, redirect, url_for, request, session, flash
import os
from werkzeug.utils import secure_filename
from app.database.db import get_db_connection
from password_hash_generator import generate_hash, password_is_valid, verify_password
import re

@app.route('/user', methods=['GET', 'POST'])
def user_dashboard():

    return render_template('user_dashboard.html')

@app.route('/vote/<int:competitor_id>/<int:event_id>', methods=['POST'])
def vote(competitor_id, event_id):
    user_id = session.get('user_id')  

    # Prevent users from voting multiple times in the same event
    check_vote_query = '''
        SELECT COUNT(*) AS vote_count
        FROM Votes
        WHERE UserID = %s AND CompetitorID = %s AND EventID = %s
    '''

    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(check_vote_query, (user_id, competitor_id, event_id))
    result = cursor.fetchone()

    if result['vote_count'] == 0:
        # Insert a new vote if the user hasn't voted yet
        vote_query = '''
            INSERT INTO Votes (UserID, CompetitorID, EventID, IPAddress)
            VALUES (%s, %s, %s, %s)
        '''
        cursor.execute(vote_query, (user_id, competitor_id, event_id, request.remote_addr))
        conn.commit()

        flash('Your vote has been cast successfully!', 'success')
    else:
        flash('You have already voted in this event.', 'danger')

    cursor.close()
    conn.close()

    return redirect(url_for('event_detail', event_id=event_id))

@app.route('/user_bans',methods=['GET'])
def user_bans():
    user_id = session.get('user_id')

    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # fetch competition bans
    bans = get_user_ban_record(user_id)

    # Query to check if user has already appealed these bans
    appeal_sql = "SELECT BanID FROM BanAppeals WHERE BanID = %s AND Status = 'Pending'"
    for ban in bans:
        cursor.execute(appeal_sql, (ban['BanID'],))
        ban['hasAppealed'] = cursor.fetchone() is not None

    return render_template('user_bans.html', bans=bans)

@app.route('/nav_user_bans',methods=['GET'])
def nav_user_bans():
    user_id = session.get('user_id')

    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # fetch competition bans
    bans = get_user_ban_record(user_id)

    # Query to check if user has already appealed these bans
    appeal_sql = "SELECT BanID FROM BanAppeals WHERE BanID = %s AND Status = 'Pending'"
    for ban in bans:
        cursor.execute(appeal_sql, (ban['BanID'],))
        ban['hasAppealed'] = cursor.fetchone() is not None

    return render_template('nav_user_bans.html', bans=bans)

@app.route('/submit_ban_appeal', methods=['POST'])
def submit_ban_appeal():
    ban_id = request.form['ban_id']
    appeal_reason = request.form['appeal_reason']
    next_page = request.form.get('next', 'user_bans')  # Default to 'user_bans' if not provided

    # Fetch ban type to determine if it's a competition or site-wide ban
    ban_type = get_ban_type(ban_id)

    # Call the submit_ban_appeal function
    result = submit_appeal(ban_id, appeal_reason)
    
    # Flash a message based on the result
    if result['status'] == 'success':
        flash(result['message'], 'success')

        if ban_type['BanType'] == 'Competition':
            # Send notification to the scrutineer
            scrutineer_ids = get_scrutineer_ids(ban_id)

            if scrutineer_ids:
                competition_id = get_competition_id_by_ban_id(ban_id)['CompetitionID']
                competition = get_competition_by_competition_id(competition_id)
                notification_content = f"A new competition-wide ban appeal has been submitted for Competition {competition['Title']}."
                for scrutineer_id in scrutineer_ids:
                    send_notification(scrutineer_id, notification_content)
            else:
                flash('No scrutineers found for this competition.', 'error')
        elif ban_type['BanType'] == 'Site':
            # Send notification to site admins
            site_admin_ids = get_site_admin_ids()
            if site_admin_ids:
                notification_content = f"A new site-wide ban appeal has been submitted."
                for admin_id in site_admin_ids:
                    send_notification(admin_id, notification_content)
            else:
                flash('No site admin found.', 'error')
    else:
        flash(result['message'], 'error')  

    return redirect(url_for(next_page))

@app.route('/competition/<int:competition_id>/customize', methods=['GET', 'POST'])
def comp_style_customize(competition_id):
    competition = get_competition_by_competition_id(competition_id)

    if request.method == 'POST':
        # Handle the form submission, update the competition styles in the database
        color = request.form['color']
        font = request.form['font']

        # Get the current background image
        background_image_name = competition['BackgroundImage']
        delete_theme_image = 'delete_theme_image' in request.form

        if delete_theme_image:
            if background_image_name:
                file_path = os.path.join(app.config['UPLOAD_THEME_FOLDER'], background_image_name)
                if os.path.exists(file_path):
                    os.remove(file_path)
                background_image_name = None # Set to None if deleted
        
        # Check for new image upload
        user_upload_theme_image = request.files.get('background_image')
        if user_upload_theme_image:
            # Save the new image
            filename = secure_filename(user_upload_theme_image.filename)
            file_path = os.path.join(app.config['UPLOAD_THEME_FOLDER'], filename)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            user_upload_theme_image.save(file_path)

            # Delete the previous theme image if it exists and is not marked for deletion and not the default image choices
            if background_image_name and not delete_theme_image and background_image_name not in [
                "theme1_background.jpg", 
                "theme2_background.jpg", 
                "theme3_background.jpg", 
                "theme4_background.jpg"
            ]:
                old_theme_image_path = os.path.join(app.config['UPLOAD_THEME_FOLDER'], background_image_name)
                if os.path.exists(old_theme_image_path):
                    os.remove(old_theme_image_path)

            # Update with the new filename
            background_image_name = filename

        update_competition_style(color, font, background_image_name, competition_id)
        flash('Competition style updated successfully!', 'success')
        updated_competition = get_competition_by_competition_id(competition_id)
        return render_template('customize_competition_style.html', competition=updated_competition)
    
    return render_template('customize_competition_style.html', competition=competition)

@app.route('/comp_style_default/<int:competition_id>', methods=['POST'])
def comp_style_default(competition_id):
    selected_theme = request.form.get('default_theme')

    if selected_theme == '1':
        font = 'Arial'
        color = '#0c6470'
        background_image = 'theme4_background.jpg'
    elif selected_theme == '2':
        font = 'Verdana'
        color = '#b6a50b'
        background_image = 'theme2_background.jpg'
    elif selected_theme == '3':
        font = 'Times New Roman'
        color = '#66b50c'
        background_image = 'theme3_background.jpg'

    # Update the competition settings in the database
    update_competition_style(color, font, background_image, competition_id)
    flash('Selected theme applied successfully!', 'success')
    updated_competition = get_competition_by_competition_id(competition_id)
    return render_template('customize_competition_style.html', competition=updated_competition)
