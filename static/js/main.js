(function () {
    const container = document.getElementById('screenshot-container');
    const img = document.getElementById('screen');
    const positionsInput = document.getElementById('positions_json');
    const markerList = document.getElementById('marker-list');

    // INITIAL_MARKERS provided from template: [{rx, ry}, ...]
    let markers = INITIAL_MARKERS.map((m, idx) => ({
        id: idx,
        rx: m.rx,
        ry: m.ry
    }));
    let markerIdCounter = markers.length;

    let draggingMarker = null;

    function updatePositionsInput() {
        const payload = markers.map(m => ({ rx: m.rx, ry: m.ry }));
        positionsInput.value = JSON.stringify(payload);
    }

    function createMarkerElement(marker) {
        const div = document.createElement('div');
        div.className = 'marker';
        div.dataset.id = marker.id;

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
        markers.forEach(createMarkerElement);
    }

    function redrawMarkerList() {
        markerList.innerHTML = '';
        markers.forEach((marker, index) => {
            const li = document.createElement('li');
            const label = document.createElement('span');
            label.textContent = 'Marker ' + (index + 1);
            li.appendChild(label);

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

    img.addEventListener('click', function (e) {
        if (draggingMarker) return;

        const rect = img.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;

        const rx = x / rect.width;
        const ry = y / rect.height;

        const marker = { id: markerIdCounter++, rx: rx, ry: ry };
        markers.push(marker);
        redrawMarkers();
        redrawMarkerList();
        updatePositionsInput();
    });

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

    redrawMarkers();
    redrawMarkerList();
    updatePositionsInput();
})();
