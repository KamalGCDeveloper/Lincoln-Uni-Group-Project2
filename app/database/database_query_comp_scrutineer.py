from datetime import datetime
from app.database.db import get_db_connection
from app.routes.notification import send_notification

def fetch_unfinalised_events(competition_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT EventID, EventName, StartDate FROM Events WHERE CompetitionID = %s AND isFinalised = 0", (competition_id,))
    events = cursor.fetchall()
    cursor.close()
    conn.close()
    return events

def fetch_all_events(competition_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        query = """
            SELECT Events.*, Competitions.Title AS CompetitionName 
            FROM Events 
            JOIN Competitions ON Events.CompetitionID = Competitions.CompetitionID 
            WHERE Events.CompetitionID = %s
        """
        cursor.execute(query, (competition_id,))
        events = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

    return events

def get_all_competitions(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = '''
        SELECT c.* FROM Competitions c 
        JOIN UserCompetitionRoles ucr ON c.CompetitionID = ucr.CompetitionID 
        WHERE ucr.UserID = %s AND ucr.Role = 'CompetitionScrutineer'
    '''

    cursor.execute(query, (user_id,))
    competitions = cursor.fetchall()

    cursor.close()
    conn.close()

    return competitions

def process_daily_vote_check(competition_id, event_id, date_str):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    date = datetime.strptime(date_str, '%Y-%m-%d')
    cursor.execute("""
        SELECT COUNT(*) AS total FROM Votes v
        LEFT JOIN Bans b ON v.UserID = b.BannedUserID AND (b.CompetitionID = %s OR b.CompetitionID IS NULL) AND b.BanType IN ('Competition', 'Site')
        WHERE isValid = 1 AND EventID = %s AND DATE(v.CreatedAt) = %s AND b.BannedUserID IS NULL
    """, (competition_id, event_id, date.date()))
    
    result = cursor.fetchone()
    total_votes = result['total'] if result and 'total' in result else 0  # Get total votes or set to 0 if no result

    # Fetch the event name for the selected event
    cursor.execute("SELECT EventName, StartDate FROM Events WHERE EventID = %s", (event_id,))
    event = cursor.fetchone()
    selected_event_name = event['EventName'] if event else None
    start_date = event['StartDate'] if event else None

    # Format dates for the template
    formatted_start_date = start_date.strftime('%Y-%m-%d') if start_date else None
    
    cursor.close()
    conn.close()
    
    return total_votes, selected_event_name, formatted_start_date

def fetch_valid_votes(competition_id, event_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
    SELECT 
        v.CreatedAt AS vote_time, 
        u.Username AS voted_user, 
        c.CompetitorName AS competitor_name, 
        v.CompetitorID AS competitor_id,
        v.IPAddress AS vote_ip,
        v.isValid AS is_valid,
        v.UserID AS user_id,
        b.BanType AS ban_type
    FROM Votes v
    JOIN Users u ON v.UserID = u.UserID
    JOIN Competitors c ON v.CompetitorID = c.CompetitorID
    LEFT JOIN Bans b ON b.BannedUserID = v.UserID AND (b.CompetitionID = %s OR b.BanType = 'Site')
    WHERE v.EventID = %s AND (b.BannedUserID IS NULL) AND u.IsSiteWideBanned = FALSE AND v.isValid = TRUE
    """
    
    cursor.execute(query, (competition_id, event_id))
    votes = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return votes

def invalidate_votes_by_ip(ip_address, event_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # Update query to invalidate all votes from the given IP address and event
        invalidate_query = """
        UPDATE Votes 
        SET isValid = FALSE
        WHERE IPAddress = %s AND EventID = %s
        """
        cursor.execute(invalidate_query, (ip_address, event_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def fetch_user_by_ip(ip_address, event_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch all votes associated with the IP address
    cursor.execute(
        "SELECT UserID FROM Votes WHERE IPAddress = %s AND EventID = %s",
        (ip_address, event_id)
    )
    votes_to_invalidate = cursor.fetchall()
    return votes_to_invalidate

def fetch_votes(competition_id, event_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        # Query to fetch updated votes for the selected event
        query = """
        SELECT 
            v.CreatedAt AS vote_time, 
            u.Username AS voted_user, 
            c.CompetitorName AS competitor_name, 
            v.CompetitorID AS competitor_id,
            v.IPAddress AS vote_ip,
            v.isValid AS is_valid,
            v.UserID AS user_id,
            b.BanType AS ban_type
        FROM Votes v
        JOIN Users u ON v.UserID = u.UserID
        JOIN Competitors c ON v.CompetitorID = c.CompetitorID
        LEFT JOIN Bans b ON b.BannedUserID = v.UserID AND (b.CompetitionID = %s OR b.BanType = 'Site')
        WHERE v.EventID = %s AND (b.BannedUserID IS NULL) AND u.IsSiteWideBanned = FALSE
        """
        cursor.execute(query, (competition_id, event_id))
        votes = cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
    
    return votes

def fetch_event_by_id(event_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM Events WHERE EventID = %s", (event_id,))
    event = cursor.fetchone()

    cursor.close()
    conn.close()

    return event

def fetch_vote_results(competition_id, event_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT Competitors.CompetitorID, Competitors.CompetitorName, COUNT(Votes.VoteID) AS VoteCount
        FROM Votes
        JOIN Competitors ON Votes.CompetitorID = Competitors.CompetitorID
        LEFT JOIN Bans ON Votes.UserID = Bans.BannedUserID 
              AND (Bans.CompetitionID = %s OR Bans.BanType = 'Site')
        WHERE Votes.EventID = %s 
        AND Votes.isValid = TRUE 
        AND (Bans.BannedUserID IS NULL OR Bans.CompetitionID IS NULL)  -- Exclude users banned for this competition or globally
        GROUP BY Competitors.CompetitorID, Competitors.CompetitorName
        ORDER BY VoteCount DESC
    """, (competition_id, event_id))
    return cursor.fetchall()

def mark_event_as_finalized(event_id, winner_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        query = """
            UPDATE Events
            SET isFinalised = TRUE, WinnerID = %s, UpdatedAt = CURRENT_TIMESTAMP
            WHERE EventID = %s
        """
        cursor.execute(query, (winner_id, event_id))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

def get_event_details(cursor, event_id):
    query = '''
        SELECT e.EventID, e.CompetitionID, e.EventName, e.Description, 
               e.EventImage, e.StartDate, e.EndDate, e.isFinalised
        FROM Events e
        WHERE e.EventID = %s
    '''
    cursor.execute(query, (event_id,))
    return cursor.fetchone()

def get_competition_name(cursor, competition_id):
    query = '''
        SELECT Title
        FROM Competitions
        WHERE CompetitionID = %s
    '''
    cursor.execute(query, (competition_id,))
    return cursor.fetchone()

def get_event_competitors(cursor, event_id):
    query = '''
        SELECT CompetitorID, CompetitorName, Description, CompetitorImage
        FROM Competitors
        WHERE EventID = %s
    '''
    cursor.execute(query, (event_id,))
    return cursor.fetchall()

def check_user_vote(cursor, user_id, event_id):
    if user_id:
        query = '''
            SELECT CompetitorID
            FROM Votes
            WHERE UserID = %s AND EventID = %s AND isValid = TRUE
        '''
        cursor.execute(query, (user_id, event_id))
        voted_competitors = [row['CompetitorID'] for row in cursor.fetchall()]
        return len(voted_competitors) > 0, voted_competitors
    return False, []

def get_event_winner(cursor, event_id):
    query = '''
        SELECT CompetitorID
        FROM Votes
        WHERE EventID = %s
        GROUP BY CompetitorID
        ORDER BY COUNT(*) DESC
        LIMIT 1
    '''
    cursor.execute(query, (event_id,))
    winner_row = cursor.fetchone()
    return winner_row['CompetitorID'] if winner_row else None

def check_user_ban(cursor, user_id, competition_id):
    if user_id:
        cursor.execute("""
            SELECT * FROM Bans 
            WHERE BannedUserID = %s AND CompetitionID = %s AND BanType = 'Competition'
        """, (user_id, competition_id))
        return cursor.fetchone() is not None
    return False

def get_user_by_user_id(cursor, user_id):
    query = "SELECT Username FROM Users WHERE UserID = %s"
    cursor.execute(query, (user_id,))
    return cursor.fetchone()

def validate_competition(cursor, competition_id):
    query = "SELECT Title FROM Competitions WHERE CompetitionID = %s"
    cursor.execute(query, (competition_id,))
    return cursor.fetchone() is not None

def create_ban_record(cursor, banned_user_id, ban_type, competition_id, created_by, ban_reason):
    insert_ban_query = """
        INSERT INTO Bans (BannedUserID, BanType, CompetitionID, CreatedBy, BanReason, CreatedAt)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(insert_ban_query, (
        banned_user_id, ban_type, competition_id, created_by, ban_reason, datetime.now()))

def get_competition_name(cursor, competition_id):
    query = "SELECT Title FROM Competitions WHERE CompetitionID = %s"
    cursor.execute(query, (competition_id,))
    competition = cursor.fetchone()
    return competition['Title'] if competition else None

def get_pending_competition_ban_appeals():
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Query to fetch all pending appeals
    query = """
    SELECT BA.AppealID, B.BannedUserID, U.Username, BA.AppealReason, B.BanID, C.Title AS CompetitionTitle
    FROM BanAppeals BA
    JOIN Bans B ON BA.BanID = B.BanID
    LEFT JOIN Competitions C ON B.CompetitionID = C.CompetitionID
    JOIN Users U ON B.BannedUserID = U.UserID
    WHERE BA.Status = 'Pending' AND B.BanType = 'Competition'
    """
    cursor.execute(query)
    appeals = cursor.fetchall()

    return appeals

def update_ban_appeal(action, appeal_id, user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # retrieve the user ID associated with the appeal
    user_query = """
        SELECT b.BannedUserID, b.BanID
        FROM BanAppeals ba
        JOIN Bans b ON ba.BanID = b.BanID
        WHERE ba.AppealID = %s;
    """
    cursor.execute(user_query, (appeal_id,))
    appeal_user = cursor.fetchone()
    appeal_user_id = appeal_user['BannedUserID']  # Get the ID of the user who submitted the appeal
    ban_id = appeal_user['BanID']
 
    try:
        if action == 'revoke':   
            # Delete the ban appeal before deleting the ban
            delete_ban_appeal_query = """
            DELETE FROM BanAppeals 
            WHERE AppealID = %s
            """
            cursor.execute(delete_ban_appeal_query, (appeal_id,))

            # Directly delete the ban from the Bans table
            delete_ban_query = """
            DELETE FROM Bans 
            WHERE BanID = %s
            """
            cursor.execute(delete_ban_query, (ban_id,))
            
            conn.commit()

            # Send notification about the revoked ban
            send_notification(appeal_user_id, 'Your ban has been revoked successfully.')

            return {
                'status': 'success',
                'message': 'Ban revoked successfully.',
                'user_id': appeal_user_id
            }
        
        elif action == 'uphold':
            # Uphold the ban
            uphold_query = """
            UPDATE BanAppeals SET Status = 'Rejected', ReviewedBy = %s, UpdatedAt = CURRENT_TIMESTAMP 
            WHERE AppealID = %s
            """
            cursor.execute(uphold_query, (user_id, appeal_id))
            conn.commit()

            # Send notification about the upheld ban
            send_notification(appeal_user_id, 'Your appeal has been rejected, and the ban is upheld.')

            return {
                'status': 'success',
                'message': 'Ban upheld and appeal rejected.',
                'user_id': appeal_user_id
            }

    except Exception as e:
        # Rollback and return failure status
        conn.rollback()
        return {
            'status': 'error',
            'message': f'Error processing appeal: {str(e)}'
        }
    
    finally:
        cursor.close()
        conn.close()

# Check if the user gets banned in site range
def check_user_site_ban(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Query to check if the user is site-wide banned
    user_query = """
        SELECT u.IsSiteWideBanned, COUNT(b.BanID) > 0 AS IsBanned
        FROM Users u
        LEFT JOIN Bans b ON u.UserID = b.BannedUserID AND b.BanType = 'Site' 
            AND (b.RevokedAt IS NULL OR b.RevokedAt > NOW())
        WHERE u.UserID = %s
        GROUP BY u.UserID;
    """

    cursor.execute(user_query, (user_id,))
    result = cursor.fetchone()
    
    if result:
        is_site_wide_banned = result['IsSiteWideBanned']
        has_active_ban = result['IsBanned']
        return is_site_wide_banned or has_active_ban

    return False  # User not found or not banned
