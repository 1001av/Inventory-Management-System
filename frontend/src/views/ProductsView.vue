<template>
  <div class="space-y-4">
    <!-- Toolbar -->
    <div class="flex flex-col sm:flex-row gap-3 items-start sm:items-center justify-between">
      <div class="flex gap-2 flex-1 w-full sm:w-auto">
        <!-- Search -->
        <input
          v-model="search"
          type="text"
          placeholder="Search name or SKU..."
          class="flex-1 px-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          @input="onSearch"
        />
        <!-- Filter: active -->
        <select
          v-model="filters.is_active"
          class="px-3 py-2 border border-gray-300 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          @change="loadProducts"
        >
          <option value="">All</option>
          <option value="true">Active</option>
          <option value="false">Inactive</option>
        </select>
        <!-- Filter: low stock -->
        <select
          v-model="filters.low_stock"
          class="px-3 py-2 border border-gray-300 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          @change="loadProducts"
        >
          <option value="">All stock</option>
          <option value="true">Low stock only</option>
        </select>
      </div>

      <button
        @click="openCreate"
        class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold rounded-lg transition-colors shrink-0"
      >
        + Add Product
      </button>
    </div>

    <!-- Table card -->
    <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <!-- Loading -->
      <div v-if="inventory.loading" class="p-10 text-center text-gray-400 text-sm">
        Loading products...
      </div>

      <!-- Empty -->
      <div v-else-if="inventory.products.length === 0" class="p-10 text-center text-gray-400 text-sm">
        No products found.
        <button @click="openCreate" class="text-indigo-600 hover:underline ml-1">Add one?</button>
      </div>

      <!-- Table -->
      <div v-else class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="bg-gray-50 border-b border-gray-100">
            <tr>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Product</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">SKU</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Category</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Price</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Stock</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Total Value</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Status</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr
              v-for="product in inventory.products"
              :key="product.id"
              class="hover:bg-gray-50 transition-colors"
            >
              <td class="px-5 py-3 font-medium text-gray-900">{{ product.name }}</td>
              <td class="px-5 py-3 text-gray-500 font-mono">{{ product.sku }}</td>
              <td class="px-5 py-3 text-gray-500">{{ product.category?.name ?? '—' }}</td>
              <td class="px-5 py-3 text-gray-700">${{ Number(product.unit_price).toFixed(2) }}</td>
              <td class="px-5 py-3">
                <span
                  :class="[
                    'font-semibold',
                    product.is_low_stock ? 'text-red-600' : 'text-green-600'
                  ]"
                >
                  {{ product.quantity_in_stock }}
                </span>   
                <span class="text-gray-400 text-xs ml-1">/ {{ product.low_stock_threshold }}</span>
              </td>
              <td class="px-5 py-3 text-gray-700 font-medium">
                 ${{ Number(product.total_stock_value).toLocaleString('en-US', { minimumFractionDigits: 2 }) }}
              </td>
              <td class="px-5 py-3">
                <span
                  v-if="product.quantity_in_stock === 0"
                  class="bg-red-100 text-red-700 text-xs font-semibold px-2.5 py-1 rounded-full"
                >Out of Stock</span>
                <span
                  v-else-if="product.is_low_stock"
                  class="bg-amber-100 text-amber-700 text-xs font-semibold px-2.5 py-1 rounded-full"
                >Low Stock</span>
                <span
                  v-else-if="product.is_active"
                  class="bg-green-100 text-green-700 text-xs font-semibold px-2.5 py-1 rounded-full"
                >Active</span>
                <span
                  v-else
                  class="bg-gray-100 text-gray-500 text-xs font-semibold px-2.5 py-1 rounded-full"
                >Inactive</span>
              </td>
              <td class="px-5 py-3">
                <div class="flex items-center gap-2">
                  <button
                    @click="openEdit(product)"
                    class="text-indigo-600 hover:text-indigo-800 text-xs font-medium"
                  >Edit</button>
                  <span class="text-gray-300">|</span>
                  <button
                    @click="confirmDelete(product)"
                    class="text-red-500 hover:text-red-700 text-xs font-medium"
                  >Delete</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <div
        v-if="inventory.pagination.count > 0"
        class="px-5 py-3 border-t border-gray-100 flex items-center justify-between text-xs text-gray-500"
      >
        <span>{{ inventory.pagination.count }} total products</span>
        <div class="flex gap-2">
          <button
            :disabled="!inventory.pagination.previous"
            @click="changePage(-1)"
            class="px-3 py-1 rounded border border-gray-200 disabled:opacity-40 hover:bg-gray-50"
          >← Prev</button>
          <button
            :disabled="!inventory.pagination.next"
            @click="changePage(1)"
            class="px-3 py-1 rounded border border-gray-200 disabled:opacity-40 hover:bg-gray-50"
          >Next →</button>
        </div>
      </div>
    </div>

    <!-- Product Modal -->
    <ProductModal
      v-if="showModal"
      :product="selectedProduct"
      @close="showModal = false"
      @saved="onSaved"
    />

    <!-- Delete confirm -->
    <div v-if="showDeleteConfirm" class="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div class="absolute inset-0 bg-black/50" @click="showDeleteConfirm = false" />
      <div class="relative bg-white rounded-2xl shadow-xl p-6 w-full max-w-sm text-center">
        <div class="text-4xl mb-3">🗑️</div>
        <h3 class="text-lg font-semibold text-gray-900 mb-1">Delete Product?</h3>
        <p class="text-sm text-gray-500 mb-5">
          Are you sure you want to delete
          <strong>{{ selectedProduct?.name }}</strong>? This cannot be undone.
        </p>
        <div class="flex gap-3">
          <button
            @click="showDeleteConfirm = false"
            class="flex-1 px-4 py-2 border border-gray-300 rounded-lg text-sm font-medium hover:bg-gray-50"
          >Cancel</button>
          <button
            @click="handleDelete"
            :disabled="deleting"
            class="flex-1 px-4 py-2 bg-red-600 hover:bg-red-700 disabled:opacity-50 text-white rounded-lg text-sm font-semibold"
          >{{ deleting ? 'Deleting...' : 'Yes, Delete' }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useInventoryStore } from '@/stores/inventory'
import ProductModal from '@/components/ProductModal.vue'

const inventory = useInventoryStore()

const showModal         = ref(false)
const showDeleteConfirm = ref(false)
const selectedProduct   = ref(null)
const deleting          = ref(false)
const search            = ref('')
const currentPage       = ref(1)

const filters = reactive({
  is_active: '',
  low_stock: '',
})

let searchTimeout = null

function buildParams() {
  const params = { page: currentPage.value }
  if (search.value)        params.search    = search.value
  if (filters.is_active)   params.is_active = filters.is_active
  if (filters.low_stock)   params.low_stock = filters.low_stock
  return params
}

async function loadProducts() {
  currentPage.value = 1
  await inventory.fetchProducts(buildParams())
}

function onSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadProducts, 400)
}

function changePage(dir) {
  currentPage.value += dir
  inventory.fetchProducts(buildParams())
}

function openCreate() {
  selectedProduct.value = null
  showModal.value       = true
}

function openEdit(product) {
  selectedProduct.value = product
  showModal.value       = true
}

function confirmDelete(product) {
  selectedProduct.value   = product
  showDeleteConfirm.value = true
}

async function handleDelete() {
  deleting.value = true
  try {
    await inventory.deleteProduct(selectedProduct.value.id)
    showDeleteConfirm.value = false
  } finally {
    deleting.value = false
  }
}

async function onSaved() {
  await loadProducts()
  await inventory.fetchSummary()
}

onMounted(async () => {
  await Promise.all([
    loadProducts(),
    inventory.fetchCategories(),
    inventory.fetchSuppliers(),
  ])
})
</script>