<template>
  <aside class="w-64 bg-gray-900 text-white flex flex-col shrink-0">
    <!-- Logo -->
    <div class="px-6 py-5 border-b border-gray-700">
      <h1 class="text-xl font-bold tracking-wide text-white">📦 InvenTrack</h1>
      <p class="text-xs text-gray-400 mt-0.5">Inventory Management</p>
    </div>

    <!-- Nav links -->
    <nav class="flex-1 px-3 py-4 space-y-1">
      <RouterLink
        v-for="item in navItems"
        :key="item.name"
        :to="item.to"
        class="flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors"
        :class="[
          isActive(item.to)
            ? 'bg-indigo-600 text-white'
            : 'text-gray-300 hover:bg-gray-800 hover:text-white'
        ]"
      >
        <span class="text-lg">{{ item.icon }}</span>
        {{ item.label }}
        <span
          v-if="item.badge && summaryValue(item.badge)"
          class="ml-auto bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-full"
        >
          {{ summaryValue(item.badge) }}
        </span>
      </RouterLink>
    </nav>

    <!-- User info -->
    <div class="px-4 py-4 border-t border-gray-700">
      <p class="text-xs text-gray-400 truncate">Logged in as</p>
      <p class="text-sm text-white font-medium">{{ auth.user?.id ? `User #${auth.user.id}` : 'Admin' }}</p>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useInventoryStore } from '@/stores/inventory'

const auth      = useAuthStore()
const inventory = useInventoryStore()
const route     = useRoute()

const navItems = [
  { name: 'dashboard',     label: 'Dashboard',     icon: '🏠', to: { name: 'dashboard' } },
  { name: 'products',      label: 'Products',       icon: '📦', to: { name: 'products' },     badge: 'low_stock_count' },
  { name: 'transactions',  label: 'Transactions',   icon: '🔄', to: { name: 'transactions' } },
  { name: 'suppliers',     label: 'Suppliers',      icon: '🏭', to: { name: 'suppliers' } },
]

const isActive = (to) => route.name === to.name

function summaryValue(key) {
  const val = inventory.summary?.[key]
  return val > 0 ? val : null
}
</script>