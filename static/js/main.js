(function () {
    const container = document.getElementById('screenshot-container');
    const img = document.getElementById('screen');
    const positionsInput = document.getElementById('positions_json');
    const markerList = document.getElementById('marker-list');

    // INITIAL_MARKERS: [{rx, ry, delay?}, ...]
    let markers = INITIAL_MARKERS.map((m, idx) => ({
        id: idx,
        rx: m.rx,
        ry: m.ry,
        delay: (m.delay !== undefined) ? Number(m.delay) : Number(DEFAULT_DELAY)
    }));
    let markerIdCounter = markers.length;

    let draggingMarker = null;

    function updatePositionsInput() {
        const payload = markers.map(m => ({
            rx: m.rx,
            ry: m.ry,
            delay: m.delay
        }));
        positionsInput.value = JSON.stringify(payload);
    }

    function createMarkerElement(marker, index) {
        const div = document.createElement('div');
        div.className = 'marker';
        div.dataset.id = marker.id;

        // marker number
        div.textContent = index + 1;

        const rect = img.getBoundingClientRect();
        const x = marker.rx * rect.width;
        const y = marker.ry * rect.height;
        div.style.left = x + 'px';
        div.style.top = y + 'px';

        div.addEventListener('mousedown', function (e) {
            e.preventDefault();
            draggingMarker = marker;
        });

        container.appendChild(div);
    }

    function redrawMarkers() {
        const oldMarkers = container.querySelectorAll('.marker');
        oldMarkers.forEach(m => m.remove());

        markers.forEach((marker, index) => {
            createMarkerElement(marker, index);
        });
    }

    function redrawMarkerList() {
        markerList.innerHTML = '';
        markers.forEach((marker, index) => {
            const li = document.createElement('li');

            const label = document.createElement('span');
            label.textContent = 'Marker ' + (index + 1);
            li.appendChild(label);

            // delay input
            const delayInput = document.createElement('input');
            delayInput.type = 'number';
            delayInput.step = '0.01';
            delayInput.style.marginLeft = '8px';
            delayInput.style.width = '70px';
            delayInput.value = marker.delay.toString();
            delayInput.title = 'Delay after this click (seconds)';
            delayInput.onchange = function () {
                const val = parseFloat(delayInput.value);
                marker.delay = isNaN(val) || val < 0 ? Number(DEFAULT_DELAY) : val;
                updatePositionsInput();
            };
            li.appendChild(delayInput);

            const delayLabel = document.createElement('span');
            delayLabel.textContent = ' s';
            li.appendChild(delayLabel);

            // order controls
            const upBtn = document.createElement('button');
            upBtn.type = 'button';
            upBtn.textContent = '↑';
            upBtn.onclick = function () {
                if (index <= 0) return;
                const tmp = markers[index - 1];
                markers[index - 1] = markers[index];
                markers[index] = tmp;
                redrawMarkers();
                redrawMarkerList();
                updatePositionsInput();
            };
            li.appendChild(upBtn);

            const downBtn = document.createElement('button');
            downBtn.type = 'button';
            downBtn.textContent = '↓';
            downBtn.onclick = function () {
                if (index >= markers.length - 1) return;
                const tmp = markers[index + 1];
                markers[index + 1] = markers[index];
                markers[index] = tmp;
                redrawMarkers();
                redrawMarkerList();
                updatePositionsInput();
            };
            li.appendChild(downBtn);

            const delBtn = document.createElement('button');
            delBtn.type = 'button';
            delBtn.textContent = '✕';
            delBtn.onclick = function () {
                markers = markers.filter(m => m.id !== marker.id);
                redrawMarkers();
                redrawMarkerList();
                updatePositionsInput();
            };
            li.appendChild(delBtn);

            markerList.appendChild(li);
        });
    }

    // Add marker on image click
    img.addEventListener('click', function (e) {
        if (draggingMarker) return; // ignore if we were dragging

        const rect = img.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        const rx = x / rect.width;
        const ry = y / rect.height;

        const marker = {
            id: markerIdCounter++,
            rx: rx,
            ry: ry,
            delay: Number(DEFAULT_DELAY)
        };
        markers.push(marker);
        redrawMarkers();
        redrawMarkerList();
        updatePositionsInput();
    });

    // dragging
    document.addEventListener('mousemove', function (e) {
        if (!draggingMarker) return;

        const rect = img.getBoundingClientRect();
        let x = e.clientX - rect.left;
        let y = e.clientY - rect.top;

        x = Math.max(0, Math.min(rect.width, x));
        y = Math.max(0, Math.min(rect.height, y));

        draggingMarker.rx = x / rect.width;
        draggingMarker.ry = y / rect.height;

        redrawMarkers();
        updatePositionsInput();
    });

    document.addEventListener('mouseup', function () {
        draggingMarker = null;
    });

    // initial draw
    redrawMarkers();
    redrawMarkerList();
    updatePositionsInput();
})();
