<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { changePassword, getMe } from '../api/client'

const router = useRouter()
const currentPassword = ref('')
const newPassword = ref('')
const message = ref('')
const error = ref('')
const loading = ref(false)

onMounted(async () => {
  try {
    await getMe()
  } catch {
    router.push('/login')
  }
})

async function onSubmit() {
  error.value = ''
  message.value = ''
  loading.value = true
  try {
    await changePassword({
      current_password: currentPassword.value,
      new_password: newPassword.value,
    })
    message.value = 'Password changed successfully.'
    currentPassword.value = ''
    newPassword.value = ''
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="panel">
    <h1>Change password</h1>
    <form class="stack" @submit.prevent="onSubmit">
      <label>
        Current password
        <input v-model="currentPassword" type="password" required />
      </label>
      <label>
        New password
        <input v-model="newPassword" type="password" required minlength="8" />
      </label>
      <button type="submit" :disabled="loading">
        {{ loading ? 'Updating…' : 'Update password' }}
      </button>
    </form>
    <p v-if="message" class="ok">{{ message }}</p>
    <p v-if="error" class="err">{{ error }}</p>
  </section>
</template>
