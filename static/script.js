const btn = document.getElementById("runBtn");
let chart = null;

btn.addEventListener("click", runSimulation);

function runSimulation() {
    const payload = {
        sim_time: document.getElementById("sim_time").value,
        min_arrival: document.getElementById("min_arrival").value,
        max_arrival: document.getElementById("max_arrival").value,
        min_service: document.getElementById("min_service").value,
        max_service: document.getElementById("max_service").value,
        pumps: document.getElementById("pumps").value
    };

    fetch("/simulate", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById("avg_wait").innerHTML =
            `⏱ Rata-rata Tunggu<br><b>${data.avg_wait} menit</b>`;

        document.getElementById("max_wait").innerHTML =
            `🚦 Tunggu Maksimum<br><b>${data.max_wait} menit</b>`;

        document.getElementById("avg_system").innerHTML =
            `📊 Rata-rata Sistem<br><b>${data.avg_system} menit</b>`;

        document.getElementById("total_vehicle").innerHTML =
            `🚗 Kendaraan<br><b>${data.total_vehicle}</b>`;

        if (chart) chart.destroy();

        const ctx = document.getElementById("chart").getContext("2d");
        chart = new Chart(ctx, {
            type: "line",
            data: {
                labels: data.waiting_times.map((_, i) => i + 1),
                datasets: [{
                    label: "Waiting Time (menit)",
                    data: data.waiting_times,
                    borderWidth: 2,
                    fill: false
                }]
            }
        });
    })
    .catch(error => {
        alert("Terjadi error saat simulasi!");
        console.error(error);
    });
}
