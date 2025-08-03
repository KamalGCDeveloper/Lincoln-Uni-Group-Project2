# Helper function for home page competition display
from app.database.db import get_db_connection


def get_ongoing_competitions():
    # Database connection setup
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = '''
        SELECT DISTINCT c.CompetitionID, c.Title, c.Description
        FROM Competitions c
        JOIN Events e ON c.CompetitionID = e.CompetitionID
        WHERE e.StartDate <= CURRENT_DATE
          AND e.EndDate >= CURRENT_DATE
    '''
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return results

