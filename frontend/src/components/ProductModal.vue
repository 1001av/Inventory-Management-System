<template>
  <div class="fixed inset-0 z-50 flex items-center justify-center p-4">
    <!-- Backdrop -->
    <div class="absolute inset-0 bg-black/50" @click="$emit('close')" />

    <!-- Modal -->
    <div class="relative bg-white rounded-2xl shadow-xl w-full max-w-lg max-h-[90vh] overflow-y-auto">
      <!-- Header -->
      <div class="flex items-center justify-between px-6 py-4 border-b border-gray-100">
        <h3 class="text-lg font-semibold text-gray-900">
          {{ isEditing ? 'Edit Product' : 'Add New Product' }}
        </h3>
        <button
          @click="$emit('close')"
          class="text-gray-400 hover:text-gray-600 text-xl leading-none"
        >✕</button>
      </div>

      <!-- Form -->
      <form @submit.prevent="handleSubmit" class="px-6 py-5 space-y-4">
        <!-- Name -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Product Name *</label>
          <input
            v-model="form.name"
            type="text"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="e.g. Wireless Keyboard"
          />
        </div>

        <!-- SKU -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">SKU *</label>
          <input
            v-model="form.sku"
            type="text"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 font-mono"
            placeholder="e.g. WK-001"
          />
        </div>

        <!-- Description -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Description</label>
          <textarea
            v-model="form.description"
            rows="2"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="Optional description..."
          />
        </div>

        <!-- Price & Stock row -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Unit Price *</label>
            <input
              v-model="form.unit_price"
              type="number"
              step="0.01"
              min="0"
              required
              class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="0.00"
            />
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Initial Stock</label>
            <input
              v-model="form.quantity_in_stock"
              type="number"
              min="0"
              class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="0"
            />
          </div>
        </div>

        <!-- Low stock threshold -->
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Low Stock Threshold *</label>
          <input
            v-model="form.low_stock_threshold"
            type="number"
            min="0"
            required
            class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="10"
          />
          <p class="text-xs text-gray-400 mt-1">Alert will trigger when stock reaches this level.</p>
        </div>

        <!-- Category & Supplier row -->
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Category *</label>
            <select
              v-model="form.category"
              required
              class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
            >
              <option value="" disabled>Select category</option>
              <option v-for="cat in inventory.categories" :key="cat.id" :value="cat.id">
                {{ cat.name }}
              </option>
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Supplier</label>
            <select
              v-model="form.supplier"
              class="w-full px-3 py-2 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
            >
              <option value="">No supplier</option>
              <option v-for="sup in inventory.suppliers" :key="sup.id" :value="sup.id">
                {{ sup.name }}
              </option>
            </select>
          </div>
        </div>

        <!-- Active toggle -->
        <div class="flex items-center gap-3">
          <input
            v-model="form.is_active"
            type="checkbox"
            id="is_active"
            class="w-4 h-4 text-indigo-600 rounded border-gray-300 focus:ring-indigo-500"
          />
          <label for="is_active" class="text-sm font-medium text-gray-700">Active product</label>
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
            {{ submitting ? 'Saving...' : isEditing ? 'Update Product' : 'Create Product' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { useInventoryStore } from '@/stores/inventory'

const props = defineProps({
  product: { type: Object, default: null },
})
const emit = defineEmits(['close', 'saved'])

const inventory  = useInventoryStore()
const submitting = ref(false)
const error      = ref(null)
const isEditing  = computed(() => !!props.product)

const defaultForm = () => ({
  name: '',
  sku: '',
  description: '',
  unit_price: '',
  quantity_in_stock: 0,
  low_stock_threshold: 10,
  category: '',
  supplier: '',
  is_active: true,
})

const form = reactive(defaultForm())

// Populate form when editing
watch(
  () => props.product,
  (val) => {
    if (val) {
      Object.assign(form, {
        name:                val.name,
        sku:                 val.sku,
        description:         val.description,
        unit_price:          val.unit_price,
        quantity_in_stock:   val.quantity_in_stock,
        low_stock_threshold: val.low_stock_threshold,
        category:            val.category?.id ?? val.category,
        supplier:            val.supplier?.id ?? val.supplier ?? '',
        is_active:           val.is_active,
      })
    } else {
      Object.assign(form, defaultForm())
    }
  },
  { immediate: true }
)

async function handleSubmit() {
  submitting.value = true
  error.value      = null
  try {
    const payload = {
      ...form,
      supplier: form.supplier || null,
    }
    if (isEditing.value) {
      await inventory.updateProduct(props.product.id, payload)
    } else {
      await inventory.createProduct(payload)
    }
    emit('saved')
    emit('close')
  } catch (err) {
    const data = err.response?.data
    if (data && typeof data === 'object') {
      // Format DRF field errors
      error.value = Object.entries(data)
        .map(([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(', ') : msgs}`)
        .join(' | ')
    } else {
      error.value = 'Failed to save product.'
    }
  } finally {
    submitting.value = false
  }
}
</script>