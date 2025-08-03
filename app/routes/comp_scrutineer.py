from datetime import date, datetime
from app import app
from app.database.database_query_comp_scrutineer import check_user_ban, check_user_vote, create_ban_record, fetch_all_events, fetch_event_by_id, fetch_unfinalised_events, fetch_user_by_ip, fetch_valid_votes, fetch_vote_results, fetch_votes, get_all_competitions, get_competition_name, get_event_competitors, get_event_details, get_event_winner, get_pending_competition_ban_appeals, get_user_by_user_id,invalidate_votes_by_ip, mark_event_as_finalized, process_daily_vote_check, update_ban_appeal, validate_competition
from app.database.database_query_competition import get_competition_by_competition_id
from app.database.database_query_site_admin import get_user_site_ban_status
from app.routes.notification import send_notification
from flask import render_template, redirect, url_for, request, session, flash, Response
from app.database.db import get_db_connection
from datetime import datetime
from flask import request, render_template

@app.route('/comp_scrutineer', methods=['GET','POST'])
def comp_scrutineer_competition_confirm():
    # Check if user is logged in
    user_id = session.get('user_id')
    if user_id is None:
        # Redirect to login page if user is not logged in
        return redirect(url_for('login'))
    
    if request.method == 'GET':
        user_id = session.get('user_id')
        # Fetch all competitions the user work as scrutineer for
        competitions = get_all_competitions(user_id)
        return render_template('comp_scrutineer_competition_confirm.html', competitions=competitions)
    else:
        competition_id = request.form.get('competition_id')
        return render_template('comp_scrutineer_dashboard.html', competition_id=competition_id)

@app.route('/comp_scrutineer/<int:competition_id>', methods=['GET', 'POST'])
def comp_scrutineer_dashboard(competition_id=None):
    return render_template('comp_scrutineer_dashboard.html', competition_id=competition_id)

@app.route('/daily_vote_check/<int:competition_id>', methods=['GET', 'POST'])
def daily_vote_check(competition_id=None):
    # Fetch events for the competition
    events = fetch_unfinalised_events(competition_id)

    if request.method == 'POST':
        event_id = request.form.get('event_id')  # Get event_id from the form
        date_str = request.form.get('date')  # Expecting date in 'YYYY-MM-DD' format
        
        if date_str:  # Ensure date_str is not None
            total_votes, selected_event_name, formatted_start_date = process_daily_vote_check(competition_id, event_id, date_str)

            formatted_today = datetime.today().strftime('%Y-%m-%d')

            return render_template('daily_vote_check.html', events=events, total_votes=total_votes, 
                                   competition_id=competition_id, start_date=formatted_start_date, 
                                   today=formatted_today, date=date_str, 
                                   selected_event_name=selected_event_name)    
    
    formatted_today = datetime.today().strftime('%Y-%m-%d')
    return render_template('daily_vote_check.html', events=events, competition_id=competition_id, today=formatted_today)


@app.route('/event_ip_check/<int:competition_id>', methods=['GET', 'POST'])
def event_ip_check(competition_id):
    # Fetch events that are not finalized
    events = fetch_unfinalised_events(competition_id)

    if request.method == 'POST':
        # On POST, retrieve the selected event ID from the form
        event_id = request.form.get('event_id')
        
        # Fetch votes for the selected event
        votes = fetch_votes(competition_id, event_id)

        # Render the same template with votes data
        return render_template('event_ip_check.html', events=events, votes=votes, 
                               event_id=event_id, competition_id=competition_id)

    # On GET, render the event selection form
    return render_template('event_ip_check.html', events=events, competition_id=competition_id)

@app.route('/invalidate_votes', methods=['POST'])
def invalidate_votes():
    # Get the form data from the request
    ip_address = request.form.get('ip_address')
    event_id = request.form.get('event_id')
    competition_id = request.form.get('competition_id')

    events = []
    votes = []

    try:
        # Invalidate votes
        invalidate_votes_by_ip(ip_address, event_id)
        invalidated_votes = fetch_user_by_ip(ip_address, event_id)

        # Fetch the updated votes and events
        votes = fetch_votes(competition_id, event_id)
        user_id = votes[0]['user_id']
        events = fetch_unfinalised_events(competition_id)
        competition = get_competition_by_competition_id(competition_id)

        # Send notifications to all users whose votes were invalidated
        user_ids = set(vote['UserID'] for vote in invalidated_votes)  
        for user_id in user_ids:
            notification_content = f"Your votes for competition {competition['Title']} have been invalidated by competition scrutineer."
            send_notification(user_id, notification_content)

        flash("Votes invalidated successfully!", "success")

    except Exception as e:
        flash(f"Error: {str(e)}", "danger")  

    # Get user_id from the votes if available
    user_id = votes[0]['user_id'] if votes else None

    # Render the same template with votes data
    return render_template('event_ip_check.html', events=events, votes=votes, 
                           event_id=event_id, competition_id=competition_id, user_id=user_id)

       
@app.route('/scrutineer/all_events/<int:competition_id>', methods=['GET', 'POST'])
def all_events(competition_id):
    today = date.today()
    
    if request.method == 'POST':
        event_id = request.form.get('event_id')
        process_event_finalization(event_id, competition_id, today)

    # Fetch all events after processing the POST request
    events = fetch_all_events(competition_id)

    return render_template('comp_scrutineer_events_finalise.html', events=events, today=today)

def finalize_event(event, event_id, vote_results):
    if vote_results:
        total_votes = sum(result['VoteCount'] for result in vote_results)

        if total_votes == 0:
            # No valid votes were cast, set winner as None
            flash(f"Event '{event['EventName']}' has been finalized, but no votes were cast. No winner.", 'warning')
            mark_event_as_finalized(event_id, None)  # No winner
        else:
            highest_vote_count = vote_results[0]['VoteCount']
            winners = [result for result in vote_results if result['VoteCount'] == highest_vote_count]

            if len(winners) == 1:
                winner = winners[0]
                flash(f"Event '{event['EventName']}' has been finalized! The winner is '{winner['CompetitorName']}' with {winner['VoteCount']} votes.", 'success')
                mark_event_as_finalized(event_id, winner['CompetitorID'])
            else:
                winner_names = ', '.join(winner['CompetitorName'] for winner in winners)
                flash(f"Event '{event['EventName']}' has been finalized! The winners are {winner_names} with {highest_vote_count} votes each.", 'success')
                mark_event_as_finalized(event_id, None)  # Multiple winners, no single winner recorded
    else:
        flash("No valid votes were cast for this event.", 'error')

def process_event_finalization(event_id, competition_id, today):
    # Fetch the specific event by event_id
    event = fetch_event_by_id(event_id)

    if event and event['EndDate'] < today and not event['isFinalised']:
        # Fetch competitors and their vote counts for this event
        vote_results = fetch_vote_results(competition_id, event_id)

        finalize_event(event, event_id, vote_results)
    else:
        flash("Event could not be finalized.", 'error')

@app.route('/comp_scrutineer_event_detail/<int:event_id>', methods=['GET'])
def comp_scrutineer_event_detail(event_id):
    # Get user_id from session
    user_id = session.get('user_id')

    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch event details
    event = get_event_details(cursor, event_id)

    # Fetch competition name
    competition = get_competition_name(cursor, event['CompetitionID'])

    # Fetch competitors for this event
    competitors = get_event_competitors(cursor, event_id)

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

    # Check if the user has voted
    has_voted, voted_competitors = check_user_vote(cursor, user_id, event_id)

    # Determine the winner if the event is finalized
    winner = get_event_winner(cursor, event_id) if event['isFinalised'] else None

    # Check if the user is banned for the competition
    user_banned = check_user_ban(cursor, user_id, event['CompetitionID'])

    # Check if the user is banned in site range
    site_ban_record = get_user_site_ban_status(user_id)

    # Get the current date (datetime.date)
    current_date = datetime.now().date()

    # Render the event details and competitors
    return render_template('comp_scrutineer_event_detail.html', 
                           event=event, 
                           competitors=competitors, 
                           user_id=user_id, 
                           has_voted=has_voted, 
                           voted_competitors=voted_competitors, 
                           vote_counts=vote_counts, 
                           winner=winner, 
                           user_banned=user_banned, 
                           current_date=current_date,
                           site_ban_record=site_ban_record)

@app.route('/ban_user/<int:user_id>', methods=['GET', 'POST'])
def ban_user(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch the user's name based on user_id
    user = get_user_by_user_id(cursor, user_id)

    if request.method == 'POST':
        try:
            # Get form data
            banned_user_id = request.form.get('user_id')
            ban_type = request.form.get('ban_type')
            competition_id = request.form.get('competition_id')
            created_by = session['user_id']  # Get the currently logged-in user's ID from the session
            ban_reason = request.form.get('ban_reason')

            # Validate the competition ban
            if ban_type == 'Competition' and competition_id:
                if not validate_competition(cursor, competition_id):
                    flash('Invalid competition ID.', 'danger')
                    return redirect(url_for('ban_user', user_id=user_id))

            # Create a new ban record
            create_ban_record(cursor, banned_user_id, ban_type, competition_id, created_by, ban_reason)
            conn.commit()
            flash('User has been banned successfully!', 'success')

            # Fetch competition
            competition = get_competition_by_competition_id(competition_id)

            if ban_type == 'Competition':
                send_notification(banned_user_id, f"You have been banned within the Competition {competition['Title']} range by the scrutineer. Click <a href='/user_bans'>here</a> for appeal.")
            else:
                send_notification(banned_user_id, f"You have been banned within site range by the SiteAdmin. You can appeal through the dashboard.")
            
            # Redirect back to the event IP check page with relevant context
            return redirect(url_for('event_ip_check', competition_id=competition_id))

        except Exception as e:
            conn.rollback()  # Rollback in case of error
            flash(f'Error banning user: {str(e)}', 'danger')

        finally:
            cursor.close()
            conn.close()

    # Pass the fetched user name and competition name (if applicable) to the template
    competition_name = None
    if request.args.get('competition_id'):
        competition_id = request.args.get('competition_id')
        competition_name = get_competition_name(cursor, competition_id)

    cursor.close()
    conn.close()

    return render_template('comp_scrutineer_ban_user.html', 
                           user_id=user_id, 
                           username=user['Username'], 
                           competition_name=competition_name, 
                           created_by=session['user_id'], 
                           competition_id=competition_id)

@app.route('/ban_appeal_requests',methods=['GET'])
def ban_appeal_requests():
    appeals = get_pending_competition_ban_appeals()
    return render_template('comp_scrutineer_ban_appeals.html', appeals=appeals)

@app.route('/review_ban_appeal', methods=['POST'])
def review_ban_appeal():
    appeal_id = request.form['appeal_id']
    action = request.form['action']  # Either 'revoke' or 'uphold'
    user_id = session.get('user_id')  # Scrutineer's user ID

    # Call the update_ban_appeal function
    result = update_ban_appeal(action, appeal_id, user_id)

    # Flash a message based on the result
    if result['status'] == 'success':
        flash(result['message'], 'success')
        appeal_request_user_id = result.get('user_id')
        notification_content = f"Your ban appeal has been {'upheld' if action == 'uphold' else 'revoked'}."
        # Send notification to the user
        send_notification(appeal_request_user_id, notification_content)

    else:
        flash(result['message'], 'error')

    return redirect('/ban_appeal_requests')
