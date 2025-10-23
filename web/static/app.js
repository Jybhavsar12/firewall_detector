// Socket.IO connection
const socket = io();

function startScan() {
    const target = document.getElementById('target').value;
    if (!target) {
        alert('Please enter a target');
        return;
    }
    
    fetch('/scan', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({target: target})
    })
    .then(response => response.json())
    .then(data => {
        document.getElementById('results').innerHTML = 
            `<p>🔍 Scanning ${data.target}...</p>`;
    });
}

// Real-time updates
socket.on('scan_update', function(data) {
    const results = document.getElementById('results');
    results.innerHTML += `<p>${data.message}</p>`;
});

socket.on('scan_complete', function(data) {
    const results = document.getElementById('results');
    results.innerHTML += `<h3>✅ Scan Complete</h3>`;
    results.innerHTML += `<pre>${JSON.stringify(data, null, 2)}</pre>`;
});
