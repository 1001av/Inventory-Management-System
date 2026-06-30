import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { requiresGuest: true },
  },
  {
    path: '/',
    component: () => import('@/views/AppLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '',          name: 'dashboard',    component: () => import('@/views/DashboardView.vue') },
      { path: 'products',  name: 'products',     component: () => import('@/views/ProductsView.vue') },
      { path: 'transactions', name: 'transactions', component: () => import('@/views/TransactionsView.vue') },
      { path: 'suppliers', name: 'suppliers',    component: () => import('@/views/SuppliersView.vue') },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// ── Navigation guard ───────────────────────────────────────────────────────────
router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isAuthenticated) return { name: 'login' }
  if (to.meta.requiresGuest && auth.isAuthenticated)  return { name: 'dashboard' }
})

export default router