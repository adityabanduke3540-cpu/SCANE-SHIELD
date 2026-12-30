
const API_URL = "https://scane-shield-api.onrender.com";

let scanHistory = [];

// LOAD HISTORY
try {
    scanHistory = JSON.parse(
        localStorage.getItem("scanHistory")
    ) || [];
} catch {
    scanHistory = [];
}

// ESCAPE HTML
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, function (char) {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#039;"
        };
        return entities[char];
    });
}

// RESULT COLOR
function getResultColor(status) {
    const value = String(status).toUpperCase();

    if (value === "GENUINE" || value === "LOW_RISK") {
        return "#39e58c";
    }

    if (value === "SUSPICIOUS") {
        return "#ffad33";
    }

    if (value === "SCAM" || value === "PHISHING") {
        return "#ff5252";
    }

    return "#38d9ff";
}

// SAVE HISTORY
function saveHistory(type, value, status, probability = null) {

    const item = {
        type: type,
        value: value,
        status: status,
        probability: probability,
        date: new Date().toLocaleString()
    };

    scanHistory.unshift(item);

    // Keep last 20 scans
    scanHistory = scanHistory.slice(0, 20);

    localStorage.setItem(
        "scanHistory",
        JSON.stringify(scanHistory)
    );

    displayHistory();
    updateStatistics();
}

// MESSAGE SCANNER
async function scanMessage() {

    const messageInput = document.getElementById("message");
    const resultBox = document.getElementById("result");

    const message = messageInput.value.trim();

    if (!message) {
        resultBox.innerHTML = "Please enter a message first.";
        return;
    }

    resultBox.innerHTML = "Scanning message...";

    try {

        const response = await fetch(`${API_URL}/scan`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        const status = data.status || data.category || "UNKNOWN";
        const color = getResultColor(status);

        resultBox.innerHTML = `
            <h3 style="color:${color}">
                ${escapeHTML(status)}
            </h3>
            <p>${escapeHTML(data.reason || "Scan completed.")}</p>
            <p>${escapeHTML(data.note || "")}</p>
        `;

        saveHistory("MESSAGE", message, status);

    } catch (error) {

        resultBox.innerHTML = `
            <p style="color:#ff5252">
                Unable to connect to server. Please check backend.
            </p>
        `;

        console.error(error);
    }
}

// URL SCANNER
async function scanURL() {

    const urlInput = document.getElementById("urlInput");
    const resultBox = document.getElementById("urlResult");

    const url = urlInput.value.trim();

    if (!url) {
        resultBox.innerHTML = "Please enter a URL first.";
        return;
    }

    resultBox.innerHTML = "Scanning URL...";

    try {

        const response = await fetch(`${API_URL}/scan-url`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                url: url
            })
        });

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        const status = data.status || data.category || "UNKNOWN";
        const color = getResultColor(status);

        const probability = Number(data.phishing_probability);

        let probabilityText = "";

        if (Number.isFinite(probability)) {
            probabilityText = `
                <p>Phishing Probability: ${probability}%</p>
            `;
        }

        resultBox.innerHTML = `
            <h3 style="color:${color}">
                ${escapeHTML(status)}
            </h3>
            ${probabilityText}
            <p>${escapeHTML(data.reason || "Scan completed.")}</p>
            <p>${escapeHTML(data.note || "")}</p>
        `;

        saveHistory(
            "URL",
            url,
            status,
            Number.isFinite(probability) ? probability : null
        );

    } catch (error) {

        resultBox.innerHTML = `
            <p style="color:#ff5252">
                Unable to connect to server. Please check backend.
            </p>
        `;

        console.error(error);
    }
}

// DISPLAY HISTORY
function displayHistory() {

    const historyList = document.getElementById("historyList");

    if (!historyList) return;

    if (scanHistory.length === 0) {
        historyList.innerHTML = "<p>No scans yet.</p>";
        return;
    }

    historyList.innerHTML = scanHistory.map(item => {

        const color = getResultColor(item.status);

        return `
            <div class="history-item">
                <p>
                    <strong>${escapeHTML(item.type)}</strong>
                    -
                    <span style="color:${color}">
                        ${escapeHTML(item.status)}
                    </span>
                </p>

                <p>${escapeHTML(item.value)}</p>

                <small>${escapeHTML(item.date)}</small>
            </div>
        `;

    }).join("");
}

// UPDATE STATISTICS
function updateStatistics() {

    const total = scanHistory.length;

    const genuine = scanHistory.filter(item =>
        ["GENUINE", "LOW_RISK"].includes(
            String(item.status).toUpperCase()
        )
    ).length;

    const scam = scanHistory.filter(item =>
        ["SCAM", "PHISHING"].includes(
            String(item.status).toUpperCase()
        )
    ).length;

    const suspicious = scanHistory.filter(item =>
        String(item.status).toUpperCase() === "SUSPICIOUS"
    ).length;

    const urls = scanHistory.filter(item =>
        String(item.type).toUpperCase() === "URL"
    ).length;

    document.getElementById("totalScans").textContent = total;
    document.getElementById("genuineCount").textContent = genuine;
    document.getElementById("scamCount").textContent = scam;
    document.getElementById("suspiciousCount").textContent = suspicious;
    document.getElementById("urlCount").textContent = urls;
}

// CLEAR HISTORY
function clearHistory() {

    scanHistory = [];

    localStorage.removeItem("scanHistory");

    displayHistory();
    updateStatistics();
}

// LOAD DATA WHEN WEBSITE OPENS
displayHistory();
updateStatistics();
