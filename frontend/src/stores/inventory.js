import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api/axios'

export const useInventoryStore = defineStore('inventory', () => {
  // ── State ──────────────────────────────────────────────────────────────────
  const products      = ref([])
  const categories    = ref([])
  const suppliers     = ref([])
  const transactions  = ref([])
  const summary       = ref(null)
  const loading       = ref(false)
  const error         = ref(null)
  const pagination    = ref({ count: 0, next: null, previous: null })

  // ── Helpers ────────────────────────────────────────────────────────────────
  function setError(err) {
    error.value = err.response?.data || { detail: 'An unexpected error occurred' }
  }

  // ── Products ───────────────────────────────────────────────────────────────
  async function fetchProducts(params = {}) {
    loading.value = true
    error.value   = null
    try {
      const { data } = await api.get('/products/', { params })
      products.value    = data.results
      pagination.value  = { count: data.count, next: data.next, previous: data.previous }
    } catch (err) { setError(err) }
    finally { loading.value = false }
  }

  async function fetchSummary() {
    try {
      const { data } = await api.get('/products/summary/')
      summary.value = data
    } catch (err) { setError(err) }
  }

  async function createProduct(payload) {
    const { data } = await api.post('/products/', payload)
    products.value.unshift(data)
    return data
  }

  async function updateProduct(id, payload) {
    const { data } = await api.put(`/products/${id}/`, payload)
    const idx = products.value.findIndex((p) => p.id === id)
    if (idx !== -1) products.value[idx] = data
    return data
  }

  async function deleteProduct(id) {
    await api.delete(`/products/${id}/`)
    products.value = products.value.filter((p) => p.id !== id)
  }

  // ── Categories ─────────────────────────────────────────────────────────────
  async function fetchCategories() {
    try {
      const { data } = await api.get('/categories/')
      categories.value = data.results
    } catch (err) { setError(err) }
  }

  // ── Suppliers ──────────────────────────────────────────────────────────────
  async function fetchSuppliers() {
    try {
      const { data } = await api.get('/suppliers/')
      suppliers.value = data.results
    } catch (err) { setError(err) }
  }

  // ── Transactions ───────────────────────────────────────────────────────────
  async function fetchTransactions(params = {}) {
    loading.value = true
    error.value   = null
    try {
      const { data } = await api.get('/transactions/', { params })
      transactions.value = data.results
      pagination.value   = { count: data.count, next: data.next, previous: data.previous }
    } catch (err) { setError(err) }
    finally { loading.value = false }
  }

  async function createTransaction(payload) {
    const { data } = await api.post('/transactions/', payload)
    transactions.value.unshift(data)
    // Refresh summary after every transaction
    await fetchSummary()
    return data
  }

  return {
    products, categories, suppliers, transactions,
    summary, loading, error, pagination,
    fetchProducts, fetchSummary, createProduct, updateProduct, deleteProduct,
    fetchCategories, fetchSuppliers,
    fetchTransactions, createTransaction,
  }
})