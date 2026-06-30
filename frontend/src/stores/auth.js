import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'
import router from '@/router'

export const useAuthStore = defineStore('auth', () => {
  const accessToken  = ref(localStorage.getItem('access_token') || null)
  const refreshToken = ref(localStorage.getItem('refresh_token') || null)
  const user         = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const loading      = ref(false)
  const error        = ref(null)

  const isAuthenticated = computed(() => !!accessToken.value)

  async function login(username, password) {
    loading.value = true
    error.value   = null
    try {
      const { data } = await axios.post(
        'http://127.0.0.1:8000/api/auth/token/',
        { username, password }
      )
      accessToken.value  = data.access
      refreshToken.value = data.refresh

      localStorage.setItem('access_token',  data.access)
      localStorage.setItem('refresh_token', data.refresh)

      // Decode user info from JWT payload (no extra endpoint needed)
      const payload = JSON.parse(atob(data.access.split('.')[1]))
      user.value = { id: payload.user_id }
      localStorage.setItem('user', JSON.stringify(user.value))

      router.push({ name: 'dashboard' })
    } catch (err) {
      error.value = err.response?.data?.detail || 'Invalid credentials'
    } finally {
      loading.value = false
    }
  }

  function logout() {
    accessToken.value  = null
    refreshToken.value = null
    user.value         = null
    localStorage.clear()
    router.push({ name: 'login' })
  }

  return { accessToken, user, loading, error, isAuthenticated, login, logout }
})