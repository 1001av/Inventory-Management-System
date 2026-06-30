<template>
  <div class="fixed inset-0 z-50 flex items-center justify-center p-4">
    <div class="absolute inset-0 bg-black/50" @click="$emit('close')" />

    <div class="relative bg-white rounded-2xl shadow-xl w-full max-w-md">
      <div class="flex items-center justify-between px-6 py-4 border-b border-gray-100">
        <h3 class="text-lg font-semibold text-gray-900">Record Stock Transaction</h3>
        <button @click="$emit('close')" class="text-gray-400 hover:text-gray-600 text-xl leading-none">✕</button>
      </div>

      <form @submit.prevent="handleSubmit" class="px-6 py-5 space-y-4">
        <!-- Product -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Product *</label>
          <select
            v-model="form.product"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
          >
            <option value="" disabled>Select a product</option>
            <option v-for="p in inventory.products" :key="p.id" :value="p.id">
              {{ p.name }} ({{ p.sku }}) — stock: {{ p.quantity_in_stock }}
            </option>
          </select>
        </div>

        <!-- Transaction type -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Transaction Type *</label>
          <select
            v-model="form.transaction_type"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
          >
            <option value="" disabled>Select type</option>
            <option v-for="t in transactionTypes" :key="t.value" :value="t.value">
              {{ t.label }}
            </option>
          </select>
        </div>

        <!-- Quantity -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Quantity *</label>
          <input
            v-model="form.quantity"
            type="number"
            min="1"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="Enter quantity"
          />
          <p class="text-xs text-gray-400 mt-1">
            Always enter a positive number — direction is handled by the transaction type.
          </p>
        </div>

        <!-- Reference number -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Reference Number</label>
          <input
            v-model="form.reference_number"
            type="text"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="e.g. PO-2024-001"
          />
        </div>

        <!-- Notes -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Notes</label>
          <textarea
            v-model="form.notes"
            rows="2"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="Optional notes..."
          />
        </div>

        <!-- Error -->
        <div
          v-if="error"
          class="bg-red-50 border border-red-200 text-red-700 text-sm px-4 py-3 rounded-lg"
        >
          {{ error }}
        </div>

        <!-- Actions -->
        <div class="flex gap-3 pt-2">
          <button
            type="button"
            @click="$emit('close')"
            class="flex-1 px-4 py-2.5 border border-gray-300 text-gray-700 rounded-lg text-sm font-medium hover:bg-gray-50 transition-colors"
          >
            Cancel
          </button>
          <button
            type="submit"
            :disabled="submitting"
            class="flex-1 px-4 py-2.5 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white rounded-lg text-sm font-semibold transition-colors"
          >
            {{ submitting ? 'Recording...' : 'Record Transaction' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useInventoryStore } from '@/stores/inventory'

const emit      = defineEmits(['close', 'saved'])
const inventory = useInventoryStore()

const submitting = ref(false)
const error      = ref(null)

const transactionTypes = [
  { value: 'PURCHASE',   label: '📥 Purchase (stock in)' },
  { value: 'SALE',       label: '📤 Sale (stock out)' },
  { value: 'RETURN',     label: '↩️ Customer return' },
  { value: 'ADJUSTMENT', label: '✏️ Manual adjustment' },
  { value: 'WRITE_OFF',  label: '🗑️ Write-off / damage' },
  { value: 'TRANSFER',   label: '🔀 Warehouse transfer' },
]

const form = reactive({
  product:          '',
  transaction_type: '',
  quantity:         '',
  reference_number: '',
  notes:            '',
})

async function handleSubmit() {
  submitting.value = true
  error.value      = null
  try {
    await inventory.createTransaction({ ...form })
    emit('saved')
    emit('close')
  } catch (err) {
    const data = err.response?.data
    if (data && typeof data === 'object') {
      error.value = Object.entries(data)
        .map(([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(', ') : msgs}`)
        .join(' | ')
    } else {
      error.value = 'Failed to record transaction.'
    }
  } finally {
    submitting.value = false
  }
}
</script>