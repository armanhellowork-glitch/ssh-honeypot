from flask import Flask, render_template_string
import sqlite3

app = Flask(__name__)

DB_NAME = "honeypot.db"


def get_attempts():

    connection = sqlite3.connect(DB_NAME)

    connection.row_factory = sqlite3.Row

    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM login_attempts
        ORDER BY id DESC
        LIMIT 100
    """)

    attempts = cursor.fetchall()

    connection.close()

    return attempts




def get_statistics():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM login_attempts
    """)

    total_attempts = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(DISTINCT client_ip)
        FROM login_attempts
    """)

    unique_ips = cursor.fetchone()[0]

    connection.close()

    return total_attempts, unique_ips



def get_top_usernames():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT username, COUNT(*) AS attempts
        FROM login_attempts
        GROUP BY username
        ORDER BY attempts DESC
        LIMIT 5
    """)

    usernames = cursor.fetchall()

    connection.close()

    return usernames




def get_top_ips():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT client_ip, COUNT(*) AS attempts
        FROM login_attempts
        GROUP BY client_ip
        ORDER BY attempts DESC
        LIMIT 5
    """)

    ips = cursor.fetchall()

    connection.close()

    return ips



def get_daily_attempts():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT DATE(timestamp), COUNT(*)
        FROM login_attempts
        GROUP BY DATE(timestamp)
        ORDER BY DATE(timestamp)
    """)

    daily_attempts = cursor.fetchall()

    connection.close()

    return daily_attempts




@app.route("/")
def dashboard():

    attempts = get_attempts()

    total_attempts, unique_ips = get_statistics()
    top_usernames = get_top_usernames()
    top_ips = get_top_ips()
    daily_attempts = get_daily_attempts()

    daily_labels = [row[0] for row in daily_attempts]

    daily_counts = [row[1] for row in daily_attempts]

    

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>SSH Honeypot Dashboard</title>
        <meta http-equiv="refresh" content="10">

        <style>
            body {
                background-color: #111827;
                color: white;
                font-family: Arial, sans-serif;
                padding: 30px;
            }

            h1 {
                color: #38bdf8;
            }

            .cards {
                display: flex;
                gap: 20px;
                margin: 25px 0;
            }

            .card {
                background-color: #1f2937;
                padding: 20px;
                border-radius: 10px;
                width: 220px;
            }

            .card h2 {
                color: #38bdf8;
            }

            table {
                width: 100%;
                border-collapse: collapse;
                background-color: #1f2937;
            }

            th, td {
                padding: 14px;
                text-align: left;
                border-bottom: 1px solid #374151;
            }

            th {
                color: #38bdf8;
            }

            .failed {
                color: #f87171;
                font-weight: bold;
            }
        </style>
    </head>

    <body>

        <h1>SSH Honeypot Dashboard</h1>

        <p>Live monitoring of SSH login attempts</p>

        <div class="cards">

            <div class="card">
                <h3>Total Attempts</h3>
                <h2>{{ total_attempts }}</h2>
            </div>

            <div class="card">
                <h3>Unique IPs</h3>
                <h2>{{ unique_ips }}</h2>
            </div>

        </div>

        


        <h2>Top Attacking IPs</h2>

<table>

    <tr>
        <th>IP Address</th>
        <th>Total Attempts</th>
    </tr>

    {% for ip, count in top_ips %}

    <tr>
        <td>{{ ip }}</td>
        <td>{{ count }}</td>
    </tr>

    {% endfor %}

</table>




        <h2>Top Targeted Usernames</h2>

    <table>

        <tr>
            <th>Username</th>
            <th>Total Attempts</th>
        </tr>

        {% for username, count in top_usernames %}

        <tr>
            <td>{{ username }}</td>
            <td>{{ count }}</td>
        </tr>

        {% endfor %}

    </table>



    <h2>Attack Activity</h2>

    <div style="background-color: #1f2937; padding: 20px; border-radius: 10px;">
        <canvas id="attackChart"></canvas>
    </div>


        <h2>Recent Login Attempts</h2>

        <table>

            <tr>
                <th>ID</th>
                <th>IP Address</th>
                <th>Username</th>
                <th>Timestamp</th>
                <th>Result</th>
            </tr>

            {% for attempt in attempts %}

            <tr>
                <td>{{ attempt["id"] }}</td>
                <td>{{ attempt["client_ip"] }}</td>
                <td>{{ attempt["username"] }}</td>
                <td>{{ attempt["timestamp"] }}</td>
                <td class="failed">{{ attempt["result"] }}</td>
            </tr>

            {% endfor %}

        </table>

        

    <script src="{{ url_for('static', filename='chart.umd.min.js') }}"></script>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<script>

    const labels = {{ daily_labels | tojson }};
    const counts = {{ daily_counts | tojson }};

    console.log("Labels:", labels);
    console.log("Counts:", counts);

    const ctx = document.getElementById("attackChart");

    if (typeof Chart === "undefined") {

        console.error("Chart.js failed to load!");

    } else {

        new Chart(ctx, {

            type: "line",

            data: {
                labels: labels,

                datasets: [{
                    label: "SSH Login Attempts",

                    data: counts,

                    borderColor: "#38bdf8",

                    backgroundColor: "rgba(56, 189, 248, 0.2)",

                    pointRadius: 6,

                    pointHoverRadius: 8,

                    tension: 0.3,

                    fill: true
                }]
            },

            options: {
                responsive: true,

                maintainAspectRatio: true,

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }

        });

    }

</script>
    </body>
    </html>
    """,
    attempts=attempts,
    total_attempts=total_attempts,
    unique_ips=unique_ips,
    top_usernames=top_usernames,
    top_ips=top_ips,
    daily_labels=daily_labels,
    daily_counts=daily_counts
    )


if __name__ == "__main__":

    app.run(
    host="127.0.0.1",
    port=5000,
    debug=False
)