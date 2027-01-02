QUERIES = {
    "inner_join": """
        SELECT
            m.movie_id,
            m.title,
            r.rating,
            u.user_id
        FROM movies AS m
        INNER JOIN ratings AS r
            ON m.movie_id = r.movie_id
        INNER JOIN users AS u
            ON r.user_id = u.user_id
        ORDER BY m.movie_id
        LIMIT ?
    """,

    "left_outer_join": """
        SELECT
            m.movie_id,
            m.title,
            AVG(r.rating) AS average_rating
        FROM movies AS m
        LEFT OUTER JOIN ratings AS r
            ON m.movie_id = r.movie_id
        GROUP BY m.movie_id, m.title
        ORDER BY m.movie_id
        LIMIT ?
    """,

    "right_outer_join": """
        SELECT
            u.user_id,
            u.email,
            r.movie_id,
            r.rating
        FROM ratings AS r
        LEFT OUTER JOIN users AS u
            ON r.user_id = u.user_id
        ORDER BY r.user_id
        LIMIT ?
    """,

    "full_outer_join": """
        SELECT
            m.movie_id,
            m.title,
            r.rating
        FROM movies AS m
        LEFT JOIN ratings AS r
            ON m.movie_id = r.movie_id

        UNION ALL

        SELECT
            m.movie_id,
            m.title,
            r.rating
        FROM ratings AS r
        LEFT JOIN movies AS m
            ON m.movie_id = r.movie_id
        WHERE m.movie_id IS NULL
        LIMIT ?
    """,

    "movie_genre_join": """
        SELECT
            m.movie_id,
            m.title,
            g.genre_name
        FROM movies AS m
        INNER JOIN movie_genres AS mg
            ON m.movie_id = mg.movie_id
        INNER JOIN genres AS g
            ON mg.genre_id = g.genre_id
        ORDER BY m.movie_id
        LIMIT ?
    """,

    "watch_history_join": """
        SELECT
            u.user_id,
            m.title,
            wh.watch_minutes
        FROM watch_history AS wh
        INNER JOIN users AS u
            ON wh.user_id = u.user_id
        INNER JOIN movies AS m
            ON wh.movie_id = m.movie_id
        ORDER BY wh.watch_minutes DESC
        LIMIT ?
    """
}


def execute_join_queries(connection, query_limit):
    if not isinstance(query_limit, int) or query_limit <= 0:
        raise ValueError("query_limit must be a positive integer")

    results = {}

    for name, sql in QUERIES.items():
        cursor = connection.execute(sql, (query_limit,))
        rows = cursor.fetchall()

        results[name] = {
            "rows_returned": len(rows),
            "sample": rows[:5]
        }

    return results
