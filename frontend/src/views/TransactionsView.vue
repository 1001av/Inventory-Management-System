<template>
  <div class="space-y-4">
    <!-- Toolbar -->
    <div class="flex flex-col sm:flex-row gap-3 items-start sm:items-center justify-between">
      <div class="flex gap-2 flex-1 flex-wrap">
        <input
          v-model="search"
          type="text"
          placeholder="Search product, SKU or reference..."
          class="flex-1 min-w-48 px-4 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          @input="onSearch"
        />
        <select
          v-model="filters.transaction_type"
          class="px-3 py-2 border border-gray-300 rounded-lg text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
          @change="loadTransactions"
        >
          <option value="">All types</option>
          <option value="PURCHASE">Purchase</option>
          <option value="SALE">Sale</option>
          <option value="RETURN">Return</option>
          <option value="ADJUSTMENT">Adjustment</option>
          <option value="WRITE_OFF">Write-off</option>
          <option value="TRANSFER">Transfer</option>
        </select>
      </div>

      <button
        @click="openModal"
        class="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold rounded-lg transition-colors shrink-0"
      >
        + Record Transaction
      </button>
    </div>

    <!-- Table -->
    <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
      <div v-if="inventory.loading" class="p-10 text-center text-gray-400 text-sm">
        Loading transactions...
      </div>

      <div v-else-if="inventory.transactions.length === 0" class="p-10 text-center text-gray-400 text-sm">
        No transactions recorded yet.
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full text-sm">
          <thead class="bg-gray-50 border-b border-gray-100">
            <tr>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Date</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Product</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Type</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Qty</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Before</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">After</th>
              <th class="px-5 py-3 text-left text-xs font-semibold text-gray-500 uppercase">Reference</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr
              v-for="txn in inventory.transactions"
              :key="txn.id"
              class="hover:bg-gray-50 transition-colors"
            >
              <td class="px-5 py-3 text-gray-400 text-xs whitespace-nowrap">
                {{ formatDate(txn.created_at) }}
              </td>
              <td class="px-5 py-3">
                <p class="font-medium text-gray-900">{{ txn.product_name }}</p>
                <p class="text-xs text-gray-400 font-mono">{{ txn.product_sku }}</p>
              </td>
              <td class="px-5 py-3">
                <span :class="['text-xs font-semibold px-2.5 py-1 rounded-full', typeBadge(txn.transaction_type)]">
                  {{ txn.transaction_type_display }}
                </span>
              </td>
              <td class="px-5 py-3 font-bold" :class="txn.quantity > 0 ? 'text-green-600' : 'text-red-600'">
                {{ txn.quantity > 0 ? '+' : '' }}{{ txn.quantity }}
              </td>
              <td class="px-5 py-3 text-gray-500">{{ txn.quantity_before }}</td>
              <td class="px-5 py-3 text-gray-700 font-medium">{{ txn.quantity_after }}</td>
              <td class="px-5 py-3 text-gray-400 font-mono text-xs">
                {{ txn.reference_number || '—' }}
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
        <span>{{ inventory.pagination.count }} total transactions</span>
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

    <!-- Transaction Modal -->
    <TransactionModal
      v-if="showModal"
      @close="showModal = false"
      @saved="onSaved"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useInventoryStore } from '@/stores/inventory'
import TransactionModal from '@/components/TransactionModal.vue'

const inventory  = useInventoryStore()
const showModal  = ref(false)
const search     = ref('')
const currentPage = ref(1)
const filters    = reactive({ transaction_type: '' })

let searchTimeout = null

function buildParams() {
  const params = { page: currentPage.value }
  if (search.value)                params.search           = search.value
  if (filters.transaction_type)    params.transaction_type = filters.transaction_type
  return params
}

async function loadTransactions() {
  currentPage.value = 1
  await inventory.fetchTransactions(buildParams())
}

function onSearch() {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(loadTransactions, 400)
}

function changePage(dir) {
  currentPage.value += dir
  inventory.fetchTransactions(buildParams())
}

function openModal() {
  showModal.value = true
}

async function onSaved() {
  await loadTransactions()
}

function formatDate(iso) {
  return new Date(iso).toLocaleString('en-US', {
    month: 'short', day: 'numeric', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

function typeBadge(type) {
  const map = {
    PURCHASE:   'bg-green-100 text-green-700',
    SALE:       'bg-blue-100 text-blue-700',
    RETURN:     'bg-purple-100 text-purple-700',
    ADJUSTMENT: 'bg-amber-100 text-amber-700',
    WRITE_OFF:  'bg-red-100 text-red-700',
    TRANSFER:   'bg-gray-100 text-gray-600',
  }
  return map[type] ?? 'bg-gray-100 text-gray-600'
}

onMounted(async () => {
  await Promise.all([
    loadTransactions(),
    inventory.fetchProducts({ page_size: 100 }),
  ])
})
</script>