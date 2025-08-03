from datetime import datetime, timedelta
from app import app
from flask import render_template, redirect, url_for, request, session, flash, jsonify
from app.database.db import get_db_connection
from werkzeug.utils import secure_filename
from app.database.database_query_competition import fetch_event_by_eventid
from app.database.database_query import get_competition_by_userid,get_competition_list,search_competitors,get_user_by_id,get_events_assigned_by_userid,get_competitors_for_assigned_competitions,get_event_by_id,get_events_by_competition,get_future_competitions_by_userid,create_new_competitor,update_competitor
import os
import pytz

@app.route('/comp_admin/<int:competition_id>', methods=['GET', 'POST'])
@app.route('/comp_admin/<int:competition_id>/<int:event_id>', methods=['GET', 'POST'])
def comp_admin_dashboard(competition_id=None, event_id=None):
    in_iframe = request.args.get('in_iframe', 'false') == 'true'
    return render_template('comp_admin_dashboard.html', competition_id=competition_id, event_id=event_id, in_iframe=in_iframe)


@app.route('/event_competitions_list', methods=['GET'])
def event_competitions_list():
    user_id = session.get('user_id')
    # Fetch all competitions from the database
    competitions = get_competition_by_userid(user_id)  
    competition_id = request.args.get('competition_id')
    return render_template('event_competitions_list.html', competitions=competitions)

@app.route('/comp_admin/event_competition_events_list/<int:competition_id>', methods=['GET'])
def event_competition_events_list(competition_id):
    events = get_events_by_competition(competition_id, session['user_id'])
    return render_template('competition_events.html', events = events, competition_id = competition_id)

@app.route('/comp_admin/event_competition_events_list_iframe/<int:competition_id>', methods=['GET'])
def event_competition_events_list_iframe(competition_id):
    events = get_events_by_competition(competition_id, session['user_id'])
    in_iframe = request.args.get('in_iframe', 'false') == 'true'
    return render_template('competition_events_iframe.html', events = events, competition_id = competition_id, in_iframe=in_iframe)

@app.route('/event_details/<int:event_id>', methods=['GET', 'POST'])
def event_details(event_id):
    in_iframe = request.args.get('in_iframe', 'false') == 'true'
    if request.method == 'POST':
        # Handle publish or delete action
        action = request.form.get('action')
        competition_id=request.form['competition_id']
        
        connection = get_db_connection()
        cursor = connection.cursor()
        
        if action == 'publish':
            event = fetch_event_by_eventid(event_id)
            today_date = datetime.now().date()
            query = ''
            data = ''
            if event['EndDate'] <= today_date:
                flash('Event end date is in the past, Please edit the date to publish.', 'danger')
            else:
                query = "UPDATE Events SET StartDate = %s, IsPublic = 1 WHERE EventID = %s"
                data = (today_date, event_id,)
                cursor.execute(query, data)
                flash('Event has been published successfully.', 'success')
        elif action == 'delete':
            query = "DELETE FROM Events WHERE EventID = %s"
            cursor.execute(query, (event_id,))
            flash('Event has been deleted successfully.', 'success')
        elif action == 'edit_event':
             return redirect(url_for('add_edit_events', competition_id=competition_id, event_id=event_id))
        elif action == 'manage_user_role':
             return redirect(url_for('competition_user_role_details', competition_id=competition_id))
        elif action == 'add_competitor':
            return redirect(url_for('create_competitors', competition_id=competition_id, event_id=event_id))
        
        connection.commit()
        cursor.close()
        connection.close()
        return redirect(url_for('event_competition_events_list_iframe', competition_id = competition_id, in_iframe=in_iframe))
    
    # Fetch event details from the database
    event = get_event_by_id(event_id)  # Assumed function that retrieves event details
    return render_template('event_details.html', event=event, in_iframe=in_iframe)

    
@app.route('/add_edit_events/<int:competition_id>', defaults={'event_id': None}, methods=['GET', 'POST'])
@app.route('/add_edit_events/<int:competition_id>/<int:event_id>', methods=['GET', 'POST'])
def add_edit_events(competition_id, event_id):
    
    if request.method == 'GET':  # If GET method, display the create/edit form
        nz_timezone = pytz.timezone("Pacific/Auckland")
        current_date_nz = datetime.now(nz_timezone).date() + timedelta(days=1)
        next_date = current_date_nz + timedelta(days=1)
        if event_id:  # If event_id is provided, fetch event details for editing
            event = get_event_by_id(event_id)  # Assume you have a function to fetch event data
            return render_template('create_event.html', competition_id=competition_id, event=event, current_date = current_date_nz, next_date = next_date)
        else:
            return render_template('create_event.html', competition_id=competition_id, current_date = current_date_nz, next_date = next_date)

    else:  # If POST method, process the form submission
        event_name = request.form['event_name']
        event_categories = request.form['event_categories']
        event_location = request.form['event_location']
        event_description = request.form['event_description']
        event_start_date = request.form['event_start_date']
        event_end_date = request.form['event_end_date']
        
        connection = get_db_connection()
        cursor = connection.cursor()

        if event_id:  # If editing an existing event
            # Check if the event name already exists
            check_query = "SELECT COUNT(*) FROM Events WHERE EventName = %s AND EventID != %s"
            cursor.execute(check_query, (event_name, event_id))
        else:  # If adding a new event
            # Check if the event name already exists
            check_query = "SELECT COUNT(*) FROM Events WHERE EventName = %s"
            cursor.execute(check_query, (event_name,))

        event_count = cursor.fetchone()[0]

        if event_count > 0:  # If an event with that name already exists
            flash('An event with this name already exists. Please choose a different name.', 'danger')
            connection.close()
            return redirect(url_for('add_edit_events', competition_id=competition_id, event_id=event_id))

        # If no duplicates found, proceed with insert or update
        if event_id:  # Updating an existing event
            query = """
                UPDATE Events
                SET EventName = %s, Categories = %s, Location = %s, Description = %s, StartDate = %s, EndDate = %s
                WHERE EventID = %s
            """
            cursor.execute(query, (event_name, event_categories, event_location, event_description, event_start_date, event_end_date, event_id))
            flash('Event edited successfully', 'success')
        else:  # Adding a new event
            query = """
                INSERT INTO Events (CompetitionID, EventName, Categories, Location, Description, StartDate, EndDate)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (competition_id, event_name, event_categories, event_location, event_description, event_start_date, event_end_date))
            flash('Event created successfully', 'success')

        connection.commit()
        connection.close()

        # Redirect to the appropriate page after success
        return redirect(url_for('add_edit_events', competition_id=competition_id, event_id=event_id))

    
@app.route('/edit_events/', methods=['POST'])
def edit_events():
    event_id = request.form['competition_id']
    
    if request.form.get('action') == 'public_competition':
        connection = get_db_connection()
        cursor = connection.cursor()
        sql = '''
        UPDATE Events
        SET IsPublic=%s WHERE EventID=%s
        '''
        cursor.execute(sql, (1, event_id))  # Make the competition public
        connection.commit()
        connection.close()
        flash('Competition is made public.', 'success')
    else:    
        description = request.form['competition_description']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        
        connection = get_db_connection()
        cursor = connection.cursor()
        sql = '''
            UPDATE Events
            SET Description=%s, StartDate=%s, EndDate=%s
            WHERE EventID=%s
        '''
        cursor.execute(sql, (description, start_date, end_date, event_id))
        connection.commit()
        cursor.close()
        connection.close()
        flash('Competition Admin updated competition successfully', 'success')
    
    return redirect(url_for('edit_events', event_id = event_id))

# Helper function to determine if the uploaded file is allowed (based on file extension)
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
   
#Create and update Competitors
@app.route('/createcompetitors/<int:competition_id>', methods=['GET', 'POST'])
@app.route('/createcompetitors/<int:competition_id>/<int:event_id>', methods=['GET', 'POST'])
def create_competitors(competition_id, event_id = None):
    if(not competition_id):
        competition_id = request.args.get('competition_id', None)
    if(not event_id):
        event_id = request.args.get('event_id', None)
    competitor_id = request.args.get('competitor_id', None)
    user_id = session.get('user_id')
    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        
        # Handle file upload
        if 'competitors_image' in request.files:
            competitors_image = request.files['competitors_image']
            if competitors_image and allowed_file(competitors_image.filename):
                filename = secure_filename(competitors_image.filename)
                competitors_image.save(os.path.join(app.config['UPLOAD_COMP_FOLDER'], filename))
            else:
                filename = None

        # If editing an existing competitor
        if competitor_id:
            # Update competitor in the database
            update_competitor(competitor_id, name, description, filename)
            flash('Competitor updated successfully!', 'success')
        else:
            # Create new competitor, ensuring competition_id and event_id are passed
            competition_id = request.form.get('competition_id', competition_id)
            event_id = request.form.get('event_id', event_id)

            if not competition_id or not event_id:
                flash('Please select a competition and event.', 'danger')
                return redirect(url_for('create_competitors'))

            # Insert new competitor into the database
            create_new_competitor(competition_id, event_id, name, description, filename)
            flash('Competitor created successfully!', 'success')

        # Redirect after submission
        return redirect(url_for('create_competitors', competition_id=competition_id, event_id=event_id))

    else:
        competitor = None
        if competitor_id:
            competitor = get_competitors_for_assigned_competitions(competitor_id)

        # Fetch competitions and events for the dropdown
        competitions = get_future_competitions_by_userid(user_id)
        events = get_events_by_competition(competition_id, session['user_id']) if competition_id else []

        return render_template('create_competitors.html', 
                               competitions=competitions, 
                               events=events, 
                               competition_id=competition_id, 
                               event_id=event_id, 
                               competitor=competitor)


#View voters profile, delete, search, and update status
@app.route('/voters_profile', methods=['GET', 'POST'])
@app.route('/voters_profile/<int:user_id>', methods=['GET', 'POST'])
def voters_profile(user_id = None):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    action = request.form.get('action')
    
    
    if user_id is None and action == 'search':
        search_query = request.form.get('search_query', '')
        search_query = f"%{search_query}%"
        cursor.execute("SELECT * FROM Users WHERE (Username LIKE %s OR FirstName LIKE %s OR LastName LIKE %s OR Email LIKE %s) AND SiteRole = %s AND UserID != %s",
               (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%","voter", session.get('user_id'),))

        users = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return render_template('view_voters_profile.html', users=users)
    elif user_id is None and request.method == 'GET': #Display the voters list
        
        query = 'SELECT * FROM Users where SiteRole = %s'
        params = ('Voter',)        
        cursor.execute(query, params)
        users = cursor.fetchall()
        cursor.close()
        connection.close()
        
        return render_template('view_voters_profile.html', users=users)
    elif action == 'delete': # do delete action
        username = request.form['username']
        cursor.execute("Delete FROM Users where Username = %s", (username,))
        connection.commit()
        
        query = 'SELECT * FROM Users where SiteRole = %s'
        params = ('Voter',)        
        cursor.execute(query, params)
        Users = cursor.fetchall()
        
        cursor.close()
        connection.close()
        flash('Admin deleted the user successfully', 'success')
        return render_template('view_voters_profile.html', users = users)
    
    elif action == 'update': # do update action
        username = request.form['username']
        status = request.form['status']
        cursor.execute("UPDATE Users SET IsActive = %s WHERE Username = %s", (0 if status == 'inactive' else 1, username))
        connection.commit()
        
        query = 'SELECT * FROM Users where SiteRole = %s'
        params = ('Voter',)        
        cursor.execute(query, params)
        users = cursor.fetchall()
        
        cursor.close()
        connection.close()
        flash('Admin updated user status successfully', 'success')
        return render_template('view_voters_profile.html', users = users)
    
    elif user_id:
        cursor.execute("SELECT * FROM Users where UserID = %s", (user_id,))
        user = cursor.fetchone()
        cursor.close()
        connection.close()
        return render_template('view_voters_profile_details.html', user = user)
    
@app.route('/list_competitors', methods=['GET', 'POST'])
@app.route('/list_competitors/competition/<int:competition_id>', methods=['GET', 'POST'])
@app.route('/list_competitors/<int:competitor_id>', methods=['GET', 'POST'])
def list_competitors(competition_id=None, competitor_id=None):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    action = request.form.get('action')
    user_id = session.get('user_id')
    
    if  action == 'search':
        search_query = request.form.get('search_query')
        competitors = search_competitors(competition_id, search_query) #get_searched_future_competitors(search_query)
        
        return render_template('manage_competitors_list.html', competitors=competitors, search_query = search_query, competition_id=competition_id)
    elif request.method == 'POST' and competitor_id:
        # Check if update or delete action
        if  action == 'update':
            # Update competitor
            competition_id = request.form['competition_id']
            event_id =  request.form['event_id']
            competitor_name = request.form['name']
            competitor_description = request.form['description']
            competitor_image = request.files['competitors_image']
            # Update image if a new one is uploaded
            
            if competitor_image:
                image_filename = secure_filename(competitor_image.filename)
                competitor_image.save(os.path.join(app.config['UPLOAD_COMP_FOLDER'], image_filename))            
            else:
                image_filename = request.form['existing_image']
            query = '''
                UPDATE Competitors 
                SET CompetitorName = %s, Description = %s, CompetitorImage = %s 
                WHERE CompetitorID = %s
                '''
            cursor.execute(query, (competitor_name, competitor_description, image_filename, competitor_id))
            connection.commit()
            cursor.close()
            connection.close()
        elif action == 'delete':
            # Delete competitor
            query = 'DELETE FROM competitors WHERE CompetitorID = %s'
            cursor.execute(query, (competitor_id,))
            connection.commit()
            cursor.close()
            connection.close()
        return redirect(url_for('list_competitors'))
    
    elif request.method == 'GET' and competitor_id:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM Competitors WHERE  CompetitorID = %s"
        cursor.execute(query, (competitor_id,))
        competitor = cursor.fetchone()  
        cursor.close()
        connection.close()        
        events = get_events_assigned_by_userid(user_id)     
        return render_template('manage_competitors_details.html', competitor = competitor, events = events)
    elif request.method == 'GET':
        # Display the competitors list
        competitors = get_competitors_for_assigned_competitions(user_id) #get_only_future_competitors() not assigned to current competition        
        return render_template('manage_competitors_list.html', competitors=competitors, competition_id = competition_id)
    
    cursor.close()
    connection.close()
    return redirect(url_for('list_competitors'))


#View admin, scrutineer profile
#todo for specific competition
@app.route('/view_competition_admin_scrutineer', methods=['GET', 'POST'])
def view_competition_admin_scrutineer():
    competition_id = request.form['competition_id']
    event_id = request.form['event_id']
    
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    query = '''
            SELECT 
            u.UserID, 
            u.Username, 
            u.FirstName, 
            u.LastName, 
            u.Email, 
            u.UserImage, 
            ucr.Role,          -- Added comma
            c.Title,           -- Changed from ucr.Title to c.Title and added comma
            e.EventName        -- Added comma
            FROM 
                Users u
            JOIN 
                UserCompetitionRoles ucr ON u.UserID = ucr.UserID
            JOIN 
                Competitions c ON ucr.CompetitionID = c.CompetitionID   -- Added join with Competitions
            JOIN 
                Events e ON c.CompetitionID = e.CompetitionID
            WHERE 
                ucr.CompetitionID = %s 
            AND 
                e.EventID = %s
            AND 
            (ucr.Role = 'CompetitionAdmin' OR ucr.Role = 'CompetitionScrutineer');

        '''

    cursor.execute(query, (competition_id, event_id))
    users = cursor.fetchall()
    cursor.close()
    connection.close()
    return render_template('view_admin_scrutineer.html', users=users, competition_id = competition_id,event_id = event_id )

#update admin and scrutineer account
@app.route('/update_admin_users', methods=['GET', 'POST'])
@app.route('/update_admin_users/<int:user_id>', methods=['GET', 'POST'])
def update_admin_users(user_id = None):
    if request.method == 'POST':
        competition_id = request.form['competition_id']
        event_id = request.form['event_id']
        role = request.form.get('role')
        status = request.form.get('status')
        profile_image = request.files.get('profile_image')
        
        
        # Handle file upload
        profile_image_filename = None
        if profile_image and profile_image.filename:
            profile_image_filename = secure_filename(profile_image.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], profile_image_filename)
            profile_image.save(file_path)

        #Update the user details
        query = '''
            UPDATE UserCompetitionRoles
            SET Role = %s, Status = %s, UpdatedAt = CURRENT_TIMESTAMP
            WHERE CompetitionID = %s AND UserID = %s;
        '''

        cursor.execute(query, (role, status, competition_id, user_id))
        flash('Admin updated user role successfully', 'success')
        #Query to get users list
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Users where UserId = %s", (user_id,))
        users = cursor.fetchone()
        cursor.close()
        connection.close()
        return redirect(url_for('view_admin_scrutineer', users = users))
    else:
        
        user = get_user_by_id(user_id)
        return render_template('view_admin_scrutineer_details.html', user=user)          
