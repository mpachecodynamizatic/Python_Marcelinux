/**
 * Movies Management - Main JS Module
 * Handles content loading, searching, and library management
 */

// ===== CONFIGURATION =====
const API_BASE = '/api';
const PLACEHOLDER_IMAGE = 'https://via.placeholder.com/300x450/6c757d/ffffff?text=Sin+Imagen';

// Global filter, sort, and search state
let currentFilter = 'all';
let allPendingContent = [];
let allWatchedContent = [];
let pendingFilter = 'all';
let watchedFilter = 'all';
let pendingSort = 'date';
let watchedSort = 'date';
let pendingSearch = '';
let watchedSearch = '';
let pendingPlatform = '';
let watchedPlatform = '';

// ===== DISCOVER/TRENDING =====

/**
 * Load recommendations
 */
async function loadRecommendations() {
    try {
        const response = await fetch(`${API_BASE}/discover/recommendations`);
        const results = await response.json();

        const container = document.getElementById('recommendations-list');
        container.innerHTML = '';

        if (!results || results.length === 0) {
            container.innerHTML = `
                <div class="col-12 text-center py-5 text-muted">
                    <i class="bi bi-lightbulb display-1 opacity-25"></i>
                    <p class="mt-3">Mira más contenido para recibir recomendaciones personalizadas</p>
                    <a href="${window.location.origin}?tab=pending" class="btn btn-primary">
                        <i class="bi bi-eye"></i> Ver Pendientes
                    </a>
                </div>
            `;
            return;
        }

        results.forEach(item => renderTrendingCard(item, container));

    } catch (error) {
        console.error('Error loading recommendations:', error);
        const container = document.getElementById('recommendations-list');
        container.innerHTML = `
            <div class="col-12 text-center py-5 text-danger">
                <i class="bi bi-exclamation-triangle display-1"></i>
                <p class="mt-3">Error al cargar recomendaciones</p>
            </div>
        `;
    }
}

/**
 * Load trending content
 */
async function loadTrending(mediaType = 'all', button = null) {
    try {
        // Update button states
        if (button) {
            document.querySelectorAll('[data-trending-filter]').forEach(btn => {
                btn.classList.remove('active', 'btn-light');
                btn.classList.add('btn-outline-light');
            });
            button.classList.remove('btn-outline-light');
            button.classList.add('active', 'btn-light');
        }

        const response = await fetch(`${API_BASE}/discover/trending?type=${mediaType}&window=week`);
        const results = await response.json();

        const container = document.getElementById('trending-list');
        container.innerHTML = '';

        if (!results || results.length === 0) {
            container.innerHTML = `
                <div class="col-12 text-center py-5 text-light">
                    <i class="bi bi-inbox display-1 opacity-50"></i>
                    <p class="mt-3">No se encontraron novedades</p>
                </div>
            `;
            return;
        }

        results.forEach(item => renderTrendingCard(item, container));

    } catch (error) {
        console.error('Error loading trending:', error);
        showError('No se pudieron cargar las novedades');
    }
}

/**
 * Render a trending card
 */
function renderTrendingCard(item, container) {
    const template = document.getElementById('trending-card-template');
    if (!template) return;

    const clone = template.content.cloneNode(true);

    // Fill data
    const img = clone.querySelector('[data-poster]');
    img.src = item.poster_url || PLACEHOLDER_IMAGE;
    img.alt = item.title;
    img.onerror = function() { this.src = PLACEHOLDER_IMAGE; };

    clone.querySelector('[data-title]').textContent = item.title;
    clone.querySelector('[data-year]').textContent = item.year || 'N/A';

    // Rating badge
    const ratingBadge = clone.querySelector('[data-rating]');
    if (item.rating) {
        ratingBadge.textContent = `★ ${item.rating.toFixed(1)}`;
        ratingBadge.style.display = 'block';
    }

    // Type badge
    const typeBadge = clone.querySelector('[data-type-badge]');
    if (item.media_type === 'movie') {
        typeBadge.innerHTML = '<i class="bi bi-camera-reels"></i>';
        typeBadge.className = 'type-badge bg-primary';
    } else if (item.media_type === 'tv') {
        typeBadge.innerHTML = '<i class="bi bi-tv"></i>';
        typeBadge.className = 'type-badge bg-info';
    }

    // Detail link (button)
    const detailLink = clone.querySelector('[data-detail]');
    detailLink.href = `/detail/${item.id}/${item.media_type}`;

    // Detail link (image)
    const imageLink = clone.querySelector('[data-detail-link]');
    if (imageLink) {
        imageLink.href = `/detail/${item.id}/${item.media_type}`;
    }

    // Add button
    const addBtn = clone.querySelector('[data-add]');
    if (addBtn) {
        addBtn.onclick = async (e) => {
            e.preventDefault();
            await addFromTrending(item);
        };
    }

    container.appendChild(clone);
}

/**
 * Add content from trending/recommendations to library
 */
async function addFromTrending(item) {
    try {
        // First, get full details including streaming sources
        const detailResponse = await fetch(`${API_BASE}/detail/${item.id}/${item.media_type}`);

        let providerSummary = null;
        if (detailResponse.ok) {
            const details = await detailResponse.json();

            // Extract streaming providers
            if (details.streaming_sources && details.streaming_sources.length > 0) {
                const uniqueProviders = [...new Set(
                    details.streaming_sources.map(s => s.name).filter(Boolean)
                )];
                providerSummary = JSON.stringify(
                    uniqueProviders.slice(0, 5).map(name => ({ name }))
                );
            }
        }

        const data = {
            external_id: String(item.id),
            media_type: item.media_type,
            title: item.title,
            poster_url: item.poster_url,
            year: item.year,
            overview: item.overview ? item.overview.substring(0, 200) : '',
            rating: item.rating,
            genre: '', // No tenemos género en trending
            provider_summary: providerSummary
        };

        const response = await fetch(`${API_BASE}/content`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (response.status === 409) {
            showError('Este contenido ya está en tu biblioteca');
            return;
        }

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Error al agregar');
        }

        showSuccess(`✓ "${item.title}" agregado a Pendientes`);

        // Reload libraries if they're visible
        if (document.getElementById('pending-section').style.display !== 'none') {
            loadContent('pending');
        }
        if (document.getElementById('recommendations-section').style.display !== 'none') {
            loadRecommendations();
        }

    } catch (error) {
        console.error('Error adding from trending:', error);
        showError(error.message || 'No se pudo agregar el contenido');
    }
}

/**
 * Filter library content
 */
function filterLibrary(section, mediaType, button) {
    // Update button states
    const btnGroup = button.parentElement;
    btnGroup.querySelectorAll('.btn').forEach(btn => {
        btn.classList.remove('active');
    });
    button.classList.add('active');

    // Update filter state
    if (section === 'pending') {
        pendingFilter = mediaType;
    } else {
        watchedFilter = mediaType;
    }

    // Re-render the section
    renderFilteredLibrary(section);
}

/**
 * Sort library content
 */
function sortLibrary(section, sortType) {
    // Update sort state
    if (section === 'pending') {
        pendingSort = sortType;
    } else {
        watchedSort = sortType;
    }

    // Re-render with new sort
    renderFilteredLibrary(section);
}

/**
 * Search library content
 */
function searchLibrary(section, query) {
    // Update search state
    if (section === 'pending') {
        pendingSearch = query.toLowerCase().trim();
    } else {
        watchedSearch = query.toLowerCase().trim();
    }

    // Re-render with search applied
    renderFilteredLibrary(section);
}

/**
 * Filter library by streaming platform
 */
function filterByPlatform(section, platform) {
    // Update platform filter state
    if (section === 'pending') {
        pendingPlatform = platform;
    } else {
        watchedPlatform = platform;
    }

    // Re-render with platform filter applied
    renderFilteredLibrary(section);
}

/**
 * Render filtered library content
 */
function renderFilteredLibrary(section) {
    const allContent = section === 'pending' ? allPendingContent : allWatchedContent;
    const filter = section === 'pending' ? pendingFilter : watchedFilter;
    const sortType = section === 'pending' ? pendingSort : watchedSort;
    const searchQuery = section === 'pending' ? pendingSearch : watchedSearch;
    const platformFilter = section === 'pending' ? pendingPlatform : watchedPlatform;
    const listElement = document.getElementById(`${section}-list`);
    const countElement = document.getElementById(`${section}-count`);

    // Filter by media type
    let filteredContent = allContent;
    if (filter !== 'all') {
        filteredContent = allContent.filter(c => c.media_type === filter);
    }

    // Filter by search query
    if (searchQuery) {
        filteredContent = filteredContent.filter(c =>
            c.title.toLowerCase().includes(searchQuery)
        );
    }

    // Filter by streaming platform
    if (platformFilter) {
        filteredContent = filteredContent.filter(c => {
            if (!c.provider_summary) return false;
            try {
                const providers = JSON.parse(c.provider_summary);

                // Normalize platform names for comparison
                const normalizePlatform = (name) => {
                    return name.toLowerCase()
                        .replace(/\s+/g, '')  // Remove spaces
                        .replace(/\+/g, '')   // Remove +
                        .trim();
                };

                const normalizedFilter = normalizePlatform(platformFilter);

                // Check if the platform exists in any of the provider names
                return providers.some(provider => {
                    const providerName = provider.name || provider;
                    if (typeof providerName !== 'string') return false;

                    const normalizedProvider = normalizePlatform(providerName);

                    // Check for exact match or partial match
                    return normalizedProvider.includes(normalizedFilter) ||
                           normalizedFilter.includes(normalizedProvider);
                });
            } catch (e) {
                console.error('Error filtering by platform:', e);
                return false;
            }
        });
    }

    // Sort content
    filteredContent = [...filteredContent].sort((a, b) => {
        switch (sortType) {
            case 'title':
                return a.title.localeCompare(b.title);
            case 'year':
                return (b.year || 0) - (a.year || 0);
            case 'rating':
                return (b.personal_rating || 0) - (a.personal_rating || 0);
            case 'date':
            default:
                // Sort by added_at descending (newest first)
                return new Date(b.added_at) - new Date(a.added_at);
        }
    });

    // Update counter
    if (countElement) {
        countElement.textContent = filteredContent.length;
    }

    // Clear and render
    if (listElement) {
        listElement.innerHTML = '';

        if (filteredContent.length === 0) {
            if (searchQuery) {
                listElement.innerHTML = `
                    <div class="col-12 text-center py-5 text-muted">
                        <i class="bi bi-search display-1 opacity-25"></i>
                        <p class="mt-3">No se encontraron resultados para "${searchQuery}"</p>
                    </div>
                `;
            } else {
                renderEmptyState(listElement);
            }
        } else {
            filteredContent.forEach(content => renderContentCard(content, listElement, section));
        }
    }
}

// ===== LIBRARY MANAGEMENT =====

/**
 * Load content by status (pending or watched)
 */
async function loadContent(status) {
    try {
        const response = await fetch(`${API_BASE}/content?status=${status}`);
        const contents = await response.json();

        // Store all content for filtering
        if (status === 'pending') {
            allPendingContent = contents;
        } else {
            allWatchedContent = contents;
        }

        // Apply current filter
        renderFilteredLibrary(status);
    } catch (error) {
        console.error(`Error loading ${status} content:`, error);
        showError(`No se pudo cargar el contenido`);
    }
}

/**
 * Render a content card
 */
function renderContentCard(content, container, status) {
    const template = document.getElementById('content-card-template');
    if (!template) return;

    const clone = template.content.cloneNode(true);

    // Set media type for filtering
    const cardDiv = clone.querySelector('.content-card');
    cardDiv.setAttribute('data-media-type', content.media_type || '');

    // Fill data
    const img = clone.querySelector('[data-poster]');
    img.src = content.poster_url || PLACEHOLDER_IMAGE;
    img.alt = content.title;
    img.onerror = function() { this.src = PLACEHOLDER_IMAGE; };

    clone.querySelector('[data-title]').textContent = content.title;

    // Year and personal rating
    const yearElement = clone.querySelector('[data-year]');
    let yearText = content.year || 'N/A';

    // Add personal rating stars if available
    if (content.personal_rating && content.personal_rating > 0) {
        const stars = '⭐'.repeat(Math.round(content.personal_rating));
        yearText += ` ${stars}`;
    }

    yearElement.textContent = yearText;

    // Media type badge
    const typeBadge = clone.querySelector('[data-type-badge]');
    if (content.media_type === 'movie') {
        typeBadge.innerHTML = '<i class="bi bi-camera-reels"></i> Film';
    } else if (content.media_type === 'tv') {
        typeBadge.innerHTML = '<i class="bi bi-tv"></i> Serie';
    }

    // Streaming platforms
    const streamingContainer = clone.querySelector('[data-streaming]');
    if (content.provider_summary) {
        try {
            const providers = typeof content.provider_summary === 'string'
                ? JSON.parse(content.provider_summary)
                : content.provider_summary;

            if (providers && providers.length > 0) {
                // Show up to 3 providers
                providers.slice(0, 3).forEach(provider => {
                    const badge = document.createElement('span');
                    badge.className = 'badge bg-info text-dark';
                    badge.style.fontSize = '0.55rem';
                    badge.textContent = provider.name || provider;
                    streamingContainer.appendChild(badge);
                });

                // Show "+X more" if there are more
                if (providers.length > 3) {
                    const moreBadge = document.createElement('span');
                    moreBadge.className = 'badge bg-secondary';
                    moreBadge.style.fontSize = '0.55rem';
                    moreBadge.textContent = `+${providers.length - 3}`;
                    streamingContainer.appendChild(moreBadge);
                }
            }
        } catch (e) {
            console.error('Error parsing provider_summary:', e);
        }
    }

    // Set links and actions
    const detailLink = clone.querySelector('[data-detail]');
    detailLink.href = `/detail/${content.external_id}/${content.media_type}`;

    // Detail link (image)
    const imageLink = clone.querySelector('[data-detail-link]');
    if (imageLink) {
        imageLink.href = `/detail/${content.external_id}/${content.media_type}`;
    }

    const actionBtn = clone.querySelector('[data-action]');
    if (status === 'pending') {
        actionBtn.innerHTML = '<i class="bi bi-check"></i>';
        actionBtn.title = 'Marcar como vista';
        actionBtn.onclick = (e) => {
            e.preventDefault();
            markAsWatched(content.id);
        };
    } else {
        actionBtn.innerHTML = '<i class="bi bi-arrow-counterclockwise"></i>';
        actionBtn.title = 'Mover a pendientes';
        actionBtn.onclick = (e) => {
            e.preventDefault();
            markAsPending(content.id);
        };
    }

    const deleteBtn = clone.querySelector('[data-delete]');
    deleteBtn.onclick = (e) => {
        e.preventDefault();
        deleteContent(content.id);
    };

    container.appendChild(clone);
}

/**
 * Mark content as watched
 */
async function markAsWatched(id) {
    try {
        const response = await fetch(`${API_BASE}/content/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: 'watched' })
        });

        if (response.ok) {
            loadContent('pending');
            loadContent('watched');
            showSuccess('✓ Marcado como vista');
        } else {
            const data = await response.json();
            showError(data.error || 'Error al actualizar');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error al actualizar');
    }
}

/**
 * Mark content as pending
 */
async function markAsPending(id) {
    try {
        const response = await fetch(`${API_BASE}/content/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: 'pending' })
        });

        if (response.ok) {
            loadContent('pending');
            loadContent('watched');
            showSuccess('✓ Movido a pendientes');
        } else {
            const data = await response.json();
            showError(data.error || 'Error al actualizar');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error al actualizar');
    }
}

/**
 * Delete content from library
 */
async function deleteContent(id) {
    if (!confirm('¿Eliminar este contenido de la biblioteca?')) return;

    try {
        const response = await fetch(`${API_BASE}/content/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadContent('pending');
            loadContent('watched');
            showSuccess('✓ Eliminado correctamente');
            // Redirect to home if on detail page
            if (window.location.pathname.startsWith('/detail/')) {
                window.location.href = '/';
            }
        } else {
            showError('Error al eliminar');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error al eliminar');
    }
}

// ===== SEARCH FUNCTIONALITY =====

/**
 * Search by title
 */
async function searchByTitle(query, mediaType = '') {
    showLoading(true);

    try {
        const params = new URLSearchParams({ q: query });
        if (mediaType) params.append('type', mediaType);

        const response = await fetch(`${API_BASE}/search/title?${params}`);
        const results = await response.json();

        if (response.ok) {
            renderSearchResults(results);
        } else {
            showError(results.error || 'Error en la búsqueda');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error en la búsqueda');
    } finally {
        showLoading(false);
    }
}

/**
 * Search by person (actor)
 */
async function searchByPerson(name) {
    showLoading(true);

    try {
        const response = await fetch(`${API_BASE}/search/person?q=${encodeURIComponent(name)}`);
        const data = await response.json();

        if (response.ok) {
            renderPersonResults(data);
        } else {
            showError(data.error || 'Error en la búsqueda');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error en la búsqueda');
    } finally {
        showLoading(false);
    }
}

/**
 * Render search results
 */
function renderSearchResults(results) {
    const container = document.getElementById('results');
    if (!container) return;

    container.innerHTML = '';

    if (!results || results.length === 0) {
        container.innerHTML = `
            <div class="alert alert-info">
                <i class="bi bi-info-circle"></i> No se encontraron resultados
            </div>
        `;
        return;
    }

    results.forEach(item => {
        const card = document.createElement('div');
        card.className = 'card mb-3';
        card.innerHTML = `
            <div class="row g-0">
                <div class="col-4 col-md-2">
                    <img src="${item.poster_url || PLACEHOLDER_IMAGE}"
                         class="img-fluid rounded-start h-100"
                         alt="${item.title}"
                         style="object-fit: cover;"
                         onerror="this.src='${PLACEHOLDER_IMAGE}'">
                </div>
                <div class="col-8 col-md-10">
                    <div class="card-body">
                        <h5 class="card-title">${item.title}</h5>
                        <p class="card-text">
                            <small class="text-muted">
                                ${item.year || 'N/A'} •
                                <span class="badge bg-secondary">${item.media_type === 'movie' ? 'Película' : 'Serie'}</span>
                            </small>
                        </p>
                        ${item.overview ? `<p class="card-text small">${item.overview}</p>` : ''}
                        <div class="btn-group" role="group">
                            <a href="/detail/${item.id}/${item.media_type}"
                               class="btn btn-sm btn-outline-primary">
                                <i class="bi bi-eye"></i> Ver Detalle
                            </a>
                            <button class="btn btn-sm btn-success"
                                    onclick="addToLibraryFromSearch('${item.id}', '${item.media_type}', '${item.title.replace(/'/g, "\\'")}', '${item.poster_url || ''}', ${item.year || 'null'}, '${(item.overview || '').replace(/'/g, "\\'")}')">
                                <i class="bi bi-plus"></i> Añadir
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(card);
    });
}

/**
 * Render person search results
 */
function renderPersonResults(data) {
    const container = document.getElementById('results');
    if (!container) return;

    container.innerHTML = '';

    if (!data || !data.results || data.results.length === 0) {
        container.innerHTML = `
            <div class="alert alert-info">
                <i class="bi bi-info-circle"></i> No se encontraron personas
            </div>
        `;
        return;
    }

    data.results.forEach(person => {
        const personCard = document.createElement('div');
        personCard.className = 'card mb-4';
        personCard.innerHTML = `
            <div class="card-header">
                <h5><i class="bi bi-person-circle"></i> ${person.name}</h5>
            </div>
            <div class="card-body">
                <div class="row g-3" id="person-${person.id}-works">
                </div>
            </div>
        `;
        container.appendChild(personCard);

        // Render known_for works
        const worksContainer = personCard.querySelector(`#person-${person.id}-works`);
        if (person.known_for && person.known_for.length > 0) {
            person.known_for.forEach(work => {
                const workCard = document.createElement('div');
                workCard.className = 'col-6 col-sm-4 col-md-3 col-lg-2';
                workCard.innerHTML = `
                    <div class="card h-100">
                        <img src="${work.poster_url || PLACEHOLDER_IMAGE}"
                             class="card-img-top" alt="${work.title}"
                             onerror="this.src='${PLACEHOLDER_IMAGE}'">
                        <div class="card-body p-2">
                            <h6 class="card-title small text-truncate">${work.title}</h6>
                            <p class="card-text text-muted small">${work.year || 'N/A'}</p>
                            <a href="/detail/${work.id}/${work.media_type}"
                               class="btn btn-sm btn-outline-primary w-100">
                                <i class="bi bi-eye"></i> Ver
                            </a>
                        </div>
                    </div>
                `;
                worksContainer.appendChild(workCard);
            });
        }
    });
}

/**
 * Add content to library from search results
 */
async function addToLibraryFromSearch(externalId, mediaType, title, posterUrl, year, overview) {
    await addToLibrary(externalId, mediaType, {
        external_id: externalId,
        media_type: mediaType,
        title: title,
        poster_url: posterUrl,
        year: year,
        overview: overview
    });
}

/**
 * Add content to library
 */
async function addToLibrary(externalId, mediaType, data = null) {
    try {
        // If no data provided, fetch from API
        if (!data) {
            const detailResponse = await fetch(`${API_BASE}/detail/${externalId}/${mediaType}`);
            if (!detailResponse.ok) {
                showError('No se pudo obtener información del contenido');
                return;
            }
            const details = await detailResponse.json();

            // Extract streaming providers
            let providerSummary = null;
            if (details.streaming_sources && details.streaming_sources.length > 0) {
                // Store unique provider names
                const uniqueProviders = [...new Set(
                    details.streaming_sources.map(s => s.name).filter(Boolean)
                )];
                providerSummary = JSON.stringify(
                    uniqueProviders.slice(0, 5).map(name => ({ name }))
                );
            }

            data = {
                external_id: externalId,
                media_type: mediaType,
                title: details.title,
                poster_url: details.poster_url,
                year: details.year,
                overview: details.overview,
                rating: details.rating,
                genre: details.genres,
                provider_summary: providerSummary
            };
        }

        // Add to library
        const response = await fetch(`${API_BASE}/content`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            showSuccess('✓ Añadido a Pendientes');
            // Reload page if on detail page
            if (window.location.pathname.startsWith('/detail/')) {
                setTimeout(() => window.location.reload(), 1000);
            }
        } else if (response.status === 409) {
            showError('Ya está en tu biblioteca');
        } else {
            const result = await response.json();
            showError(result.error || 'Error al añadir');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Error al añadir');
    }
}

// ===== UTILITY FUNCTIONS =====

/**
 * Show/hide loading spinner
 */
function showLoading(show) {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.classList.toggle('d-none', !show);
    }
}

/**
 * Show success message
 */
function showSuccess(message) {
    // Create toast notification
    const toast = document.createElement('div');
    toast.className = 'toast-notification success';
    toast.innerHTML = `<i class="bi bi-check-circle-fill"></i> ${message}`;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('show');
    }, 10);

    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/**
 * Show error message
 */
function showError(message) {
    // Create toast notification
    const toast = document.createElement('div');
    toast.className = 'toast-notification error';
    toast.innerHTML = `<i class="bi bi-exclamation-circle-fill"></i> ${message}`;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('show');
    }, 10);

    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/**
 * Render empty state
 */
function renderEmptyState(container) {
    const template = document.getElementById('empty-state-template');
    if (template) {
        container.appendChild(template.content.cloneNode(true));
    }
}

// Function removed - now using filterLibrary() instead
