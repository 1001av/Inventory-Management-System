<template>
  <header class="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between shrink-0">
    <h2 class="text-lg font-semibold text-gray-800 capitalize">
      {{ routeTitle }}
    </h2>
    <button
      @click="auth.logout"
      class="text-sm text-gray-500 hover:text-red-600 font-medium transition-colors"
    >
      Logout →
    </button>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth  = useAuthStore()
const route = useRoute()

const routeTitle = computed(() => route.name?.replace('-', ' ') || 'Dashboard')
</script>