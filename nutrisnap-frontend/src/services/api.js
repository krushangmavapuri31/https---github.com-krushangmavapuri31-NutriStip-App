import axios from 'axios';

// In development, Vite proxies /api -> http://localhost:8000
// In production, set VITE_API_URL to your deployed backend URL
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 15000,
});

// Attach JWT access_token to every request automatically
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
}, (error) => Promise.reject(error));

// Handle 401 responses globally — clear tokens and redirect to login
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token');
      localStorage.removeItem('refresh_token');
      // Only redirect if not already on login page
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// ========================
//  Auth Service
// ========================
export const authService = {
  login: async (email, password) => {
    const res = await api.post('/auth/login', { email, password });
    return res.data;
  },
  signup: async (userData) => {
    const res = await api.post('/auth/signup', userData);
    return res.data;
  },
  logout: () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  },
  getCurrentUser: async () => {
    const res = await api.get('/auth/me');
    return res.data;
  },
};

// ========================
//  Subscription Service
// ========================
export const subscriptionService = {
  createRazorpaySubscription: async (planType) => {
    const res = await api.post('/subscriptions/create', { plan_type: planType });
    return res.data;
  },
  getStatus: async () => {
    const res = await api.get('/subscriptions/status');
    return res.data;
  },
  cancel: async (cancelAtCycleEnd = true) => {
    const res = await api.post('/subscriptions/cancel', { cancel_at_cycle_end: cancelAtCycleEnd });
    return res.data;
  },
};

// ========================
//  Food Service
// ========================
export const foodService = {
  searchFoods: async (query) => {
    const res = await api.get(`/foods/search?q=${encodeURIComponent(query)}`);
    return res.data;
  },
  logMeal: async (foodId, mealType, quantity) => {
    const res = await api.post('/food-logs/', { food_id: foodId, meal_type: mealType, quantity });
    return res.data;
  },
  getDailySummary: async (date) => {
    const res = await api.get(`/food-logs/daily-summary?date=${date}`);
    return res.data;
  },
};

export default api;
