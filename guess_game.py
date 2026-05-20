import mysql.connector
from flask import Flask, jsonify, request, Response
import _mysql_connector
import json
import random
from datetime import datetime

app = Flask(__name__)
app.json.sort_keys = False

db_config = {
    'host': 'localhost',
    'database': 'bulls_cows_db',
    'user': 'root',
    'password': 'root'
}


def generate_unique_4_digits():
    a, b, c, d = random.sample("0123456789", 4)
    return f"{a}{b}{c}{d}"


@app.route("/begin", methods=['POST'])
def beginGame():
    answer = generate_unique_4_digits()
    now = datetime.utcnow().isoformat()
    myDb = mysql.connector.connect(**db_config)
    myCursor = myDb.cursor()
    myCursor.execute(
        "INSERT INTO games (answer, status, created_at) VALUES (%s, 'in progress', %s)",
        (answer, now)
    )
    game_id = myCursor.lastrowid
    myDb.commit()
    myDb.close()

    return jsonify({"message": "CREATED", "gameId": game_id}), 201


@app.route('/guess', methods=['POST'])
def guess():
    data = request.get_json()
    game_id = data.get('gameId')
    user_guess = str(data.get('guess'))

    myDb = mysql.connector.connect(**db_config)
    myCursor = myDb.cursor()
    myCursor.execute("SELECT answer, status FROM games WHERE game_id = %s", (game_id,))
    game = myCursor.fetchone()

    if not game:
        myDb.close()
        return jsonify({"error": "Game not found"}), 404

    game_answer, game_status = game
    if game_status == 'finished':
        myDb.close()
        return jsonify({"error": "Game already finished"}), 400

    exact = 0
    if user_guess[0] == game_answer[0]: exact += 1
    if user_guess[1] == game_answer[1]: exact += 1
    if user_guess[2] == game_answer[2]: exact += 1
    if user_guess[3] == game_answer[3]: exact += 1

    unique_guess_digits = ""
    for digit in user_guess:
        if digit not in unique_guess_digits:
            unique_guess_digits += digit

    total_shared = 0
    for digit in unique_guess_digits:
        if digit in game_answer:
            total_shared += 1

    partial = total_shared - exact

    result_str = f"e:{exact}:p:{partial}"

    if exact == 4:
        myCursor.execute("UPDATE games SET status = 'finished' WHERE game_id = %s", (game_id,))

    now = datetime.utcnow().isoformat()
    myCursor.execute(
        "INSERT INTO rounds (game_id, guess, guess_time, result) VALUES (%s, %s, %s, %s)",
        (game_id, user_guess, now, result_str)
    )
    round_id = myCursor.lastrowid

    myDb.commit()
    myDb.close()

    return jsonify({
        "roundId": round_id,
        "gameId": game_id,
        "guess": user_guess,
        "guessTime": now,
        "result": result_str
    }), 200


@app.route('/game', methods=['GET'])
def get_games():
    myDb = mysql.connector.connect(**db_config)
    myCursor = myDb.cursor()

    myCursor.execute("SELECT game_id, answer, status, created_at FROM games")
    rows = myCursor.fetchall()
    myDb.close()

    games_list = []
    for row in rows:
        g_id, answer, status, created_at = row
        games_list.append({
            "gameId": g_id,
            "status": status,
            "answer": answer if status == 'finished' else "HIDDEN",
            "createdAt": created_at
        })

    return jsonify(games_list), 200


@app.route('/game/<int:game_id>', methods=['GET'])
def get_game(game_id):
    myDb = mysql.connector.connect(**db_config)
    myCursor = myDb.cursor()

    myCursor.execute("SELECT game_id, answer, status, created_at FROM games WHERE game_id = %s", (game_id,))
    row = myCursor.fetchone()
    myDb.close()

    if not row:
        return jsonify({"error": "Game not found"}), 404

    g_id, answer, status, created_at = row
    return jsonify({
        "gameId": g_id,
        "status": status,
        "answer": answer if status == 'finished' else "HIDDEN",
        "createdAt": created_at
    }), 200


@app.route('/rounds/<int:game_id>', methods=['GET'])
def get_rounds(game_id):
    myDb = mysql.connector.connect(**db_config)
    myCursor = myDb.cursor()

    myCursor.execute(
        "SELECT round_id, guess, guess_time, result FROM rounds WHERE game_id = %s ORDER BY guess_time ASC",
        (game_id,)
    )
    rows = myCursor.fetchall()
    myDb.close()

    rounds_list = []
    for row in rows:
        r_id, guess, guess_time, result = row
        rounds_list.append({
            "roundId": r_id,
            "guess": guess,
            "guessTime": guess_time,
            "result": result
        })

    return jsonify(rounds_list), 200


if __name__ == '__main__':
    app.run(debug=True)
