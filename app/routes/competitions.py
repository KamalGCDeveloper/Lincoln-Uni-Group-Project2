from datetime import datetime
from app import app
from app.database import db
from app.database.database_query import get_user_by_id
from app.database.database_query_comp_scrutineer import check_user_ban, check_user_site_ban, check_user_vote, fetch_event_by_id, fetch_valid_votes, get_event_competitors, get_event_winner
from app.database.database_query_competition import check_user_role, fetch_assigned_users, fetch_competition_details, fetch_events, fetch_unassigned_users
from app.database.database_query_notification import get_unread_notifications_count
from app.database.database_query_site_admin import get_user_site_ban_status
from app.database.database_query_user import get_competitions, get_total_competitions_count, group_competitions_with_events
from flask import render_template, redirect, url_for, request, session, flash
from app.database.db import get_db_connection

@app.route('/competitions', methods=['GET'])
def competition_dashboard():   
    try:
        user_id = session.get('user_id')  
        role_filter = request.args.get('role', 'CompetitionAdmin')  # Default to 'CompetitionAdmin'
        selected_status = request.args.get('status', '')
        page = request.args.get('page', 1, type=int)  # Get current page, default is 1
        per_page = 8  # Number of competitions per page
        now = datetime.now().date()

        competitions = get_competitions(user_id, role_filter, selected_status, page, per_page)
        total_count = get_total_competitions_count(user_id, role_filter)
        
        # Group events by competition
        competitions_with_events = group_competitions_with_events(competitions)

        user = get_user_by_id(user_id) if user_id else None
        total_pages = (total_count + per_page - 1) // per_page  # Calculate total pages

        # Get unread notifications count
        unread_notifications_count = get_unread_notifications_count(user_id)
        if unread_notifications_count and unread_notifications_count > 0:
            flash(f"You have {unread_notifications_count} unread notification(s).", 'success')
        
        return render_template('competition_dashboard.html', user=user, competitions=competitions_with_events.values(), selected_role=role_filter, page=page, total_pages=total_pages, now=now)
        
    except Exception as e:
        print(f"Error: {str(e)}")  # Log the error
        return render_template('competition_dashboard.html', error="An error occurred while fetching competitions.")


@app.route('/competition/<int:competition_id>', methods=['GET'])
def competition_detail(competition_id):
    user_id = session.get('user_id')  # Get the current user's ID from the session
    role = session.get('role')

    # Check if the user is logged in and has CompetitionAdmin role
    user_can_add_event = False
    if user_id:
        user_can_add_event = check_user_role(user_id, competition_id)

    # Fetch competition details
    competition = fetch_competition_details(competition_id)
    if competition is None:
        flash("Competition not found", "warning")
        return redirect(url_for('home'))  # Redirect if competition doesn't exist

    # Fetch sub-events for this competition
    events = fetch_events(competition_id)

    # Fetch users who already have assigned roles in the competition
    assigned_users = fetch_assigned_users(competition_id)

    # Fetch users who have no role in this competition
    unassigned_users = fetch_unassigned_users(competition_id)

    # Render the competition details and sub-events
    return render_template(
        'competition_detail.html',
        competition=competition,
        events=events,
        user_can_add_event=user_can_add_event,
        assigned_users=assigned_users, 
        unassigned_users=unassigned_users,
        role=role
    )

@app.route('/event/<int:event_id>', methods=['GET'])
def event_detail(event_id):
    # Get user_id from session
    user_id = session.get('user_id')
    
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    event = fetch_event_by_id(event_id)

    # Fetch the competition name using CompetitionID from event details
    competition_query = '''
        SELECT Title, Font, Color, BackgroundImage
        FROM Competitions
        WHERE CompetitionID = %s
    '''
    cursor.execute(competition_query, (event['CompetitionID'],))
    competition = cursor.fetchone()  

    # Fetch competitors for this event
    competitors = get_event_competitors(cursor, event_id)

    # Check if the user has voted and get voted competitors
    has_voted, voted_competitors = check_user_vote(cursor, user_id, event_id)

    # Fetch valid votes for this event
    valid_votes = fetch_valid_votes(event['CompetitionID'], event_id)

    # Count the votes for each competitor
    vote_counts = {}
    for vote in valid_votes:
        competitor_id = vote['competitor_id']
        if competitor_id in vote_counts:
            vote_counts[competitor_id] += 1
        else:
            vote_counts[competitor_id] = 1

    # Determine the winner if the event is finalized
    winner = None
    if event['isFinalised'] and event['WinnerID']:
        winner_query = '''
            SELECT CompetitorName
            FROM Competitors
            WHERE CompetitorID = %s
        '''
        cursor.execute(winner_query, (event['WinnerID'],))
        winner = cursor.fetchone()

    # Check if the user is banned for the competition
    user_banned = check_user_ban(cursor, user_id, event['CompetitionID'])

    # Check if the user is banned in site range
    user_site_banned = check_user_site_ban(user_id)

    # Check if the user is banned in site range
    site_ban_record = get_user_site_ban_status(user_id)
    if site_ban_record is None:
        site_ban_status = False  # Or some other default value
    else:
        site_ban_status = site_ban_record

    # Get the current date (datetime.date)
    current_date = datetime.now().date()
    
    # Render the event details and competitors
    return render_template('event_detail.html', event=event, competitors=competitors, user_id=user_id,
                           has_voted=has_voted, voted_competitors=voted_competitors, vote_counts=vote_counts, 
                           winner=winner, user_banned=user_banned, current_date=current_date,
                           site_ban_record=site_ban_status, user_site_banned=user_site_banned, competition=competition)