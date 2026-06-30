<template>
  <div class="space-y-4">
    <!-- Toolbar -->
    <div class="flex gap-3 items-center justify-between">
      <input
        v-model="search"
        type="text"
        placeholder="Search suppliers..."
        class="flex-1 max-w-sm px-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
        @input="onSearch"
      />
      <button
        @click="openCreate"
        class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold rounded-lg transition-colors"
      >
        + Add Supplier
      </button>
    </div>

    <!-- Table -->
    <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <div v-if="loading" class="p-10 text-center text-gray-400 text-sm">Loading suppliers...</div>

      <div v-else-if="suppliers.length === 0" class="p-10 text-center text-gray-400 text-sm">
        No suppliers found.
      </div>

      <table v-else class="w-full text-sm">
        <thead class="bg-gray-50 border-b border-gray-100">
          <tr>
            <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Supplier</th>
            <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Contact</th>
            <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Email</th>
            <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Phone</th>
            <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Products</th>
            <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Status</th>
            <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
          <tr v-for="sup in suppliers" :key="sup.id" class="hover:bg-gray-50 transition-colors">
            <td class="px-5 py-3 font-medium text-gray-900">{{ sup.name }}</td>
            <td class="px-5 py-3 text-gray-500">{{ sup.contact_name || '—' }}</td>
            <td class="px-5 py-3 text-gray-500">{{ sup.email }}</td>
            <td class="px-5 py-3 text-gray-500">{{ sup.phone || '—' }}</td>
            <td class="px-5 py-3 text-gray-700 font-medium">{{ sup.product_count ?? 0 }}</td>
            <td class="px-5 py-3">
              <span :class="sup.is_active
                ? 'bg-green-100 text-green-700'
                : 'bg-gray-100 text-gray-500',
                'text-xs font-semibold px-2.5 py-1 rounded-full'"
              >
                {{ sup.is_active ? 'Active' : 'Inactive' }}
              </span>
            </td>
            <td class="px-5 py-3">
              <button
                @click="openEdit(sup)"
                class="text-indigo-600 hover:text-indigo-800 text-xs font-medium"
              >Edit</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Supplier Modal -->
    <div v-if="showModal" class="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div class="absolute inset-0 bg-black/50" @click="showModal = false" />
      <div class="relative bg-white rounded-2xl shadow-xl w-full max-w-md">
        <div class="flex items-center justify-between px-6 py-4 border-b border-gray-100">
          <h3 class="text-lg font-semibold text-gray-900">
            {{ editingSupplier ? 'Edit Supplier' : 'Add Supplier' }}
          </h3>
          <button @click="showModal = false" class="text-gray-400 hover:text-gray-600 text-xl">✕</button>
        </div>

        <form @submit.prevent="handleSubmit" class="px-6 py-5 space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Company Name *</label>
            <input v-model="form.name" type="text" required
              class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="e.g. Tech Distributors Ltd" />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Contact Name</label>
            <input v-model="form.contact_name" type="text"
              class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="e.g. John Smith" />
          </div>
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">Email *</label>
              <input v-model="form.email" type="email" required
                class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">Phone</label>
              <input v-model="form.phone" type="text"
                class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
            </div>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Address</label>
            <textarea v-model="form.address" rows="2"
              class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500" />
          </div>
          <div class="flex items-center gap-3">
            <input v-model="form.is_active" type="checkbox" id="sup_active"
              class="w-4 h-4 text-indigo-600 rounded border-gray-300" />
            <label for="sup_active" class="text-sm font-medium text-gray-700">Active supplier</label>
          </div>

          <div v-if="formError" class="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-lg">
            {{ formError }}
          </div>

          <div class="flex gap-3 pt-2">
            <button type="button" @click="showModal = false"
              class="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50">
              Cancel
            </button>
            <button type="submit" :disabled="submitting"
              class="flex-1 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-lg text-sm font-semibold">
              {{ submitting ? 'Saving...' : editingSupplier ? 'Update' : 'Create' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '@/api/axios'

const suppliers      = ref([])
const loading        = ref(false)
const showModal      = ref(false)
const editingSupplier = ref(null)
const submitting     = ref(false)
const formError      = ref(null)
const search         = ref('')

const defaultForm = () => ({
  name: '', contact_name: '', email: '',
  phone: '', address: '', is_active: true,
})
const form = reactive(defaultForm())

let searchTimeout = null

async function loadSuppliers() {
  loading.value = true
  try {
    const params = {}
    if (search.value) params.search = search.value
    const { data } = await api.get('/suppliers/', { params })
    suppliers.value = data.results
  } finally {
    loading.value = false
  }
}

function onSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadSuppliers, 400)
}

function openCreate() {
  editingSupplier.value = null
  Object.assign(form, defaultForm())
  formError.value = null
  showModal.value = true
}

function openEdit(sup) {
  editingSupplier.value = sup
  Object.assign(form, {
    name: sup.name, contact_name: sup.contact_name,
    email: sup.email, phone: sup.phone,
    address: sup.address, is_active: sup.is_active,
  })
  formError.value = null
  showModal.value = true
}

async function handleSubmit() {
  submitting.value = true
  formError.value  = null
  try {
    if (editingSupplier.value) {
      await api.put(`/suppliers/${editingSupplier.value.id}/`, form)
    } else {
      await api.post('/suppliers/', form)
    }
    showModal.value = false
    await loadSuppliers()
  } catch (err) {
    const data = err.response?.data
    formError.value = data
      ? Object.entries(data).map(([f, m]) => `${f}: ${Array.isArray(m) ? m.join(', ') : m}`).join(' | ')
      : 'Failed to save supplier.'
  } finally {
    submitting.value = false
  }
}

onMounted(loadSuppliers)
</script>