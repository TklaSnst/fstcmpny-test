// Функции для работы с аутентификацией

function getCookie(name) {
    const value = `; ${document.cookie}`;
    const parts = value.split(`; ${name}=`);
    if (parts.length === 2) return parts.pop().split(';').shift();
    return null;
}

function setCookie(name, value, maxAge) {
    document.cookie = `${name}=${value}; path=/; max-age=${maxAge}; SameSite=Strict`;
}

function clearAuthCookies() {
    document.cookie = 'access_token=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT';
    document.cookie = 'refresh_token=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT';
}

function redirectToLogin() {
    clearAuthCookies();
    window.location.href = '/transactions/user/login/';
}

async function refreshAccessToken() {
    const refreshToken = getCookie('refresh_token');
    if (!refreshToken) {
        redirectToLogin();
        return null;
    }

    try {
        const response = await fetch('/transactions/user/refresh/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify({ refresh: refreshToken })
        });

        if (response.ok) {
            const data = await response.json();
            setCookie('access_token', data.access, 3600); // 1 час
            return data.access;
        } else {
            redirectToLogin();
            return null;
        }
    } catch (error) {
        redirectToLogin();
        return null;
    }
}

async function makeAuthenticatedRequest(url, options = {}) {
    let accessToken = getCookie('access_token');
    
    if (!accessToken) {
        accessToken = await refreshAccessToken();
        if (!accessToken) return null;
    }

    const headers = {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest',
        'Authorization': `Bearer ${accessToken}`,
        ...options.headers
    };

    const response = await fetch(url, {
        ...options,
        headers
    });

    if (response.status === 401) {
        // Попробуем обновить токен и повторить запрос
        accessToken = await refreshAccessToken();
        if (accessToken) {
            headers['Authorization'] = `Bearer ${accessToken}`;
            return await fetch(url, {
                ...options,
                headers
            });
        }
        return null;
    }

    return response;
} 