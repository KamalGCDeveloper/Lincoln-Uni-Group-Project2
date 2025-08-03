from app.database.db import get_db_connection
from flask import redirect, url_for, session, render_template, flash
from datetime import date, datetime

def get_competition_by_competition_id(competition_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM Competitions WHERE CompetitionID = %s"
    cursor.execute(query, (competition_id,))
    competition = cursor.fetchone()

    cursor.close()
    conn.close()

    return competition

def update_competition_style(color, font, background_image, competition_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Update the competition style using a plain SQL update query
    update_query = """
        UPDATE Competitions 
        SET Color = %s, Font = %s, BackgroundImage = %s
        WHERE CompetitionID = %s
    """
    cursor.execute(update_query, (color, font, background_image, competition_id))
    conn.commit()

    cursor.close()
    conn.close()

def check_user_role(user_id, competition_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    user_can_add_event = False

    try:
        cursor.execute("""
            SELECT Role FROM UserCompetitionRoles 
            WHERE UserID = %s AND CompetitionID = %s
        """, (user_id, competition_id))
        result = cursor.fetchone()
        
        if result and result['Role'] == 'CompetitionAdmin':
            user_can_add_event = True
    except Exception as e:
        flash("Error checking user role: " + str(e), "danger")
    finally:
        cursor.close()
        conn.close()

    return user_can_add_event

def fetch_competition_details(competition_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        competition_query = '''
            SELECT CompetitionID, Title, Description, Font, Color, BackgroundImage
            FROM Competitions 
            WHERE CompetitionID = %s
        '''
        cursor.execute(competition_query, (competition_id,))
        return cursor.fetchone()
    except Exception as e:
        flash("Error fetching competition details: " + str(e), "danger")
        return None
    finally:
        cursor.close()
        conn.close()

def fetch_events(competition_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        events_query = '''
            SELECT EventID, CompetitionID, EventName, Description, EventImage, StartDate, EndDate
            FROM Events 
            WHERE CompetitionID = %s
        '''
        cursor.execute(events_query, (competition_id,))
        return cursor.fetchall()
    except Exception as e:
        flash("Error fetching events: " + str(e), "danger")
        return []
    finally:
        cursor.close()
        conn.close()

def fetch_event_by_eventid(event_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        events_query = '''
            SELECT * FROM Events WHERE EventID = %s
        '''
        cursor.execute(events_query, (event_id,))
        return cursor.fetchone()
    except Exception as e:
        flash("Error fetching events: " + str(e), "danger")
        return []
    finally:
        cursor.close()
        conn.close()
        
def fetch_assigned_users(competition_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute('''
            SELECT u.UserID, u.Username, u.FirstName, u.LastName, r.Role 
            FROM Users u 
            JOIN UserCompetitionRoles r ON u.UserID = r.UserID
            WHERE r.CompetitionID = %s
        ''', (competition_id,))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def fetch_latest_voted_competitors(competition_id=None):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    current_date = datetime.now().date()

    # Query to select one competitor per ongoing event
    query_not_voted = """
        SELECT e.EventID, e.EventName, e.Description, e.Categories, e.Location, e.EventImage, 
               e.StartDate, e.EndDate, 
               c.CompetitorID, c.CompetitorName, c.CompetitorImage, 
               c.Description AS CompetitorDescription, 
               comp.Title AS CompetitionTitle
        FROM Events e
        JOIN Competitions comp ON e.CompetitionID = comp.CompetitionID
        JOIN Competitors c ON c.CompetitorID = (
            SELECT c_inner.CompetitorID
            FROM Competitors c_inner
            WHERE c_inner.EventID = e.EventID
            LIMIT 1
        )
        WHERE e.StartDate <= %s
          AND e.EndDate >= %s
          AND e.isFinalised = FALSE
    """

    # Add competition_id filter if specified
    params_not_voted = [current_date, current_date]
    if competition_id:
        query_not_voted += " AND e.CompetitionID = %s"
        params_not_voted.append(competition_id)

    # Removed limit to fetch all ongoing competitors
    query_not_voted += " ORDER BY e.StartDate DESC"

    # Execute the query
    cursor.execute(query_not_voted, params_not_voted)
    results = cursor.fetchall()

    # Close the cursor and connection
    cursor.close()
    conn.close()

    # Process results
    competitors = []
    for result in results:
        competitors.append({
            'EventID': result['EventID'],
            'EventName': result['EventName'],
            'Description': result['Description'],
            'Categories': result['Categories'],
            'Location': result['Location'],
            'EventImage': result['EventImage'],
            'StartDate': result['StartDate'],
            'EndDate': result['EndDate'],
            'CompetitionTitle': result['CompetitionTitle'],
            'Competitor': {
                'CompetitorID': result['CompetitorID'],
                'CompetitorName': result['CompetitorName'],
                'CompetitorImage': result['CompetitorImage'],
                'Description': result['CompetitorDescription']
            }
        })

    # Return the list of competitors
    return competitors

# Helper function to fetch competitors from ongoing events
def fetch_event_winners():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    current_date = datetime.now().date()

    query = """
        SELECT e.EventID, e.EventName, e.Description, e.Categories, e.Location, e.EventImage, 
                e.StartDate, e.EndDate, e.WinnerID,
                c.CompetitorID, c.CompetitorName, c.CompetitorImage, c.Description AS CompetitorDescription,
                comp.Title AS CompetitionTitle
        FROM Events e
        JOIN Competitors c ON e.WinnerID = c.CompetitorID
        JOIN Competitions comp ON e.CompetitionID = comp.CompetitionID
        WHERE e.EndDate < %s AND e.isFinalised = TRUE
        ORDER BY e.EndDate DESC
    """

    cursor.execute(query, (current_date,))
    results = cursor.fetchall()

    # Debugging print to check results
    print(f"Query results: {results}")

    winners = []
    for row in results:
        winners.append({
            'EventID': row['EventID'],
            'EventName': row['EventName'],
            'Description': row['Description'],
            'Categories': row['Categories'],
            'Location': row['Location'],
            'EventImage': row['EventImage'],
            'StartDate': row['StartDate'],
            'EndDate': row['EndDate'],
            'CompetitionTitle': row['CompetitionTitle'],
            'Winner': {
                'CompetitorID': row['CompetitorID'],
                'CompetitorName': row['CompetitorName'],
                'CompetitorImage': row['CompetitorImage'],
                'Description': row['CompetitorDescription']
            }
        })

    return winners


def fetch_unassigned_users(competition_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute('''
            SELECT u.UserID, u.Username, u.FirstName, u.LastName 
            FROM Users u
            WHERE u.UserID NOT IN (
                SELECT r.UserID FROM UserCompetitionRoles r WHERE r.CompetitionID = %s
            )
        ''', (competition_id,))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()