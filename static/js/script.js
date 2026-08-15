// Search Logic (only runs on pages that have #search-input, e.g. main.html)
const searchInput = document.getElementById('search-input');
const searchResults = document.getElementById('search-results');

function debounce(fn, delay) {
    let timer = null;
    return (...args) => {
        clearTimeout(timer);
        timer = setTimeout(() => fn(...args), delay);
    };
}

function renderTiles(items) {
    searchResults.innerHTML = ''; // clear previous results

    if (items.length === 0) {
        const empty = document.createElement('p');
        empty.style.cssText = 'text-align:center; color:#555; width:100%; margin-top:10px;';
        empty.textContent = searchInput.value.trim() ? 'No matches found.' : '';
        searchResults.appendChild(empty);
        return;
    }

    items.forEach(item => {
        const tile = document.createElement('div');
        tile.className = 'tile';

        const name = document.createElement('h3');
        name.className = 'tile-name';
        name.textContent = item.generic_name; // textContent, not innerHTML -> XSS-safe

        const desc = document.createElement('p');
        desc.className = 'tile-desc';
        desc.textContent = item.unit_size || '';

        const meta = document.createElement('div');
        meta.className = 'tile-meta';

        const price = document.createElement('span');
        price.className = 'tile-price';
        price.textContent = item.mrp != null ? `₹${item.mrp}` : '';

        const store = document.createElement('span');
        store.className = 'tile-store';
        store.textContent = item.group_name || '';

        meta.appendChild(price);
        meta.appendChild(store);

        tile.appendChild(name);
        tile.appendChild(desc);
        tile.appendChild(meta);
        searchResults.appendChild(tile);
    });
}

async function runSearch(query) {
    if (!query.trim()) {
        searchResults.innerHTML = '';
        return;
    }
    try {
        const res = await fetch(`/search?q=${encodeURIComponent(query)}`);
        if (!res.ok) throw new Error('Search request failed');
        const items = await res.json();
        renderTiles(items);
    } catch (err) {
        console.error(err);
        searchResults.innerHTML = '<p style="text-align:center; color:#FF5252;">Something went wrong.</p>';
    }
}

if (searchInput && searchResults) {
    const debouncedSearch = debounce(() => runSearch(searchInput.value), 300);
    searchInput.addEventListener('input', debouncedSearch);
}

// Upload Logic (only runs on pages that have these elements, e.g. main.html)
const uploadTrigger = document.getElementById('upload-trigger');
const fileInput = document.getElementById('file-input');
const previewContainer = document.getElementById('preview-container');
const previewImg = document.getElementById('preview-img');
const uploadCard = document.getElementById('upload-section');

if (uploadTrigger && fileInput) {
    uploadTrigger.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', function () {
        const file = this.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function (e) {
                previewImg.src = e.target.result;
                previewContainer.style.display = 'block';
                // Enlarge the card slightly for visual feedback
                uploadCard.style.transform = 'scale(1.05)';
                uploadCard.style.transition = '0.3s';
            };
            reader.readAsDataURL(file);
        }
    });
}
