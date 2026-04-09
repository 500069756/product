document.addEventListener('DOMContentLoaded', () => {
    const locSelect = document.getElementById('location');
    const form = document.getElementById('recommendation-form');
    const submitBtn = document.getElementById('submit-btn');
    const loader = document.getElementById('results-loader');
    const summaryBox = document.getElementById('results-summary');
    const grid = document.getElementById('results-grid');

    // Fetch localities
    fetch('/api/v1/localities')
        .then(res => res.json())
        .then(data => {
            locSelect.innerHTML = '';
            if (data.localities && data.localities.length > 0) {
                const searchParams = new URLSearchParams(window.location.search);
                const defaultLoc = searchParams.get('location') || '';
                
                let defaultOption = document.createElement('option');
                defaultOption.value = "";
                defaultOption.text = "Select a locality...";
                defaultOption.disabled = true;
                if(!defaultLoc) defaultOption.selected = true;
                locSelect.appendChild(defaultOption);

                data.localities.forEach(loc => {
                    const option = document.createElement('option');
                    option.value = loc;
                    option.text = loc;
                    locSelect.appendChild(option);
                    if(loc === defaultLoc) option.selected = true;
                });
            } else {
                locSelect.innerHTML = '<option value="">No localities found</option>';
            }
        })
        .catch(err => {
            console.error('Failed to load localities:', err);
            locSelect.innerHTML = '<option value="">Error loading localities</option>';
        });

    // Handle form submit
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // UI state
        submitBtn.disabled = true;
        submitBtn.textContent = 'Searching...';
        loader.classList.remove('hidden');
        summaryBox.classList.add('hidden');
        grid.innerHTML = '';

        const formData = new FormData(form);
        const rawLoc = formData.get('location');
        const rawCuisine = formData.get('cuisine');
        
        let cuisines = rawCuisine ? rawCuisine.split(',').map(s => s.trim()).filter(s => s.length > 0) : [];
        if (cuisines.length === 0) cuisines = ['Any'];

        const payload = {
            location: rawLoc === null ? "" : rawLoc,
            budget_max_inr: parseFloat(formData.get('budget_max_inr')),
            cuisine: cuisines,
            min_rating: parseFloat(formData.get('min_rating')),
            extras: formData.get('extras') || null
        };

        try {
            const res = await fetch('/api/v1/recommend', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (!res.ok) {
                const errData = await res.json();
                console.error(errData);
                throw new Error(errData.detail ? JSON.stringify(errData.detail) : 'Failed to fetch recommendations');
            }

            const data = await res.json();
            renderResults(data);

        } catch (error) {
            console.error(error);
            summaryBox.textContent = "Error: " + String(error);
            summaryBox.classList.remove('hidden');
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = 'Get Recommendations';
            loader.classList.add('hidden');
        }
    });

    function renderResults(data) {
        summaryBox.textContent = data.summary || 'Recommendations ready';
        summaryBox.classList.remove('hidden');

        if (!data.items || data.items.length === 0) {
            return;
        }

        data.items.forEach((item, index) => {
            const card = document.createElement('div');
            card.className = 'restaurant-card';
            card.style.animationDelay = `${index * 0.1}s`;

            const tagsHTML = item.cuisines.map(c => `<span class="tag">${c}</span>`).join('');
            
            card.innerHTML = `
                <div class="card-header">
                    <div class="card-title">${item.name || 'Unknown Restaurant'}</div>
                    <div class="card-rank">#${item.rank || (index + 1)}</div>
                </div>
                <div class="card-body">
                    <div class="tag-list">${tagsHTML}</div>
                    <div class="meta-info">
                        <span>📍 ${item.locality || 'Unknown'}</span>
                        <span>💰 ₹${item.cost_for_two || '?'} for two</span>
                        <span class="rating">★ ${item.rating || 'N/A'}</span>
                    </div>
                    ${item.explanation ? `<div class="reasoning">"${item.explanation}"</div>` : ''}
                </div>
            `;
            grid.appendChild(card);
        });
    }
});
