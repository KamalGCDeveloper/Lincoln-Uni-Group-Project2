from app.database.db import get_db_connection

def get_unread_notifications_count(user_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = '''
        SELECT COUNT(*) AS unread_count
        FROM Notifications
        WHERE IsRead = FALSE AND UserID = %s
    '''

    cursor.execute(query, (user_id,))
    unread_notifications_count = cursor.fetchone()

    cursor.close()
    conn.close()

    return unread_notifications_count['unread_count'] if unread_notifications_count else 0

def get_competition_id_by_ban_id(ban_id):
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    query = '''
        SELECT CompetitionID
        FROM Bans
        WHERE BanID = %s
    '''

    cursor.execute(query, (ban_id,))
    competition_id = cursor.fetchone()

    cursor.close()
    conn.close()

    return competition_id
