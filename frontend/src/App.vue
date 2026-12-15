<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getMe, logout } from './api/client'

const router = useRouter()
const user = ref(null)

async function refreshUser() {
  try {
    user.value = await getMe()
  } catch {
    user.value = null
  }
}

async function onLogout() {
  try {
    await logout()
  } finally {
    user.value = null
    router.push('/login')
  }
}

onMounted(refreshUser)

router.afterEach(() => {
  refreshUser()
})
</script>

<template>
  <div class="app">
    <header class="topbar">
      <div class="brand">CodeRush</div>
      <nav>
        <RouterLink to="/login">Login</RouterLink>
        <RouterLink to="/register">Register</RouterLink>
        <RouterLink to="/form">Form</RouterLink>
        <RouterLink to="/records">Records</RouterLink>
        <RouterLink to="/change-password">Password</RouterLink>
      </nav>
      <div class="user">
        <span v-if="user">{{ user.username }} ({{ user.role }})</span>
        <button v-if="user" type="button" class="linkish" @click="onLogout">Logout</button>
      </div>
    </header>
    <main>
      <RouterView />
    </main>
  </div>
</template>
