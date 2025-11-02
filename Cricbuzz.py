import streamlit as st
import pandas as pd
import os
import mysql.connector


def get_connection(db_type="mysql"):
    db_type == "mysql"
    return mysql.connector.connect(
      host=os.getenv("DB_HOST", "127.0.0.1"),
      user=os.getenv("DB_USER", "root"),
      password=os.getenv("DB_PASS", "Kiki2306"),
      database=os.getenv("DB_NAME", "cricbuzz")
        )


# Function to connect to MySQL and fetch data


def fetch_live_matches():
    conn = get_connection()
    query = "SELECT * FROM live_matches"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def fetch_upcoming_matches():
    conn = get_connection()
    query = "SELECT distinct * FROM upcoming_matches"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def fetch_match_scorecard():
    conn = get_connection()
    query = "SELECT * FROM match_scorecard"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def fetch_test_batsmen_rankings():
    conn = get_connection()
    query = "SELECT * FROM test_batsmen_rankings"
    df = pd.read_sql(query, conn)
    conn.close()
    return df


# Streamlit UI
st.title("🏏 Cricbuzz Dashboard")

option = st.sidebar.radio(
    "Choose an option:",
    [
        "⚡ Real-time match updates",
        "📊 Detailed player statistics",
        "🔍 SQL-driven analytics",
        "🛠️ Full CRUD operations for data management"
    ]
)

if option == "⚡ Real-time match updates":
    st.header("Live Match Updates")
    live_df = fetch_live_matches()
    st.dataframe(live_df)

    st.header("Upcoming Matches")
    upcoming_df = fetch_upcoming_matches()
    st.dataframe(upcoming_df)

    st.header("Match Scorecard")
    score_df = fetch_match_scorecard()
    st.dataframe(score_df)
    
    st.header("Batsmen Ranking")
    test_df = fetch_test_batsmen_rankings()
    st.dataframe(test_df)



elif option == "📊 Detailed player statistics":
    st.header("Player Statistics")
    topbatsmen_df = fetch_test_batsmen_rankings()
    st.dataframe(topbatsmen_df)

if option == "🔍 SQL-driven analytics":
    st.header("SQL Analytics")
    db_type = ["mysql"]
    query = st.text_area("Write your SQL query:", placeholder="SELECT * FROM players_info")

    if st.button("Run Query"):
       if query.strip().lower().startswith("select"):
        
            conn = get_connection(db_type)
            df = pd.read_sql_query(query, conn)
            conn.close()
            st.success("Query executed successfully!")
            st.dataframe(df)
       else:
            st.warning("Only SELECT queries are allowed for safety.")
    
elif option == "🛠️ Full CRUD operations for data management":
    st.title("🏏 Cricket Player Management")

    db_type = ["mysql"]
    conn = get_connection(db_type)
    cursor = conn.cursor()
    operation = st.selectbox("Choose Operation", ["Create", "Read", "Update", "Delete"])

    # CREATE
    if operation == "Create":
        st.subheader("Add New Player")
        full_name = st.text_input("Full Name")
        team = st.text_input("Team")
        role = st.selectbox("Role", ["Batsman", "Bowler", "All-rounder", "Wicketkeeper"])
        batting_style = st.text_input("Batting Style")
        bowling_style = st.text_input("Bowling Style")

        if st.button("Add Player"):
    	    query = """
           	INSERT INTO players12 (full_name, team, role, batting_style, bowling_style)
           	VALUES (%s, %s, %s, %s, %s)
    	    """
    	    values = (full_name, team, role, batting_style, bowling_style)

    	    cursor.execute(query, values)
    	    conn.commit()
    	    st.success("✅ Player added successfully!")


    # READ
    elif operation == "Read":
        st.subheader("All Players")
        cursor.execute("SELECT * FROM players12")
        rows = cursor.fetchall()
        for r in rows:
            st.write(f"Name: {r[0]}, Team: {r[1]}, Role: {r[2]}, Batting: {r[3]}, Bowling: {r[4]}")

    # UPDATE
    elif operation == "Update":
        st.subheader("Update Player Info")
        cursor.execute("SELECT full_name FROM players12")
        player_ids = [r[0] for r in cursor.fetchall()]
        if player_ids:
            selected_id = st.selectbox("Select Player ID", player_ids)
            cursor.execute("SELECT * FROM players12 WHERE full_name = %s", (selected_id,))
            player = cursor.fetchone()

            full_name = st.text_input("Full Name", player[0])
            team = st.text_input("Team", player[1])
            role = st.selectbox("Role", ["Batsman", "Bowler", "All-rounder", "Wicketkeeper"],
                                index=["Batsman", "Bowler", "All-rounder", "Wicketkeeper"].index(player[2]))
            batting_style = st.text_input("Batting Style", player[3])
            bowling_style = st.text_input("Bowling Style", player[4])

            if st.button("Update Player"):
                cursor.execute("""
                    UPDATE players12
                    SET full_name=%s, team=%s, role=%s, batting_style=%s, bowling_style=%s
                    WHERE full_name=%s
                """, (full_name, team, role, batting_style, bowling_style, selected_id))
                conn.commit()
                st.success("🔄 Player updated successfully!")

    # DELETE
    elif operation == "Delete":
        st.subheader("Delete Player")
        cursor.execute("SELECT full_name FROM players12")
        player_ids = [r[0] for r in cursor.fetchall()]
        if player_ids:
            selected_id = st.selectbox("Select Player ID to Delete", player_ids)
            if st.button("Delete Player"):
                cursor.execute("DELETE FROM players12 WHERE full_name = %s", (selected_id,))
                conn.commit()
                st.success("🗑️ Player deleted successfully!")

    conn.close()