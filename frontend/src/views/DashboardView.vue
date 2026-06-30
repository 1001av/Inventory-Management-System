<template>
  <div class="space-y-6">
    <!-- Stat cards -->
    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <div
        v-for="card in statCards"
        :key="card.label"
        class="bg-white rounded-xl p-5 shadow-sm border border-gray-100"
      >
        <div class="flex items-center justify-between mb-3">
          <p class="text-sm font-medium text-gray-500">{{ card.label }}</p>
          <span class="text-2xl">{{ card.icon }}</span>
        </div>
        <p class="text-3xl font-bold" :class="card.color">
          {{ card.value }}
        </p>
      </div>
    </div>

    <!-- Low stock alert table -->
    <div class="bg-white rounded-xl shadow-sm border border-gray-100">
      <div class="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
        <h2 class="text-base font-semibold text-gray-800">⚠️ Low Stock Alerts</h2>
        <RouterLink
          :to="{ name: 'products' }"
          class="text-sm text-indigo-600 hover:underline font-medium"
        >
          View all products →
        </RouterLink>
      </div>

      <div v-if="inventory.loading" class="p-8 text-center text-gray-400 text-sm">Loading...</div>

      <div v-else-if="lowStockProducts.length === 0" class="p-8 text-center text-gray-400 text-sm">
        ✅ All products are sufficiently stocked.
      </div>

      <table v-else class="w-full text-sm">
        <thead class="bg-gray-50 text-left">
          <tr>
            <th class="px-6 py-3 text-xs font-semibold text-gray-500 uppercase">Product</th>
            <th class="px-6 py-3 text-xs font-semibold text-gray-500 uppercase">SKU</th>
            <th class="px-6 py-3 text-xs font-semibold text-gray-500 uppercase">In Stock</th>
            <th class="px-6 py-3 text-xs font-semibold text-gray-500 uppercase">Threshold</th>
            <th class="px-6 py-3 text-xs font-semibold text-gray-500 uppercase">Status</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
          <tr v-for="product in lowStockProducts" :key="product.id" class="hover:bg-gray-50">
            <td class="px-6 py-3 font-medium text-gray-900">{{ product.name }}</td>
            <td class="px-6 py-3 text-gray-500 font-mono">{{ product.sku }}</td>
            <td class="px-6 py-3 font-bold text-red-600">{{ product.quantity_in_stock }}</td>
            <td class="px-6 py-3 text-gray-500">{{ product.low_stock_threshold }}</td>
            <td class="px-6 py-3">
              <span class="bg-red-100 text-red-700 text-xs font-semibold px-2.5 py-1 rounded-full">
                {{ product.quantity_in_stock === 0 ? 'Out of Stock' : 'Low Stock' }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { useInventoryStore } from '@/stores/inventory'
import api from '@/api/axios'

const inventory      = useInventoryStore()
const lowStockProducts = ref([])

const statCards = computed(() => {
  const s = inventory.summary
  return [
    { label: 'Total Products',    icon: '📦', value: s?.total_products   ?? '—', color: 'text-gray-800' },
    { label: 'Low Stock Items',   icon: '⚠️', value: s?.low_stock_count  ?? '—', color: 'text-amber-600' },
    { label: 'Out of Stock',      icon: '🚨', value: s?.out_of_stock     ?? '—', color: 'text-red-600'   },
    {
      label: 'Total Stock Value',
      icon: '💰',
      value: s ? `$${Number(s.total_stock_value).toLocaleString()}` : '—',
      color: 'text-green-600',
    },
  ]
})

onMounted(async () => {
  await inventory.fetchSummary()
  const { data } = await api.get('/products/low-stock/')
  lowStockProducts.value = data.results
})
</script>