document.addEventListener('DOMContentLoaded', () => {
    const searchBtn = document.getElementById('searchBtn');
    const movieInput = document.getElementById('movieInput');
    const resultsSection = document.getElementById('resultsSection');
    const loader = document.getElementById('loader');

    const fetchRecommendations = async (title) => {
        if (!title) return;

        // Reset UI
        resultsSection.innerHTML = '';
        resultsSection.classList.remove('visible');
        loader.classList.remove('hidden');

        try {
            const response = await fetch(`/api/recommend?title=${encodeURIComponent(title)}`);
            if (!response.ok) {
                if (response.status === 404) throw new Error('Movie not found in our 1M database.');
                if (response.status === 503) throw new Error('System is still initializing. Please wait 10 seconds.');
                throw new Error('Something went wrong.');
            }

            const data = await response.json();
            displayResults(data.recommendations, data.target);
        } catch (error) {
            resultsSection.innerHTML = `<div class="glass-card error-msg" style="grid-column: 1/-1; color: #ff4d4d; padding: 20px;">${error.message}</div>`;
            resultsSection.classList.add('visible');
        } finally {
            loader.classList.add('hidden');
        }
    };

    const displayResults = (movies, targetTitle) => {
        resultsSection.innerHTML = `
            <div style="grid-column: 1/-1; margin-bottom: 20px;">
                <h2 style="font-weight: 300;">Showing matches for <span style="color: var(--primary); font-weight: 600;">${targetTitle}</span></h3>
            </div>
        `;

        movies.forEach((movie, index) => {
            const rawGenres = movie.genres || "";
            const genres = String(rawGenres).replace('[', '').replace(']', '').replace(/'/g, '').replace(/,/g, ' •');
            const card = document.createElement('div');
            card.className = 'glass-card movie-card';
            card.style.transitionDelay = `${index * 0.1}s`;
            
            card.innerHTML = `
                <p class="genre-list">${genres}</p>
                <h3>${movie.title}</h3>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: auto;">
                    <span class="rating">★ ${movie.rating || 'N/A'}</span>
                    <span style="font-size: 0.7rem; opacity: 0.5;">RELEVANT</span>
                </div>
            `;
            resultsSection.appendChild(card);
        });

        // Trigger animation
        setTimeout(() => resultsSection.classList.add('visible'), 50);
    };

    searchBtn.addEventListener('click', () => fetchRecommendations(movieInput.value));
    
    movieInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') fetchRecommendations(movieInput.value);
    });
});
