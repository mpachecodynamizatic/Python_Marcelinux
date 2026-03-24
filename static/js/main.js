// Cargar usuarios al cargar la página
document.addEventListener('DOMContentLoaded', () => {
    loadUsers();

    // Manejar el formulario de agregar usuario
    document.getElementById('add-user-form').addEventListener('submit', addUser);
});

// Cargar lista de usuarios
async function loadUsers() {
    try {
        const response = await fetch('/api/users');
        const users = await response.json();

        const usersList = document.getElementById('users-list');
        usersList.innerHTML = '';

        if (users.length === 0) {
            usersList.innerHTML = '<p>No hay usuarios registrados.</p>';
            return;
        }

        users.forEach(user => {
            const userDiv = document.createElement('div');
            userDiv.className = 'user-item';
            userDiv.innerHTML = `
                <div>
                    <strong>${user.username}</strong> - ${user.email}
                    <br><small>Creado: ${new Date(user.created_at).toLocaleString()}</small>
                </div>
                <button class="delete-btn" onclick="deleteUser^(${user.id}^)">Eliminar</button>
            `;
            usersList.appendChild(userDiv);
        });
    } catch (error) {
        console.error('Error al cargar usuarios:', error);
    }
}

// Agregar nuevo usuario
async function addUser(e) {
    e.preventDefault();

    const username = document.getElementById('username').value;
    const email = document.getElementById('email').value;

    try {
        const response = await fetch('/api/users', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, email })
        });

        if (response.ok) {
            document.getElementById('add-user-form').reset();
            loadUsers();
        } else {
            alert('Error al agregar usuario');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error al agregar usuario');
    }
}

// Eliminar usuario
async function deleteUser(userId) {
    if (confirm('¿Estás seguro de eliminar este usuario?')) {
        return;
    }

    try {
        const response = await fetch(`/api/users/${userId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadUsers();
        } else {
            alert('Error al eliminar usuario');
        }
    } catch (error) {
        console.error('Error:', error);
        alert('Error al eliminar usuario');
    }
}
