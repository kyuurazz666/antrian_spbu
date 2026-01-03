from flask import Flask, render_template, request, jsonify
import simpy
import random
import pandas as pd

app = Flask(__name__)

# ==============================
# FUNGSI SIMULASI SPBU
# ==============================
def run_simulation(sim_time, min_arrival, max_arrival, min_service, max_service, pumps):
    records = []

    def vehicle_process(env, name, pump):
        arrival_time = env.now

        with pump.request() as req:
            yield req
            start_service = env.now

            waiting_time = start_service - arrival_time
            service_time = random.randint(min_service, max_service)
            yield env.timeout(service_time)

            finish_time = env.now
            system_time = finish_time - arrival_time

            records.append({
                "vehicle": name,
                "arrival_time": arrival_time,
                "waiting_time": waiting_time,
                "service_time": service_time,
                "system_time": system_time
            })

    def vehicle_generator(env, pump):
        i = 0
        while True:
            i += 1
            env.process(vehicle_process(env, f"Kendaraan-{i}", pump))
            yield env.timeout(random.randint(min_arrival, max_arrival))

    env = simpy.Environment()
    pump = simpy.Resource(env, capacity=pumps)
    env.process(vehicle_generator(env, pump))
    env.run(until=sim_time)

    # ==============================
    # AMAN DARI DATA KOSONG
    # ==============================
    if len(records) == 0:
        return {
            "avg_wait": 0,
            "max_wait": 0,
            "avg_system": 0,
            "total_vehicle": 0,
            "waiting_times": []
        }

    df = pd.DataFrame(records)

    return {
        "avg_wait": round(df["waiting_time"].mean(), 2),
        "max_wait": round(df["waiting_time"].max(), 2),
        "avg_system": round(df["system_time"].mean(), 2),
        "total_vehicle": len(df),
        "waiting_times": df["waiting_time"].tolist()
    }


# ==============================
# ROUTING
# ==============================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/simulate", methods=["POST"])
def simulate():
    data = request.json

    result = run_simulation(
        sim_time=int(data["sim_time"]),
        min_arrival=int(data["min_arrival"]),
        max_arrival=int(data["max_arrival"]),
        min_service=int(data["min_service"]),
        max_service=int(data["max_service"]),
        pumps=int(data["pumps"])
    )

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)