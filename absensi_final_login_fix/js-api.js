class API {
    constructor() {
        this.apiUrl = 'https://[DOMAIN-ANDA]/api';
    }

    async login(pin) {
        try {
            const response = await fetch(`${this.apiUrl}/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ pin })
            });
            const result = await response.json();
            return result;
        } catch (error) {
            return { status: 'error', message: error.message };
        }
    }

    async getAllEmployees() {
        try {
            const response = await fetch(`${this.apiUrl}/employees`);
            const result = await response.json();
            return result;
        } catch (error) {
            return { status: 'error', message: error.message };
        }
    }
}

window.LocalAPI = API;
